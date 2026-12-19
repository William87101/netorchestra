NetOrchestra

This is my capstone project. It makes Cisco style configs for routers and switches from templates and can push them to a device over SSH. It saves a job history so I can see what I pushed.

How to run it

You need Python 3. MongoDB Atlas is optional, and without it the job history just stays in memory. Run py -m pip install -r requirements.txt, then py netorchestra_app.py, and go to http://localhost:5000. If you want to use Atlas, set MONGO_URI to your connection string first, which is not in the code on purpose.

Using it

The web page makes the config. To push to a device, POST to /push_config with host, username, password, and params like this: { "device_type": "switch", "host": "192.168.99.2", "username": "your username", "password": "your password", "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"} }. You get back success or failed. GET /job_history shows the last 10 jobs, newest first.

Stuff that doesnt work yet

I only tested the SSH push on one Cisco IOSv switch in CML, not real gear. You need paramiko 3.5.1 (its in requirements.txt) because the newer one doesnt work with these Cisco images. If the config changes the hostname the push can say failed even though it went in, so keep the hostname the same as the device when testing. Login, device inventory, YANG, NETCONF/RESTCONF, rollback, and alerts are not built yet.
