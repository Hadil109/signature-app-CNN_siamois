from PIL import ImageGrab
import subprocess
import time
import requests

# First, fetch and analyze the HTML
response = requests.get('http://localhost:5000')
html = response.text

print('=== Page Analysis ===')
print(f'Status: {response.status_code}')
print(f'Content length: {len(html)}')

# Check for light theme indicators
print('\n=== Theme Analysis ===')
if 'light' in html.lower():
    print('✓ Light theme keyword found')
if 'background: white' in html.lower() or 'background:white' in html.lower():
    print('✓ White background CSS found')
if '#f5f5f5' in html:
    print('✓ Light gray background color found')
if '#c672a6' in html or 'c672a6' in html.lower():
    print('✓ Rose/pink accent color (#c672a6) found')
    
# Check for specific theme classes
if 'light-theme' in html.lower():
    print('✓ light-theme class found')
if 'dark-theme' not in html.lower():
    print('✓ No dark-theme class found')

# Open the URL in the default browser
print('\n=== Opening Browser ===')
subprocess.Popen(['explorer', 'http://localhost:5000'])

# Wait for browser to open and load
time.sleep(5)

# Take screenshot
print('=== Taking Screenshot ===')
screenshot = ImageGrab.grab()
screenshot_path = 'screenshot.png'
screenshot.save(screenshot_path)
print(f'✓ Screenshot saved to: {screenshot_path}')
print(f'  Size: {screenshot.size}')
