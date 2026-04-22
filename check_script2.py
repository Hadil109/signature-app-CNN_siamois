import requests

response = requests.get('http://localhost:5000/enroll')
html = response.text

# Find the script section
script_start = html.find('<script')
script_end = html.find('</script>', script_start) + 9
script_content = html[script_start:script_end]

print('=== JAVASCRIPT FORM HANDLER ===\n')

# Look for fetch URL
import re
fetch_match = re.search(r'fetch\(['\"]([^'\"]+)['\"]', script_content)
if fetch_match:
    print(f'Fetch URL: {fetch_match.group(1)}')

# Look for the form submit handler
if \"addEventListener('submit'\" in script_content or 'addEventListener(\"submit\"' in script_content:
    print('Form submit event listener found')
    
# Print a snippet of the script
lines = script_content.split('\n')
print('\n=== SCRIPT SNIPPET ===')
for i, line in enumerate(lines):
    if len(line.strip()) > 0:
        print(f'{i:3}: {line[:100]}')
        if i > 20:
            print('...')
            break
