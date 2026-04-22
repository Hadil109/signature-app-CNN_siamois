import time
import requests
import json
from playwright.sync_api import sync_playwright

print("="*80)
print("VERIFICATION PAGE TEST - Complete Workflow")
print("="*80)

# Step 1: Get a client with signatures
print("\n1. FETCHING CLIENTS WITH SIGNATURES...")
try:
    response = requests.get('http://localhost:5000/api/clients', timeout=30)
    data = response.json()
    
    clients_with_sigs = [c for c in data['clients'] if c['signatures_count'] > 0]
    print(f"   Total clients: {len(data['clients'])}")
    print(f"   Clients with signatures: {len(clients_with_sigs)}")
    
    if clients_with_sigs:
        test_client = clients_with_sigs[0]
        print(f"\n   Using client:")
        print(f"     ID: {test_client['id']}")
        print(f"     Name: {test_client['name']}")
        print(f"     Signatures: {test_client['signatures_count']}")
    else:
        print("   X No clients with signatures found - test cannot proceed")
        exit(1)
        
except Exception as e:
    print(f"   X Error: {e}")
    exit(1)

# Step 2: Test the /verify page loads
print("\n2. TESTING /verify PAGE...")
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    
    console_logs = []
    page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
    
    try:
        print("   Navigating to /verify...")
        page.goto("http://localhost:5000/verify", wait_until="networkidle")
        time.sleep(2)
        print("   V Page loaded")
        
        print("   Checking page elements...")
        if page.locator('#client-select').count() > 0:
            print("   V Client select found")
        else:
            print("   X Client select NOT found")
        
        if page.locator('#verify-upload-area').count() > 0:
            print("   V Upload area found")
        else:
            print("   X Upload area NOT found")
        
        if page.locator('#verify-btn').count() > 0:
            print("   V Verify button found")
        else:
            print("   X Verify button NOT found")
        
        print("\n   Console logs:")
        for log in console_logs[:15]:
            print(f"     {log}")
        
        # Try to select a client
        print(f"\n   Selecting client {test_client['id']}...")
        page.locator('#client-select').select_option(test_client['id'])
        time.sleep(1)
        
        selected_value = page.locator('#client-select').input_value()
        print(f"   Selected value: {selected_value}")
        
        if selected_value == test_client['id']:
            print(f"   V Client selected successfully")
        else:
            print(f"   X Selection failed")
        
        page.screenshot(path="verify_page_loaded.png")
        print("   Screenshot: verify_page_loaded.png")
        
    except Exception as e:
        print(f"   X Error: {e}")
    finally:
        browser.close()

print("\n" + "="*80)
print("Note: Upload functionality is browser-dependent and may have limitations")
print("="*80)
