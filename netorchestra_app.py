from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from datetime import datetime
import os

app = Flask(__name__)

# MongoDB Atlas connection
MONGO_URI = "mongodb+srv://williamanfield_db_user:NetOrch2024@cityeventscluster.dxfylbv.mongodb.net/netorchestra?retryWrites=true&w=majority"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client["netorchestra"]
    jobs = db["job_history"]
    # Test connection
    client.admin.command('ping')
    USE_MONGO = True
    print("Connected to MongoDB Atlas")
except Exception as e:
    print(f"MongoDB not available ({e}), using in-memory store")
    USE_MONGO = False
    # In-memory fallback for demo
    from bson import ObjectId
    _mock_jobs = []

def insert_job(job):
    if USE_MONGO:
        return str(jobs.insert_one(job).inserted_id)
    else:
        job["_id"] = str(ObjectId())
        _mock_jobs.append(job)
        return job["_id"]

def get_jobs():
    if USE_MONGO:
        history = list(jobs.find().sort("timestamp", -1).limit(10))
        for h in history:
            h["_id"] = str(h["_id"])
            h["timestamp"] = h["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        return history
    else:
        result = sorted(_mock_jobs, key=lambda x: x["timestamp"], reverse=True)[:10]
        for h in result:
            if hasattr(h["timestamp"], "strftime"):
                h["timestamp"] = h["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        return result

# Sample device config templates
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

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/push_config", methods=["POST"])
def push_config():
    data = request.json
    device_type = data.get("device_type", "router")
    params = data.get("params", {})

    template = TEMPLATES.get(device_type, TEMPLATES["router"])
    try:
        config = template.format(**params)
    except KeyError as e:
        return jsonify({"status": "error", "message": f"Missing parameter: {e}"}), 400

    # Log the job to MongoDB
    job = {
        "timestamp": datetime.utcnow(),
        "device_type": device_type,
        "device": params.get("hostname", "unknown"),
        "config_pushed": config,
        "status": "success"
    }
    job_id = insert_job(job)

    return jsonify({
        "status": "success",
        "job_id": job_id,
        "config": config
    })

@app.route("/job_history")
def job_history():
    return jsonify(get_jobs())

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
