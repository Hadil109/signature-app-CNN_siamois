import requests
import re

print('TEST 4: Check HTML Source for JavaScript Errors and Form Structure')
print('='*60)
print()

try:
    response = requests.get('http://localhost:5000/enroll')
    html = response.text
    
    print('Scanning for error patterns in HTML:')
    
    error_patterns = [
        ('console.error', 'Error logging'),
        ('throw new Error', 'Error throwing'),
        ('undefined is not', 'Type error references'),
        ('SyntaxError', 'Syntax errors'),
        ('ReferenceError', 'Reference errors'),
        ('Cannot read property', 'Property access errors')
    ]
    
    found_errors = False
    for pattern, description in error_patterns:
        if pattern in html:
            found_errors = True
            print(f'  ! Found: {description} ({pattern})')
    
    if not found_errors:
        print('  V No obvious error patterns detected')
    
    print()
    print('Checking for form element:')
    
    if 'id=\"client-form\"' in html:
        print('  V Found: Form element with id=\"client-form\"')
        # Extract form tag
        form_match = re.search(r'<form[^>]*id=\"client-form\"[^>]*>', html)
        if form_match:
            print(f'    Form tag: {form_match.group(0)[:100]}...')
    else:
        print('  X No form with id=\"client-form\"')
    
    print()
    print('Checking for event listeners:')
    
    if 'addEventListener' in html:
        print('  V Found: addEventListener')
        matches = re.findall(r'addEventListener\s*\(\s*[\"\'](.*?)[\"\']', html)
        print(f'    Events: {list(set(matches))}')
    
    if 'onsubmit' in html:
        print('  V Found: onsubmit')
    
    if 'fetch(' in html or 'XMLHttpRequest' in html:
        print('  V Found: Fetch/AJAX calls')
    
    print()
    print('Checking form input fields:')
    
    input_fields = {
        'first_name': False,
        'last_name': False,
        'email': False,
        'cin': False
    }
    
    for field in input_fields:
        if f'name=\"{field}\"' in html:
            input_fields[field] = True
            print(f'  V Found: {field}')
        else:
            print(f'  X Not found: {field}')
    
except Exception as e:
    print(f'X Error: {e}')
