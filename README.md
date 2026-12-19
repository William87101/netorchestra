NetOrchestra

This is my capstone project. It makes Cisco style configs for routers and switches from templates and can push them to a device over SSH. It saves a job history so I can see what I pushed.

What it does
- makes a router or switch config from a template
- checks the IP addresses first and rejects bad ones
- pushes the config over SSH if you give it a device IP
- saves each job with the time and a status (generated, success, or failed)
- the device password is only used for the connection and is not saved

How to run it
You need Python 3. MongoDB Atlas is optional, if you skip it the history just stays in memory.

1. py -m pip install -r requirements.txt
2. (optional) set MONGO_URI=your connection string  <- not in the code on purpose
3. py netorchestra_app.py
4. go to http://localhost:5000

If you didnt set MONGO_URI it says "MONGO_URI not set, using memory instead", thats fine, it just forgets the history when you restart.

Making a config without a device
POST to /push_config with no host and it gives back the config with status "generated".
{ "device_type": "switch", "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"} }
Router needs hostname, ip, mask, and gateway.

Pushing to a device
Same thing but add host, username, and password. You get back success or failed (failed is a 502 with the error).
{ "device_type": "switch", "host": "192.168.99.2", "username": "your username", "password": "your password", "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"} }

Job history
GET /job_history shows the last 10 jobs, newest first.

Stuff that doesnt work yet
- I only tested the SSH push on one Cisco IOSv switch in CML, not real gear
- you need paramiko 3.5.1 (its in requirements.txt), the newer one doesnt work with these Cisco images
- if the config changes the hostname the push can say failed even though the config went in, because the prompt changes in the middle. Keep the hostname the same as the device when testing
- the web page only makes configs, the SSH push is through the API
- not built yet: login, device inventory, topology diagram, YANG, NETCONF/RESTCONF, rollback, health checks, alerts
