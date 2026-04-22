import time
import requests
from playwright.sync_api import sync_playwright

print("="*80)
print("VERIFICATION PAGE - DETAILED ELEMENT INSPECTION")
print("="*80)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    
    console_logs = []
    errors = []
    page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
    page.on("pageerror", lambda error: errors.append(str(error)))
    
    try:
        print("\n1. LOADING PAGE...")
        page.goto("http://localhost:5000/verify", wait_until="networkidle")
        time.sleep(2)
        print("   V Page loaded successfully")
        
        print("\n2. CHECKING BUTTONS AND CONTROLS...")
        
        # Check for various button selectors
        buttons = [
            ('#verify-btn', '#verify-btn'),
            ('button[type="submit"]', 'Submit button'),
            ('[id*="verify"]', 'Any element with verify in ID'),
            ('[class*="verify"]', 'Any element with verify in class'),
            ('button', 'All buttons'),
        ]
        
        for selector, description in buttons:
            count = page.locator(selector).count()
            if count > 0:
                print(f"   Found {count} {description} ({selector})")
                for i in range(min(count, 3)):
                    elem = page.locator(selector).nth(i)
                    text = elem.inner_text()
                    elem_id = elem.get_attribute('id') or 'no-id'
                    elem_class = elem.get_attribute('class') or 'no-class'
                    print(f"     [{i}] ID: {elem_id}, Text: '{text}', Class: {elem_class}")
        
        print("\n3. CHECKING FORM STRUCTURE...")
        forms = page.locator('form').count()
        print(f"   Forms on page: {forms}")
        
        print("\n4. CHECKING INPUT FIELDS...")
        inputs = page.locator('input').count()
        select_elems = page.locator('select').count()
        print(f"   Input fields: {inputs}")
        print(f"   Select dropdowns: {select_elems}")
        
        print("\n5. CHECKING FOR FILE UPLOAD...")
        file_inputs = page.locator('input[type="file"]').count()
        print(f"   File input elements: {file_inputs}")
        
        print("\n6. CONSOLE LOGS (All)...")
        if console_logs:
            for log in console_logs:
                print(f"   {log}")
        else:
            print("   (No console logs)")
        
        print("\n7. PAGE ERRORS...")
        if errors:
            for error in errors:
                print(f"   ERROR: {error}")
        else:
            print("   (No errors)")
        
        print("\n8. PAGE TITLE AND URL...")
        print(f"   Title: {page.title()}")
        print(f"   URL: {page.url}")
        
        page.screenshot(path="verify_page_inspection.png")
        print("\n9. SCREENSHOT: verify_page_inspection.png")
        
    except Exception as e:
        print(f"   X Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        browser.close()

print("\n" + "="*80)
print("INSPECTION COMPLETE")
print("="*80)
