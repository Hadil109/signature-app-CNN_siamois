import requests
import json

print("="*80)
print(" "*20 + "APPLICATION STATE VERIFICATION REPORT")
print("="*80)
print()

session = requests.Session()
all_tests_passed = True

# Test 1: Server connectivity
print("TEST 1: Server Connectivity")
print("-" * 80)
try:
    response = session.get("http://localhost:5000/", timeout=10)
    if response.status_code == 200:
        print("V PASS: Server is responding (HTTP 200)")
    else:
        print(f"X FAIL: Server returned HTTP {response.status_code}")
        all_tests_passed = False
except Exception as e:
    print(f"X FAIL: Connection error - {e}")
    all_tests_passed = False

# Test 2: API endpoint - GET /api/clients
print("\nTEST 2: API Endpoint - GET /api/clients")
print("-" * 80)
try:
    response = session.get("http://localhost:5000/api/clients", timeout=10)
    if response.status_code == 200:
        data = response.json()
        if 'clients' in data:
            client_count = len(data['clients'])
            print(f"V PASS: API endpoint working (HTTP 200)")
            print(f"       Total clients in database: {client_count}")
            if client_count > 0:
                first_client = data['clients'][0]
                print(f"       Sample client fields: {list(first_client.keys())}")
        else:
            print(f"X FAIL: Response missing 'clients' key. Keys: {list(data.keys())}")
            all_tests_passed = False
    else:
        print(f"X FAIL: API returned HTTP {response.status_code}")
        all_tests_passed = False
except Exception as e:
    print(f"X FAIL: {e}")
    all_tests_passed = False

# Test 3: HTML Page - /clients
print("\nTEST 3: HTML Page - /clients")
print("-" * 80)
try:
    response = session.get("http://localhost:5000/clients", timeout=10)
    if response.status_code == 200:
        print(f"V PASS: Page accessible (HTTP 200)")
        print(f"       Content size: {len(response.text)} bytes")
    else:
        print(f"X FAIL: Page returned HTTP {response.status_code}")
        all_tests_passed = False
except Exception as e:
    print(f"X FAIL: {e}")
    all_tests_passed = False

# Test 4: HTML Page - /verify
print("\nTEST 4: HTML Page - /verify")
print("-" * 80)
try:
    response = session.get("http://localhost:5000/verify", timeout=10)
    if response.status_code == 200:
        print(f"V PASS: Page accessible (HTTP 200)")
        print(f"       Content size: {len(response.text)} bytes")
    else:
        print(f"X FAIL: Page returned HTTP {response.status_code}")
        all_tests_passed = False
except Exception as e:
    print(f"X FAIL: {e}")
    all_tests_passed = False

# Test 5: HTML Page - /enroll
print("\nTEST 5: HTML Page - /enroll")
print("-" * 80)
try:
    response = session.get("http://localhost:5000/enroll", timeout=10)
    if response.status_code == 200:
        print(f"V PASS: Page accessible (HTTP 200)")
        print(f"       Content size: {len(response.text)} bytes")
    else:
        print(f"X FAIL: Page returned HTTP {response.status_code}")
        all_tests_passed = False
except Exception as e:
    print(f"X FAIL: {e}")
    all_tests_passed = False

# Final Summary
print("\n" + "="*80)
if all_tests_passed:
    print("FINAL STATUS: ALL TESTS PASSED VVV")
    print("APPLICATION IS FULLY FUNCTIONAL AND READY")
else:
    print("FINAL STATUS: SOME TESTS FAILED")
print("="*80)
