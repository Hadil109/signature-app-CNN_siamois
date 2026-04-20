#!/usr/bin/env python3
"""Enhanced test script with detailed debugging"""

import requests
import io
import sys

API_URL = "http://localhost:5000"
CLIENT_ID = "b6b75777"

def create_test_image():
    """Create a simple test PNG image"""
    # Minimal 1x1 PNG
    png_data = bytes([
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
        0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
        0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
        0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
        0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,
        0x54, 0x08, 0x99, 0x63, 0xF8, 0xCF, 0xC0, 0x00,
        0x00, 0x03, 0x01, 0x01, 0x00, 0x18, 0xDD, 0x8D,
        0xB4, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E,
        0x44, 0xAE, 0x42, 0x60
    ])
    return io.BytesIO(png_data)

def main():
    print("\n" + "="*70)
    print("ENHANCED SIGNATURE UPLOAD TEST")
    print("="*70)
    
    # Check server
    print("\n[1] Checking server connection...")
    try:
        resp = requests.get(f"{API_URL}/", timeout=5)
        print(f"    ✅ Server responded with status {resp.status_code}")
    except Exception as e:
        print(f"    ❌ Server connection failed: {e}")
        print(f"    ℹ️  Make sure Flask app is running: python app.py")
        return False
    
    # Create test image
    print("\n[2] Creating test image...")
    try:
        test_image = create_test_image()
        print(f"    ✅ Test image created ({len(test_image.getvalue())} bytes)")
    except Exception as e:
        print(f"    ❌ Failed to create test image: {e}")
        return False
    
    # Prepare request
    print("\n[3] Preparing request...")
    url = f"{API_URL}/api/clients/{CLIENT_ID}/signatures"
    print(f"    URL: {url}")
    print(f"    Method: POST")
    print(f"    Content-Type: multipart/form-data")
    
    # Send request
    print("\n[4] Sending request...")
    try:
        files = {'signature': ('test.png', test_image, 'image/png')}
        
        print(f"    ℹ️  File field name: 'signature'")
        print(f"    ℹ️  Filename: 'test.png'")
        print(f"    ℹ️  MIME type: 'image/png'")
        
        response = requests.post(url, files=files, timeout=30)
        
        print(f"    ✅ Request sent")
    except Exception as e:
        print(f"    ❌ Request failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Check response
    print("\n[5] Response Details:")
    print(f"    Status Code: {response.status_code}")
    print(f"    Content-Type: {response.headers.get('Content-Type', 'not specified')}")
    print(f"    Content-Length: {len(response.content)} bytes")
    
    print("\n[6] Response Body (RAW):")
    print("    " + "-"*60)
    raw_text = response.text
    for line in raw_text.split('\n'):
        print(f"    {line}")
    print("    " + "-"*60)
    
    print("\n[7] Parsing Response:")
    try:
        data = response.json()
        print("    ✅ Parsed as JSON successfully:")
        for key, value in data.items():
            print(f"       - {key}: {value}")
        
        if response.status_code == 201:
            print("\n" + "="*70)
            print("✅ SUCCESS! Signature uploaded successfully")
            print("="*70)
            return True
        else:
            print("\n" + "="*70)
            print(f"❌ FAILED! Status {response.status_code}: {data.get('message', 'No message')}")
            print("="*70)
            return False
            
    except Exception as e:
        print(f"    ❌ Failed to parse JSON: {e}")
        print(f"    Response text: {raw_text[:200]}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
