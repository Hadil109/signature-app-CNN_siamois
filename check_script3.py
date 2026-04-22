import requests
import re

response = requests.get('http://localhost:5000/enroll')
html = response.text

# Find the script section
script_start = html.find('<script')
script_end = html.find('</script>', script_start) + 9
script_content = html[script_start:script_end]

print('=== JAVASCRIPT FORM HANDLER ===\n')

# Look for fetch URL
fetch_matches = re.findall(r'fetch\s*\(\s*['\''\"](.*?)['\''\"]\s*', script_content)
if fetch_matches:
    for url in fetch_matches:
        print(f'Fetch URL found: {url}')

# Look for the form submit handler
if 'addEventListener' in script_content and 'submit' in script_content:
    print('Form submit event listener found')
    
# Print a snippet of the script to see the structure
lines = script_content.split('\n')
print('\n=== SCRIPT SNIPPET (first 25 lines) ===')
for i, line in enumerate(lines[:25]):
    if len(line.strip()) > 0:
        print(f'{line[:120]}')
