import requests
import time

print("Checking if server is responsive...\n")

# Try basic root endpoint with shorter timeout
try:
    print("1. Testing / (root) with 3 second timeout...")
    response = requests.get('http://localhost:5000/', timeout=3)
    print(f"   Status: {response.status_code}")
    print(f"   Response size: {len(response.text)} bytes")
    print("   V Server is responding")
except requests.Timeout:
    print("   X Request timed out")
except Exception as e:
    print(f"   X Error: {e}")

# Try with much longer timeout
try:
    print("\n2. Testing /api/clients with 30 second timeout...")
    start = time.time()
    response = requests.get('http://localhost:5000/api/clients', timeout=30)
    elapsed = time.time() - start
    print(f"   Elapsed: {elapsed:.2f}s")
    print(f"   Status: {response.status_code}")
    print(f"   Response size: {len(response.text)} bytes")
except requests.Timeout:
    print(f"   X Request timed out after 30 seconds - endpoint is unresponsive")
except Exception as e:
    print(f"   X Error: {e}")
