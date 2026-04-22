import requests
import json
import time

print('='*60)
print('TEST 1: Create Client with Unique Timestamp CIN')
print('='*60)

timestamp = str(int(time.time()))
cin = f'unique_cin_{timestamp}'

client_data = {
    'first_name': 'NewTest',
    'last_name': 'User2026',
    'email': 'newtest@example.com',
    'cin': cin
}

print(f'Creating client with:')
print(json.dumps(client_data, indent=2))
print()

try:
    response = requests.post('http://localhost:5000/api/clients', json=client_data)
    print(f'Status Code: {response.status_code}')
    print(f'Response:')
    response_json = response.json()
    print(json.dumps(response_json, indent=2))
    
    if response.status_code in [200, 201]:
        print(f'V SUCCESS: Client created')
        if 'client_id' in response_json:
            print(f'  Client ID: {response_json["client_id"]}')
        if 'id' in response_json:
            print(f'  ID: {response_json["id"]}')
    else:
        print(f'X FAILED: Status code {response.status_code}')
except Exception as e:
    print(f'X Error: {e}')

print()
print('='*60)
print('TEST 2: Verify Client in /api/clients List')
print('='*60)
print()

try:
    response = requests.get('http://localhost:5000/api/clients')
    print(f'Status Code: {response.status_code}')
    response_json = response.json()
    
    clients = response_json
    if isinstance(response_json, dict):
        if 'clients' in response_json:
            clients = response_json['clients']
        else:
            clients = response_json
    
    if isinstance(clients, list):
        print(f'Total clients in list: {len(clients)}')
        
        new_client = [c for c in clients if c.get('cin') == cin]
        
        if new_client:
            print(f'V FOUND: New client in list')
            print(json.dumps(new_client[0], indent=2))
        else:
            print(f'X NOT FOUND: Client with CIN {cin} not in list')
except Exception as e:
    print(f'X Error: {e}')
