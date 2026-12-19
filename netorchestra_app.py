from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from datetime import datetime
from netmiko import ConnectHandler
import ipaddress
import os

app = Flask(__name__)

# connection string is set as an environment variable so the password is not in the code
MONGO_URI = os.environ.get("MONGO_URI")

USE_MONGO = False
mock_jobs = []

if MONGO_URI:
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        db = client["netorchestra"]
        jobs = db["job_history"]
        client.admin.command("ping")
        USE_MONGO = True
        print("Connected to MongoDB Atlas")
    except Exception as e:
        print("MongoDB not available, using memory instead", e)
else:
    print("MONGO_URI not set, using memory instead")

if not USE_MONGO:
    from bson import ObjectId


def insert_job(job):
    if USE_MONGO:
        return str(jobs.insert_one(job).inserted_id)
    else:
        job["_id"] = str(ObjectId())
        mock_jobs.append(job)
        return job["_id"]


def get_jobs():
    if USE_MONGO:
        history = list(jobs.find().sort("timestamp", -1).limit(10))
        for h in history:
            h["_id"] = str(h["_id"])
            h["timestamp"] = h["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        return history
    else:
        history = sorted(mock_jobs, key=lambda x: x["timestamp"], reverse=True)[:10]
        result = []
        for h in history:
            # copy the job so the saved one keeps its real timestamp
            item = dict(h)
            item["timestamp"] = item["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
            result.append(item)
        return result


# config templates for router and switch
TEMPLATES = {
    "router": """
hostname {hostname}
interface GigabitEthernet0/0
 ip address {ip} {mask}
 no shutdown
ip route 0.0.0.0 0.0.0.0 {gateway}
""",
    "switch": """
hostname {hostname}
vlan {vlan_id}
 name {vlan_name}
interface Vlan{vlan_id}
 ip address {ip} {mask}
 no shutdown
"""
}


# checks that a value is a real ip address
def valid_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


# sends the config to the device over ssh
# the password is only used for this connection, it does not get saved anywhere
def ssh_push(host, username, password, config):
    device = {
        "device_type": "cisco_ios",
        "host": host,
        "username": username,
        "password": password,
        "timeout": 20,
    }
    lines = []
    for line in config.strip().splitlines():
        if line.strip():
            lines.append(line)

    conn = ConnectHandler(**device)
    output = conn.send_config_set(lines)
    conn.save_config()
    conn.disconnect()
    return output


@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/push_config", methods=["POST"])
def push_config():
    data = request.json
    device_type = data.get("device_type", "router")
    params = data.get("params", {})

    # bad ip addresses get rejected before anything is built or pushed
    for field in ["ip", "gateway", "mask"]:
        if field in params and not valid_ip(params[field]):
            return jsonify({"status": "error", "message": f"Invalid IP address in {field}"}), 400
    if data.get("host") and not valid_ip(data.get("host")):
        return jsonify({"status": "error", "message": "Invalid device IP address"}), 400

    template = TEMPLATES.get(device_type, TEMPLATES["router"])
    try:
        config = template.format(**params)
    except KeyError as e:
        return jsonify({"status": "error", "message": f"Missing parameter: {e}"}), 400

    # if there is a host we push to the device, if not we just make the config
    host = data.get("host")
    status = "generated"
    error = None

    if host:
        username = data.get("username")
        password = data.get("password")
        if not username or not password:
            return jsonify({"status": "error", "message": "Need username and password to push over SSH"}), 400
        try:
            ssh_push(host, username, password, config)
            status = "success"
        except Exception as e:
            status = "failed"
            error = str(e)

    # save the job, the password is not saved
    job = {
        "timestamp": datetime.utcnow(),
        "device_type": device_type,
        "device": params.get("hostname", "unknown"),
        "target_host": host or "none",
        "config_pushed": config,
        "status": status
    }
    if error:
        job["error"] = error
    job_id = insert_job(job)

    code = 200
    if status == "failed":
        code = 502

    return jsonify({
        "status": status,
        "job_id": job_id,
        "config": config,
        "error": error
    }), code


@app.route("/job_history")
def job_history():
    return jsonify(get_jobs())


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)
