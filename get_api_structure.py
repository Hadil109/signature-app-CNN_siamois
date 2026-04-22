import requests
import json

print("Testing /api/clients endpoint with adequate timeout...\n")

try:
    # Use a longer timeout since the server is slow
    response = requests.get('http://localhost:5000/api/clients', timeout=30)
    print(f"Status Code: {response.status_code}")
    print(f"\nRaw Response Text (first 800 chars):\n{response.text[:800]}\n")
    
    data = response.json()
    print(f"JSON Response Type: {type(data)}")
    print(f"JSON Top-level Keys: {list(data.keys()) if isinstance(data, dict) else 'NOT A DICT'}")
    
    if isinstance(data, dict):
        print(f"\nResponse Structure:")
        for key in data.keys():
            value = data[key]
            if key == 'clients' and isinstance(value, list):
                print(f"  '{key}': list with {len(value)} items")
                if len(value) > 0:
                    print(f"\n  First client object:")
                    print(f"  {json.dumps(value[0], indent=4, default=str)}")
            elif isinstance(value, dict):
                print(f"  '{key}': dict with keys {list(value.keys())}")
            elif isinstance(value, list):
                print(f"  '{key}': list with {len(value)} items")
            else:
                print(f"  '{key}': {value}")
                
except Exception as e:
    print(f"Error: {e}")
