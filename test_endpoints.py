import requests
import time

time.sleep(3)
print('=== Testing Flask Server ===')
print()

# Test /verify endpoint
print('Testing /verify endpoint:')
try:
    response_verify = requests.get('http://localhost:5000/verify')
    print(f'Status Code: {response_verify.status_code}')
    print()
    if response_verify.status_code == 200:
        content = response_verify.text
        print('Checking for JavaScript fixes in /verify:')
        print()
        
        # Check for verify.js
        if 'verify.js' in content:
            print('[✓] verify.js is loaded')
        else:
            print('[✗] verify.js NOT found')
        print()
except Exception as e:
    print(f'[✗] Error: {e}')

print()

# Test /enroll endpoint
print('Testing /enroll endpoint:')
try:
    response_enroll = requests.get('http://localhost:5000/enroll')
    print(f'Status Code: {response_enroll.status_code}')
    print()
    if response_enroll.status_code == 200:
        content = response_enroll.text
        print('Checking for JavaScript fixes in /enroll:')
        print()
        
        # Check for enroll.js
        if 'enroll.js' in content:
            print('[✓] enroll.js is loaded')
        else:
            print('[✗] enroll.js NOT found')
        print()
except Exception as e:
    print(f'[✗] Error: {e}')
