import time
import json
from datetime import datetime
from playwright.sync_api import sync_playwright

print("="*80)
print("COMPLETE ENROLLMENT WORKFLOW TEST")
print("="*80)

test_data = {
    'first_name': 'TestNew',
    'last_name': f'Client{int(datetime.now().timestamp())}',
    'email': f'test{int(datetime.now().timestamp())}@example.com',
    'cin': f'TEST{int(datetime.now().timestamp())}'
}

print(f"\nTest Data: {json.dumps(test_data, indent=2)}")

# STEP 1: Create client via enrollment form
print("\n" + "="*80)
print("STEP 1: Create client via /enroll form")
print("="*80)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    
    messages = []
    page.on("console", lambda msg: messages.append(f"[{msg.type}] {msg.text}"))
    
    try:
        print("\n1. Navigating to /enroll...")
        page.goto("http://localhost:5000/enroll", wait_until="networkidle")
        print("   V Page loaded")
        
        print("\n2. Filling form...")
        page.fill('input[name="first_name"]', test_data['first_name'])
        page.fill('input[name="last_name"]', test_data['last_name'])
        page.fill('input[name="email"]', test_data['email'])
        page.fill('input[name="cin"]', test_data['cin'])
        print("   V Form filled")
        
        print("\n3. Clicking submit...")
        page.click('button:has-text("Créer le compte")')
        time.sleep(2)
        print("   V Form submitted")
        
        print("\n4. Checking if Step 2 appears...")
        if 'signature' in page.content().lower():
            print("   V Step 2 (Signatures) detected")
        
        print("\n5. Console messages:")
        for msg in messages[:10]:
            print(f"   {msg}")
        
        page.screenshot(path="enrollment_workflow_1.png")
        print("\n   V Screenshot: enrollment_workflow_1.png")
        
    except Exception as e:
        print(f"   X Error: {e}")
    finally:
        browser.close()

# STEP 2: Check if client appears in /api/clients
print("\n" + "="*80)
print("STEP 2: Verify client appears in API list")
print("="*80)

import requests

try:
    print(f"\n1. Fetching /api/clients...")
    response = requests.get('http://localhost:5000/api/clients', timeout=30)
    data = response.json()
    
    print(f"   Status: {response.status_code}")
    print(f"   Total clients: {len(data['clients'])}")
    
    # Search for our new client
    found = False
    for client in data['clients']:
        if client['cin'] == test_data['cin']:
            print(f"\n   V FOUND NEW CLIENT:")
            print(f"     - ID: {client['id']}")
            print(f"     - Name: {client['name']}")
            print(f"     - Email: {client['email']}")
            print(f"     - CIN: {client['cin']}")
            found = True
            break
    
    if not found:
        print(f"\n   X NEW CLIENT NOT FOUND in list!")
        print(f"     Looking for CIN: {test_data['cin']}")
        print(f"     Last 3 clients in list:")
        for client in data['clients'][-3:]:
            print(f"       - {client['cin']}: {client['name']}")

except Exception as e:
    print(f"   X Error: {e}")

# STEP 3: Check if client appears on /clients page
print("\n" + "="*80)
print("STEP 3: Verify client appears on /clients page")
print("="*80)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    
    try:
        print("\n1. Navigating to /clients...")
        page.goto("http://localhost:5000/clients", wait_until="networkidle")
        time.sleep(2)
        print("   V Page loaded")
        
        print("\n2. Searching for new client...")
        search_input = page.locator('#search-input')
        search_input.fill(test_data['cin'])
        time.sleep(1)
        
        rows = page.locator("#clients-tbody tr").count()
        print(f"   Search results: {rows} row(s)")
        
        if rows > 0:
            print(f"   V NEW CLIENT FOUND on /clients page!")
            page.screenshot(path="clients_page_with_new.png")
            print("   V Screenshot: clients_page_with_new.png")
        else:
            print(f"   X New client NOT visible on /clients page")
            page.screenshot(path="clients_page_search_failed.png")
            print("   Screenshot: clients_page_search_failed.png")
        
    except Exception as e:
        print(f"   X Error: {e}")
    finally:
        browser.close()

print("\n" + "="*80)
print("WORKFLOW TEST COMPLETE")
print("="*80)
