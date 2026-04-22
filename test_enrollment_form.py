import time
import json
import requests
from datetime import datetime

print('='*70)
print('ENROLLMENT FORM TEST - Starting at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
print('='*70)
print()

# Generate unique CIN with timestamp
timestamp = str(int(time.time()))
cin = f'AUTO_{timestamp}'

# Test data
test_data = {
    'first_name': 'AutoTest',
    'last_name': 'Form2026',
    'email': 'autotest@example.com',
    'cin': cin
}

print(f'Test Data:')
print(json.dumps(test_data, indent=2))
print()

browser_test_success = False

try:
    print('PHASE 1: Testing via Playwright Browser Automation')
    print('-' * 70)
    
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as p:
        print('✓ Playwright imported successfully')
        print('  Launching Chromium browser...')
        
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        print('✓ Browser launched')
        
        # Navigate to enrollment page
        print(f'  Navigating to http://localhost:5000/enroll...')
        page.goto('http://localhost:5000/enroll', wait_until='networkidle')
        print('✓ Page loaded')
        
        # Wait a moment for page to settle
        time.sleep(1)
        
        # Get page title and content
        page_title = page.title()
        print(f'✓ Page title: {page_title}')
        
        # Fill in the form fields
        print()
        print('  Filling form fields:')
        
        # First Name
        page.fill('input[name="first_name"]', test_data['first_name'])
        print(f'    ✓ First Name: {test_data["first_name"]}')
        
        # Last Name
        page.fill('input[name="last_name"]', test_data['last_name'])
        print(f'    ✓ Last Name: {test_data["last_name"]}')
        
        # Email
        page.fill('input[name="email"]', test_data['email'])
        print(f'    ✓ Email: {test_data["email"]}')
        
        # CIN
        page.fill('input[name="cin"]', test_data['cin'])
        print(f'    ✓ CIN: {test_data["cin"]}')
        
        print()
        print('  Submitting form...')
        
        # Click submit button - looking for "Créer le compte"
        submit_button = page.locator('button:has-text("Créer le compte")')
        if submit_button.count() > 0:
            submit_button.click()
            print('✓ Submit button clicked')
            browser_test_success = True
        else:
            # Try alternate button selectors
            alt_button = page.locator('button[type="submit"]')
            if alt_button.count() > 0:
                alt_button.click()
                print('✓ Submit button (type=submit) clicked')
                browser_test_success = True
            else:
                print('✗ Submit button not found')
        
        # Wait for navigation/response
        print('  Waiting 3 seconds for page transition...')
        time.sleep(3)
        
        # Check if we moved to Step 2
        current_url = page.url
        print(f'✓ Current URL: {current_url}')
        
        # Look for step 2 indicators
        page_content = page.content()
        
        if 'step 2' in page_content.lower() or 'signature' in page_content.lower() or 'upload' in page_content.lower():
            print('✓ STEP 2 PAGE DETECTED - Signatures section found!')
        elif 'step 1' in page_content.lower() or 'enroll' in current_url.lower():
            print('✗ Still on Step 1 / Enrollment page')
        else:
            print('? Unknown page state')
        
        # Take a screenshot
        print()
        print('  Taking screenshot...')
        screenshot_path = 'enrollment_test_result.png'
        page.screenshot(path=screenshot_path)
        print(f'✓ Screenshot saved: {screenshot_path}')
        
        browser.close()
        print('✓ Browser closed')

except ImportError as e:
    print(f'✗ Playwright not available: {e}')
    print('  Browser automation test skipped - using API fallback')
except Exception as e:
    print(f'✗ Error during browser test: {e}')

print()
print('PHASE 2: Testing via API')
print('-' * 70)

try:
    # Test if client was created
    print(f'Making POST request to /api/clients...')
    
    api_test_data = {
        'first_name': test_data['first_name'],
        'last_name': test_data['last_name'],
        'email': test_data['email'],
        'cin': test_data['cin']
    }
    
    response = requests.post('http://localhost:5000/api/clients', json=api_test_data)
    print(f'✓ Status Code: {response.status_code}')
    
    if response.status_code in [200, 201]:
        response_data = response.json()
        print('✓ Client created successfully via API')
        print(f'  Response: {json.dumps(response_data, indent=2)[:200]}')
    else:
        print(f'✗ Failed to create client. Response: {response.text[:200]}')
    
except Exception as e:
    print(f'✗ Error: {e}')

print()
print('PHASE 3: Verifying Client in API List')
print('-' * 70)

try:
    print(f'Fetching /api/clients list...')
    response = requests.get('http://localhost:5000/api/clients')
    print(f'✓ Status Code: {response.status_code}')
    
    if response.status_code == 200:
        response_data = response.json()
        
        # Handle both list and dict responses
        clients = response_data
        if isinstance(response_data, dict):
            if 'clients' in response_data:
                clients = response_data['clients']
        
        if isinstance(clients, list):
            print(f'✓ Retrieved {len(clients)} clients from list')
            
            # Find our test client
            found_client = None
            for client in clients:
                if client.get('cin') == cin:
                    found_client = client
                    break
            
            if found_client:
                print(f'✓✓ FOUND TEST CLIENT IN LIST!')
                print(json.dumps(found_client, indent=2))
            else:
                print(f'✗ Test client with CIN={cin} not found in list')
                print(f'  Checking last 3 clients in list:')
                for client in clients[-3:]:
                    print(f'    - {client.get("first_name", "?")} {client.get("last_name", "?")} ({client.get("cin", "?")})')
        else:
            print(f'✗ Unexpected response format: {type(clients)}')
    else:
        print(f'✗ Failed to fetch clients. Status: {response.status_code}')
        
except Exception as e:
    print(f'✗ Error: {e}')

print()
print('='*70)
print('TEST COMPLETE')
print('='*70)
