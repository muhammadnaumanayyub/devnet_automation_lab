import requests
import json
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://sandboxdnac.cisco.com"
USERNAME = "devnetuser"
PASSWORD = "Cisco123!"

def get_token():
    url = f"{BASE_URL}/dna/system/api/v1/auth/token"
    response = requests.post(
        url,
        auth=(USERNAME, PASSWORD),
        headers={"Content-Type": "application/json"},
        verify=False
    )
    token = response.json()["Token"]
    print("[OK] Token received successfully")
    return token

def get_devices(token):
    url = f"{BASE_URL}/dna/intent/api/v1/network-device"
    headers = {
        "X-Auth-Token": token,
        "Content-Type": "application/json"
    }
    response = requests.get(url, headers=headers, verify=False)
    devices = response.json()["response"]
    print(f"[OK] Found {len(devices)} devices")
    return devices

def get_interfaces(token, device_id):
    url = f"{BASE_URL}/dna/intent/api/v1/interface/network-device/{device_id}"
    headers = {
        "X-Auth-Token": token,
        "Content-Type": "application/json"
    }
    response = requests.get(url, headers=headers, verify=False)
    return response.json().get("response", [])

def main():
    print("=" * 55)
    print("  DNA Center Automation — Interface Status Report")
    print("=" * 55)

    token   = get_token()
    devices = get_devices(token)

    down_report = []

    for device in devices:
        hostname = device["hostname"]
        dev_id   = device["id"]
        print(f"\nChecking: {hostname}")

        interfaces = get_interfaces(token, dev_id)

        if not interfaces:
            print("  No interface data available")
            continue

        for iface in interfaces:
            name   = iface.get("portName", "unknown")
            status = iface.get("status", "unknown")

            if status == "down":
                down_report.append({
                    "device":    hostname,
                    "interface": name,
                    "status":    status
                })
                print(f"  [DOWN] {name}")
            else:
                print(f"  [UP]   {name}")

    print("\n" + "=" * 55)
    print(f"  REPORT: {len(down_report)} DOWN interface(s) found")
    print("=" * 55)

    for item in down_report:
        print(f"  >> {item['device']} — {item['interface']}")

    print()

main()
