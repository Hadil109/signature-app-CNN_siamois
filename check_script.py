import requests

response = requests.get('http://localhost:5000/enroll')
html = response.text

print('=== LOOKING FOR JAVASCRIPT FORM HANDLING ===\n')

# Extract the script section
script_start = html.find('<script')
if script_start >= 0:
    script_end = html.find('</script>', script_start)
    script_content = html[script_start:script_end+9]
    
    # Look for form submission
    if 'client-form' in script_content or 'form' in script_content.lower():
        print('Found script handling form')
        # Extract just the relevant parts
        lines = script_content.split('\n')
        for i, line in enumerate(lines):
            if 'addEventListener' in line or 'submit' in line.lower() or 'fetch' in line.lower() or 'POST' in line:
                print(f'  Line {i}: {line.strip()[:100]}')

# Check if form actually has method attribute
if '<form id=\"client-form\"' in html:
    form_line = [l for l in html.split('\n') if '<form id=\"client-form\"' in l][0]
    print(f'\nForm tag: {form_line.strip()[:150]}')

# Look for all input fields
print('\n=== FORM FIELDS ===')
if 'name=\"cin\"' in html or 'name=\"CIN\"' in html:
    print('  V CIN field found (name=cin)')
if 'name=\"first_name\"' in html:
    print('  V first_name field found')
if 'name=\"last_name\"' in html:
    print('  V last_name field found')
if 'name=\"email\"' in html:
    print('  V email field found')
