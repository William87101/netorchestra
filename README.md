# NetOrchestra

This is my capstone project. It makes Cisco style configs for routers and switches from templates and can push them to a device over SSH. Every job gets saved in a job history so I can see what I pushed.

## What it does

- Makes a router or switch config from a template
- Checks the IP addresses first so a bad IP gets rejected
- Pushes the config to a device over SSH if you give it a device IP
- Saves each job with the time and a status (generated, success, or failed)
- The device password is only used for the one connection, it does not get saved

## What you need

- Python 3
- A MongoDB Atlas database is optional. If you skip it the job history just stays in memory

## How to run it

1. Install the packages

   py -m pip install -r requirements.txt

2. Optional, if you want to use MongoDB Atlas set your connection string first (it is not in the code on purpose)

   Windows: set MONGO_URI=your connection string

3. Start it

   py netorchestra_app.py

4. Go to http://localhost:5000

If you did not set MONGO_URI it says "MONGO_URI not set, using memory instead". That is fine, it just forgets the history when you restart it.

## Making a config without a device

POST to /push_config with no host and it gives back the config with the status "generated".

{ "device_type": "switch", "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"} }

Router needs hostname, ip, mask, and gateway.

## Pushing to a device

Same thing but add host, username, and password.

{ "device_type": "switch", "host": "192.168.99.2", "username": "your username", "password": "your password", "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"} }

You get back success or failed. If it fails you get a 502 and the error.

## Job history

GET /job_history shows the last 10 jobs, newest first.

## Things that do not work yet

- I only tested the SSH push on one Cisco IOSv switch in CML, not on real gear
- You need paramiko 3.5.1 (it is in requirements.txt). The newer one does not work with these Cisco images
- If the config changes the hostname on the device the push can say failed even though the config went in, because the prompt changes in the middle. Keep the hostname the same as the device when you test
- The web page only makes configs. The SSH push is done through the API
- Not built yet: login, device inventory, topology diagram, YANG, NETCONF/RESTCONF, rollback, health checks, alerts
