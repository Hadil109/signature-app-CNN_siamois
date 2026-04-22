import requests
import json
import socket

print("=== TESTING CURRENT APPLICATION STATE ===\n")

# Set a shorter timeout
requests.adapters.DEFAULT_RETRIES = 3
session = requests.Session()
session.timeout = 3

try:
    # Test 1: Check server is running
    print("1. Testing server connection...")
    response = session.get("http://localhost:5000/", timeout=3)
    print(f"   Server Status: {response.status_code}")
except requests.exceptions.Timeout:
    print("   ERROR: Connection timeout - server is not responding in time")
except requests.exceptions.ConnectionError as e:
    print(f"   ERROR: Connection failed: {e}")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    # Test 2: Check clients list API
    print("\n2. Testing GET /api/clients...")
    response = session.get("http://localhost:5000/api/clients", timeout=3)
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Response type: {type(data)}")
    if isinstance(data, list):
        print(f"   Clients count: {len(data)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n=== DIAGNOSTIC COMPLETE ===")
