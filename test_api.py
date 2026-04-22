import requests
import json

print('=== TEST 1: POST /api/clients - Create New Client ===')
print()
try:
    client_data = {
        'first_name': 'TestClient',
        'last_name': 'Dupont',
        'email': 'test@example.com',
        'cin': 'TEST001'
    }
    response = requests.post('http://localhost:5000/api/clients', json=client_data)
    print(f'Status Code: {response.status_code}')
    print('Response:')
    try:
        response_json = response.json()
        print(json.dumps(response_json, indent=2))
    except:
        print(response.text)
except Exception as e:
    print(f'Error: {e}')

print()
print()
print('=== TEST 2: GET /api/clients - List All Clients ===')
print()
try:
    response = requests.get('http://localhost:5000/api/clients')
    print(f'Status Code: {response.status_code}')
    print('Response:')
    try:
        response_json = response.json()
        print(json.dumps(response_json, indent=2))
        
        if isinstance(response_json, list):
            print(f'Total clients in list: {len(response_json)}')
        elif isinstance(response_json, dict):
            if 'clients' in response_json:
                client_count = len(response_json['clients'])
                print(f'Total clients: {client_count}')
            if 'total' in response_json:
                print(f'Total count: {response_json["total"]}')
    except:
        print(response.text)
except Exception as e:
    print(f'Error: {e}')

print()
print()
print('=== TEST 3: Check if New Client Appears in List ===')
print()
try:
    response = requests.get('http://localhost:5000/api/clients')
    response_json = response.json()
    
    found = False
    if isinstance(response_json, list):
        for client in response_json:
            if client.get('first_name') == 'TestClient' and client.get('last_name') == 'Dupont':
                print('V NEW CLIENT FOUND IN LIST:')
                print(json.dumps(client, indent=2))
                found = True
                break
    elif isinstance(response_json, dict) and 'clients' in response_json:
        for client in response_json['clients']:
            if client.get('first_name') == 'TestClient' and client.get('last_name') == 'Dupont':
                print('V NEW CLIENT FOUND IN LIST:')
                print(json.dumps(client, indent=2))
                found = True
                break
    
    if not found:
        print('X New client NOT found in list')
except Exception as e:
    print(f'Error: {e}')
