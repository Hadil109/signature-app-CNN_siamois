import requests

print("=== APPLICATION STATE VERIFICATION ===\n")

session = requests.Session()

try:
    print("Testing server with 10-second timeout...")
    response = session.get("http://localhost:5000/", timeout=10)
    print(f"Server Status: {response.status_code}")
except requests.exceptions.Timeout:
    print("ERROR: Connection timeout - server is not responding in time")
except Exception as e:
    print(f"ERROR: {e}")

try:
    print("\nTesting /api/clients with 10-second timeout...")
    response = session.get("http://localhost:5000/api/clients", timeout=10)
    print(f"Status: {response.status_code}")
    data = response.json()
    if 'clients' in data:
        print(f"Total clients: {len(data['clients'])}")
except requests.exceptions.Timeout:
    print("ERROR: Connection timeout")
except Exception as e:
    print(f"ERROR: {e}")

print("\nTest completed.")
