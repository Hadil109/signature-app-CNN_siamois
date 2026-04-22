import requests
import time
import json

# Wait for server to start
time.sleep(3)
print('=' * 60)
print('FLASK SERVER AND SIGNATURE VERIFICATION TEST')
print('=' * 60)
print()

# Test 1: Check if server is running
print('[TEST 1] Checking server status on http://localhost:5000/')
try:
    response = requests.get('http://localhost:5000/', timeout=5)
    print(f'  Status Code: {response.status_code}')
    status_text = 'RUNNING' if response.status_code == 200 else 'NOT RESPONDING CORRECTLY'
    print(f'  Server is {status_text}')
except Exception as e:
    print(f'  ERROR: {e}')
    exit(1)

print()
print('-' * 60)
print()

# Test 2: Get list of enrolled clients
print('[TEST 2] Getting enrolled clients from /api/clients')
try:
    response = requests.get('http://localhost:5000/api/clients', timeout=5)
    print(f'  Status Code: {response.status_code}')
    if response.status_code == 200:
        clients = response.json()
        print(f'  Number of clients: {len(clients)}')
        if len(clients) > 0:
            print(f'  First client ID: {clients[0]}')
            first_client = clients[0]
        else:
            print('  WARNING: No clients enrolled!')
            first_client = None
    else:
        print(f'  ERROR: Got status {response.status_code}')
        first_client = None
except Exception as e:
    print(f'  ERROR: {e}')
    first_client = None

print()
print('-' * 60)
print()

# Test 3: Check /verify endpoint
print('[TEST 3] Checking /verify endpoint')
try:
    response = requests.get('http://localhost:5000/verify', timeout=5)
    print(f'  Status Code: {response.status_code}')
    if response.status_code == 200:
        print('  [V] /verify endpoint is accessible')
        if 'verify.js' in response.text:
            print('  [V] verify.js is loaded in HTML')
        else:
            print('  [?] verify.js not found in HTML')
except Exception as e:
    print(f'  ERROR: {e}')

print()
print('-' * 60)
print()

# Test 4: Check /enroll endpoint
print('[TEST 4] Checking /enroll endpoint')
try:
    response = requests.get('http://localhost:5000/enroll', timeout=5)
    print(f'  Status Code: {response.status_code}')
    if response.status_code == 200:
        print('  [V] /enroll endpoint is accessible')
        if 'enroll.js' in response.text:
            print('  [V] enroll.js is loaded in HTML')
        else:
            print('  [?] enroll.js not found in HTML')
except Exception as e:
    print(f'  ERROR: {e}')

print()
print('-' * 60)
print()

# Test 5: Check /dashboard endpoint
print('[TEST 5] Checking /dashboard endpoint')
try:
    response = requests.get('http://localhost:5000/dashboard', timeout=5)
    print(f'  Status Code: {response.status_code}')
    if response.status_code == 200:
        print('  [V] /dashboard endpoint is accessible')
except Exception as e:
    print(f'  ERROR: {e}')

print()
print('=' * 60)
print('TEST COMPLETE')
print('=' * 60)