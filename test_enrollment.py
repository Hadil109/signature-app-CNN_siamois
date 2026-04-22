import requests
import json

print('=== TESTING ENROLLMENT FLOW ===\n')

# Test 1: Check enroll page
print('1. Testing /enroll endpoint:')
try:
    response = requests.get('http://localhost:5000/enroll')
    print(f'   Status Code: {response.status_code}')
    print(f'   Content length: {len(response.text)} bytes')
    if 'form' in response.text.lower():
        print('   V Form found in HTML')
    if 'email' in response.text.lower():
        print('   V Email field found')
    if 'cin' in response.text.lower():
        print('   V CIN field found')
except Exception as e:
    print(f'   X Error: {e}')

print('\n2. Testing form submission with POST to /enroll:')
try:
    form_data = {
        'firstName': 'Test',
        'lastName': 'User',
        'email': 'test@example.com',
        'cin': 'TEST123'
    }
    response = requests.post('http://localhost:5000/enroll', json=form_data)
    print(f'   Status Code: {response.status_code}')
    print(f'   Response: {response.text[:500]}')
    if response.status_code == 200:
        print('   V POST request successful')
except Exception as e:
    print(f'   X Error: {e}')

print('\n3. Testing /verify endpoint:')
try:
    response = requests.get('http://localhost:5000/verify')
    print(f'   Status Code: {response.status_code}')
    print(f'   Page contains "upload": {("upload" in response.text.lower())}')
except Exception as e:
    print(f'   X Error: {e}')

print('\n4. Testing /clients endpoint:')
try:
    response = requests.get('http://localhost:5000/clients')
    print(f'   Status Code: {response.status_code}')
    if response.status_code == 200:
        try:
            data = response.json()
            print(f'   Response is JSON: True')
            if isinstance(data, list):
                print(f'   V Client list returned with {len(data)} entries')
        except:
            print(f'   Response content: {response.text[:300]}')
except Exception as e:
    print(f'   X Error: {e}')
