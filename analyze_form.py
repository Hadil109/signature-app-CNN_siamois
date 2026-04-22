import requests
import re

response = requests.get('http://localhost:5000/enroll')
html = response.text

print('=== ANALYZING /enroll FORM ===\n')

# Extract form information
if '<form' in html.lower():
    print('Form found')
    # Try to find form method and action
    form_match = re.search(r'<form[^>]*method=.*?(\w+)[^>]*action=.*?([^>]*)', html, re.IGNORECASE)
    if form_match:
        print(f'  Method: {form_match.group(1)}')
        print(f'  Action: {form_match.group(2)}')

# Check for JavaScript form handling
print('\nScanning for form submission handling:')
if 'POST' in html:
    print('  - POST method referenced in code')
if 'submit' in html.lower():
    print('  - Submit handler found')
if 'fetch' in html.lower():
    print('  - fetch() API used')

# Look for specific field patterns
if 'firstName' in html:
    print('  V firstName field present')
if 'lastName' in html:
    print('  V lastName field present')
if 'CIN' in html or 'cin' in html:
    print('  V CIN field present')

# Save first 1000 chars of form
print('\n=== FORM HTML ===')
form_start = html.lower().find('<form')
if form_start >= 0:
    form_end = html.find('</form>', form_start)
    if form_end > 0:
        form_snippet = html[form_start:min(form_start+800, form_end)]
        print(form_snippet)
