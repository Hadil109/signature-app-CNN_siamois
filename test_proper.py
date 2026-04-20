#!/usr/bin/env python3
"""Generate and test with a proper signature image"""

import requests
import io
import cv2
import numpy as np
import sys

API_URL = "http://localhost:5000"
CLIENT_ID = "b6b75777"

def create_proper_signature_image():
    """Create a 224x224 image with black signature strokes on white background"""
    try:
        print("📦 Creating proper test signature image (224x224)...")
        
        # Create white background
        img = np.ones((224, 224, 3), dtype=np.uint8) * 255
        
        # Draw signature-like strokes (black lines)
        cv2.line(img, (20, 80), (80, 60), (0, 0, 0), 3)
        cv2.line(img, (80, 60), (140, 90), (0, 0, 0), 3)
        cv2.line(img, (140, 90), (180, 70), (0, 0, 0), 3)
        cv2.line(img, (40, 120), (100, 140), (0, 0, 0), 2)
        cv2.line(img, (100, 140), (180, 130), (0, 0, 0), 2)
        
        # Add some curves for more realism
        pts = np.array([[50, 160], [70, 155], [90, 170], [110, 160], [130, 175]], np.int32)
        cv2.polylines(img, [pts], False, (0, 0, 0), 2)
        
        # Encode to PNG
        success, png_data = cv2.imencode('.png', img)
        if not success:
            print("❌ Failed to encode image")
            return None
        
        img_bytes = io.BytesIO(png_data.tobytes())
        print(f"✓ Test image created: {len(img_bytes.getvalue())} bytes")
        print(f"✓ Image dimensions: 224x224 pixels")
        
        return img_bytes
        
    except Exception as e:
        print(f"❌ Failed to create image: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("\n" + "="*70)
    print("SIGNATURE UPLOAD TEST - WITH PROPER IMAGE")
    print("="*70)
    
    # Check server
    print("\n[1] Checking server connection...")
    try:
        resp = requests.get(f"{API_URL}/", timeout=5)
        print(f"    ✅ Server responded with status {resp.status_code}")
    except Exception as e:
        print(f"    ❌ Server connection failed: {e}")
        print(f"    Make sure Flask app is running: python app.py")
        return False
    
    # Create proper signature image
    print("\n[2] Creating proper signature image...")
    test_image = create_proper_signature_image()
    if not test_image:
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
        files = {'signature': ('signature.png', test_image, 'image/png')}
        print(f"    File field: 'signature'")
        print(f"    Filename: 'signature.png'")
        print(f"    MIME type: 'image/png'")
        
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
    
    print("\n[6] Response Body:")
    print("    " + "-"*60)
    for line in response.text.split('\n'):
        print(f"    {line}")
    print("    " + "-"*60)
    
    print("\n[7] Parsing Response:")
    try:
        data = response.json()
        print("    ✅ Parsed as JSON successfully:")
        for key, value in data.items():
            if key != 'embedding_dim':
                print(f"       - {key}: {value}")
        
        if response.status_code == 201:
            print("\n" + "="*70)
            print("✅✅✅ SUCCESS! Signature uploaded successfully!")
            print("="*70)
            print(f"\nSignature ID: {data.get('signature_id', 'N/A')}")
            print(f"Message: {data.get('message', 'N/A')}")
            return True
        else:
            print("\n" + "="*70)
            print(f"❌ FAILED! Status {response.status_code}")
            print(f"Message: {data.get('message', 'No message')}")
            print("="*70)
            return False
            
    except Exception as e:
        print(f"    ❌ Failed to parse JSON: {e}")
        print(f"    Response text: {response.text[:200]}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
