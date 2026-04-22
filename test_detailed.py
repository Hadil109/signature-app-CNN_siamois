import requests
import json

print("=== DETAILED APPLICATION STATE TEST ===\n")

session = requests.Session()

try:
    print("1. GET /api/clients - Full Response:")
    response = session.get("http://localhost:5000/api/clients", timeout=5)
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Response keys: {list(data.keys())}")
    
    if isinstance(data, dict):
        for key in data.keys():
            value = data[key]
            if isinstance(value, list):
                print(f"   - {key}: list with {len(value)} items")
                if len(value) > 0:
                    print(f"      First item keys: {list(value[0].keys())}")
            else:
                print(f"   - {key}: {type(value).__name__}")
    
    # Try to get the clients list
    if 'clients' in data:
        clients = data['clients']
        print(f"\n   Total Clients: {len(clients)}")
    elif isinstance(data, list):
        print(f"\n   Total Clients: {len(data)}")
    else:
        print(f"\n   Response preview: {json.dumps(data, indent=2)[:500]}")
        
except Exception as e:
    print(f"   Error: {e}")

try:
    print("\n2. GET /clients - HTML Page:")
    response = session.get("http://localhost:5000/clients", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Content size: {len(response.text)} bytes")
    
except Exception as e:
    print(f"   Error: {e}")

try:
    print("\n3. GET /verify - HTML Page:")
    response = session.get("http://localhost:5000/verify", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Content size: {len(response.text)} bytes")
    
except Exception as e:
    print(f"   Error: {e}")

try:
    print("\n4. GET /enroll - HTML Page:")
    response = session.get("http://localhost:5000/enroll", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Content size: {len(response.text)} bytes")
    
except Exception as e:
    print(f"   Error: {e}")

print("\n=== TEST COMPLETE ===")
