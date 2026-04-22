import requests
import json

print("Testing /api/clients endpoint...\n")

try:
    response = requests.get('http://localhost:5000/api/clients', timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"\nRaw Response Text (first 500 chars):\n{response.text[:500]}\n")
    
    data = response.json()
    print(f"JSON Response Type: {type(data)}")
    print(f"JSON Keys: {list(data.keys()) if isinstance(data, dict) else 'NOT A DICT'}")
    
    if isinstance(data, dict):
        for key in data.keys():
            value = data[key]
            if key == 'clients' and isinstance(value, list):
                print(f"\n'clients' key contains list with {len(value)} items")
                if len(value) > 0:
                    print(f"First client structure:\n{json.dumps(value[0], indent=2, default=str)}")
            else:
                print(f"'{key}': {value} (type: {type(value).__name__})")
except Exception as e:
    print(f"Error: {e}")
