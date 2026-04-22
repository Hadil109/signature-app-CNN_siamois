import requests
import time

time.sleep(3)
print('=== Testing Flask Server ===')
print()

# Test /verify endpoint
print('Testing /verify endpoint:')
try:
    response_verify = requests.get('http://localhost:5000/verify', timeout=5)
    print(f'Status Code: {response_verify.status_code}')
    print()
    if response_verify.status_code == 200:
        content = response_verify.text
        print('Checking for JavaScript files in /verify response:')
        
        if 'verify.js' in content:
            print('[✓] verify.js reference found in HTML')
        else:
            print('[✗] verify.js NOT found in HTML')
except Exception as e:
    print(f'[✗] Error testing /verify: {e}')

print()
print('-' * 50)
print()

# Test /enroll endpoint
print('Testing /enroll endpoint:')
try:
    response_enroll = requests.get('http://localhost:5000/enroll', timeout=5)
    print(f'Status Code: {response_enroll.status_code}')
    print()
    if response_enroll.status_code == 200:
        content = response_enroll.text
        print('Checking for JavaScript files in /enroll response:')
        
        if 'enroll.js' in content:
            print('[✓] enroll.js reference found in HTML')
        else:
            print('[✗] enroll.js NOT found in HTML')
except Exception as e:
    print(f'[✗] Error testing /enroll: {e}')
