import requests
import json

print('TEST 2d: GET Client by ID to verify creation')
print('='*60)

client_id = '73de6c81'
print(f'Fetching client with ID: {client_id}')
print()

try:
    response = requests.get(f'http://localhost:5000/api/clients/{client_id}')
    print(f'Status Code: {response.status_code}')
    
    if response.status_code == 200:
        client = response.json()
        print('V CLIENT EXISTS:')
        print(json.dumps(client, indent=2))
    else:
        print(f'X Error: Status {response.status_code}')
        print(f'Response: {response.text}')
except Exception as e:
    print(f'X Error: {e}')
