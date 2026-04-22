import requests
import json

print('Testing API connection with extended timeout...')
try:
    response = requests.get('http://localhost:5000/api/clients', timeout=30)
    data = response.json()
    clients = data['clients']
    keys = list(data.keys())
    print(f'V Status: {response.status_code}')
    print(f'V Total clients: {len(clients)}')
    print(f'V Response keys: {keys}')
    print(f'V API is working correctly')
except Exception as e:
    print(f'X Error: {e}')
