import requests
import json

print("=== TESTING CURRENT APPLICATION STATE ===\n")

try:
    # Test 1: Check server is running
    print("1. Testing server connection...")
    response = requests.get("http://localhost:5000/")
    print(f"   Server Status: {response.status_code}")
except Exception as e:
    print(f"   Server not responding: {e}")
    exit(1)

try:
    # Test 2: Check clients list API
    print("\n2. Testing GET /api/clients...")
    response = requests.get("http://localhost:5000/api/clients")
    print(f"   Status: {response.status_code}")
    data = response.json()
    if isinstance(data, list):
        print(f"   Clients count: {len(data)}")
        if len(data) > 0:
            first_client = data[0]
            print(f"   First client keys: {list(first_client.keys())}")
    elif isinstance(data, dict):
        if "clients" in data:
            print(f"   Clients count: {len(data['clients'])}")
        print(f"   Response keys: {list(data.keys())}")
    else:
        print(f"   Response type: {type(data)}")
        print(f"   Response: {str(data)[:200]}")
except Exception as e:
    print(f"   Error: {e}")

try:
    # Test 3: Check clients HTML page
    print("\n3. Testing GET /clients (HTML page)...")
    response = requests.get("http://localhost:5000/clients")
    print(f"   Status: {response.status_code}")
    print(f"   Content size: {len(response.text)} bytes")
    if "clients" in response.text.lower() or "client" in response.text.lower():
        print("   V Page contains client content")
except Exception as e:
    print(f"   Error: {e}")

try:
    # Test 4: Check verify page
    print("\n4. Testing GET /verify (Verify page)...")
    response = requests.get("http://localhost:5000/verify")
    print(f"   Status: {response.status_code}")
    print(f"   Content size: {len(response.text)} bytes")
except Exception as e:
    print(f"   Error: {e}")

print("\n=== DIAGNOSTIC COMPLETE ===")
