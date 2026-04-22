import requests
import re

response = requests.get('http://localhost:5000/enroll')
html = response.text

# Find the script section
script_start = html.find('<script')
script_end = html.find('</script>', script_start) + 9
script_content = html[script_start:script_end]

print('=== JAVASCRIPT FORM HANDLER ===')
print()

# Print entire script
print(script_content)
