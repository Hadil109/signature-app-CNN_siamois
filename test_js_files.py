import requests
import json

print('TEST 5: Check JavaScript File Sizes and Content')
print('='*60)
print()

files_to_check = [
    '/static/js/main.js',
    '/static/js/enroll.js'
]

for js_file in files_to_check:
    try:
        response = requests.get(f'http://localhost:5000{js_file}')
        
        if response.status_code == 200:
            size_kb = len(response.text) / 1024
            print(f'V {js_file}')
            print(f'  Status: 200')
            print(f'  Size: {size_kb:.2f} KB')
            
            # Check for common patterns
            content = response.text
            if 'addEventListener' in content:
                print(f'  V Contains: addEventListener')
            if 'fetch' in content:
                print(f'  V Contains: fetch')
            if 'POST' in content or 'post' in content:
                print(f'  V Contains: POST request')
            if 'console.log' in content:
                print(f'  V Contains: console.log')
            if 'console.error' in content:
                print(f'  V Contains: console.error')
            
            # Show first few lines
            lines = content.split('\n')
            print(f'  First 3 lines:')
            for line in lines[:3]:
                if line.strip():
                    print(f'    {line.strip()[:80]}')
        else:
            print(f'X {js_file} - Status: {response.status_code}')
    except Exception as e:
        print(f'X {js_file} - Error: {e}')
    
    print()
