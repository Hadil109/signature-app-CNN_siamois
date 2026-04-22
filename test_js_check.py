import requests
import re
import json

print('TEST 3: Check enroll.html for JavaScript Files')
print('='*60)
print()

try:
    response = requests.get('http://localhost:5000/enroll')
    html = response.text
    
    print(f'Page Status Code: {response.status_code}')
    print(f'Page Size: {len(html)} bytes')
    print()
    
    js_files = {
        '/static/js/main.js': False,
        '/static/js/enroll.js': False
    }
    
    for js_file in js_files:
        if js_file in html:
            js_files[js_file] = True
            print(f'V FOUND: {js_file}')
        else:
            print(f'X NOT FOUND: {js_file}')
    
    print()
    print('Checking all script tags:')
    print()
    
    script_tags = re.findall(r'<script[^>]*src=\"([^\"]+)\"', html)
    print(f'Script tags found: {len(script_tags)}')
    for i, src in enumerate(script_tags, 1):
        print(f'  {i}. {src}')
    
except Exception as e:
    print(f'X Error: {e}')
