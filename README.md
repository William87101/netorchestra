# NetOrchestra

NetOrchestra builds Cisco style config for routers and switches from templates, and can push the config to a device over SSH. Every job is saved in a job history (last 10 shown, newest first).

## What it does

- Builds a router or switch config from a template
- Checks the IP addresses before anything is built or pushed
- Pushes the config to a device over SSH (Netmiko) when a device IP is given
- Saves each job with a timestamp and a status (generated, success, or failed)
- The device password is only used for that one connection. It is never saved or logged

## What you need

- Python 3
- Windows, Mac, or Linux
- A MongoDB Atlas database is optional. If it is not set, the app keeps the job history in memory

## How to run it

1. Install the packages:

   py -m pip install -r requirements.txt

   (on Mac or Linux use python3 and pip3)

2. Optional. To use MongoDB Atlas, set your connection string first. Do not put it in the code.

   Windows (Command Prompt): set MONGO_URI=your connection string
   Mac or Linux: export MONGO_URI="your connection string"

3. Start the app:

   py netorchestra_app.py

4. Open http://localhost:5000 in a browser

If MONGO_URI is not set you will see "MONGO_URI not set, using memory instead". That is normal. The history just clears when the app restarts.

## Making a config only (no device)

Send a POST to /push_config with no host. It returns the config and the status "generated".

Example body:

{
  "device_type": "switch",
  "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"}
}

Router params are hostname, ip, mask, and gateway.

## Pushing to a device over SSH

Add host, username, and password to the same body:

{
  "device_type": "switch",
  "host": "192.168.99.2",
  "username": "your username",
  "password": "your password",
  "params": {"hostname": "SW1", "vlan_id": "50", "vlan_name": "TEST", "ip": "192.168.50.1", "mask": "255.255.255.0"}
}

The result is "success" or "failed". A failed push comes back as a 502 with the error message.

## Job history

GET /job_history shows the last 10 jobs, newest first.

## Known limits

- The SSH push was tested on one Cisco IOSv switch in a Cisco CML lab. It has not been tested on real hardware
- Use paramiko 3.5.1 (it is in requirements.txt). Newer versions removed the older SSH key exchange that these Cisco images use, and the connection fails
- If the config changes the device hostname, the push can report "failed" even though the config was applied, because the prompt changed during the push. Keep the hostname the same as the device when testing
- The web page (dashboard.html) makes configs. SSH push is done through the API
- Not built yet: login and roles, device inventory, topology diagram, YANG templates, NETCONF/RESTCONF, rollback, health checks, and alerts
