import time
from playwright.sync_api import sync_playwright

print("="*70)
print("TESTING CLIENTS LIST PAGE")
print("="*70)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    
    # Ajouter un listener pour les messages console
    messages = []
    page.on("console", lambda msg: messages.append(f"[{msg.type}] {msg.text}"))
    
    try:
        print("\n1. Navigating to /clients...")
        page.goto("http://localhost:5000/clients", wait_until="networkidle")
        print("   V Page loaded")
        
        print("\n2. Waiting 2 seconds for data to load...")
        time.sleep(2)
        
        print("\n3. Checking page content...")
        content = page.content()
        if "clients-tbody" in content:
            print("   V Table tbody found in HTML")
        
        # Count rows in the table
        rows = page.locator("#clients-tbody tr").count()
        print(f"   Table rows: {rows}")
        
        if rows == 0:
            print("   X Table is empty!")
        else:
            print(f"   V Found {rows} rows in table")
        
        print("\n4. Checking for empty state...")
        empty_state = page.locator("#empty-state")
        if empty_state.is_visible():
            print("   X Empty state is visible!")
        else:
            print("   V Empty state is hidden")
        
        print("\n5. Checking total clients display...")
        total = page.locator("#total-clients").text_content()
        print(f"   Total clients shown: {total}")
        
        print("\n6. Console messages during load:")
        for msg in messages:
            print(f"   {msg}")
        
        print("\n7. Taking screenshot...")
        page.screenshot(path="clients_page_test.png")
        print("   V Screenshot saved: clients_page_test.png")
        
    except Exception as e:
        print(f"   X Error: {e}")
    finally:
        browser.close()

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
