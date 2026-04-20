#!/usr/bin/env python3
"""Test script to debug the signature upload endpoint"""

import requests
import os
import io
from pathlib import Path

# API base URL
API_URL = "http://localhost:5000"
CLIENT_ID = "b6b75777"

def create_test_image():
    """Create a test image in memory"""
    try:
        from PIL import Image, ImageDraw
        
        print("\n📦 Creating test image in memory...")
        # Create a simple image (white background with some strokes to look like a signature)
        img = Image.new('RGB', (224, 224), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw some lines to simulate a signature
        draw.line([(20, 100), (80, 80), (140, 120), (180, 100)], fill='black', width=3)
        draw.line([(30, 140), (100, 160), (180, 140)], fill='black', width=2)
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        print("✓ Test image created successfully")
        return img_byte_arr, "test_signature.png"
    
    except ImportError:
        print("❌ Pillow not installed. Creating minimal PNG file...")
        # Create a minimal valid PNG file (1x1 white pixel)
        png_data = bytes([
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  # PNG signature
            0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,  # IHDR chunk
            0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
            0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
            0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,  # IDAT chunk
            0x54, 0x08, 0x99, 0x63, 0xF8, 0xCF, 0xC0, 0x00,
            0x00, 0x03, 0x01, 0x01, 0x00, 0x18, 0xDD, 0x8D,
            0xB4, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E,  # IEND chunk
            0x44, 0xAE, 0x42, 0x60
        ])
        img_byte_arr = io.BytesIO(png_data)
        print("✓ Minimal test PNG created successfully")
        return img_byte_arr, "test_signature.png"

def test_upload_signature():
    """Test uploading a signature"""
    
    print("\n" + "="*60)
    print("SIGNATURE UPLOAD TEST")
    print("="*60)
    
    # Create test image
    test_image, filename = create_test_image()
    
    # Prepare the request
    print(f"\n🎯 Testing upload to: {API_URL}/api/clients/{CLIENT_ID}/signatures")
    print(f"📄 File: {filename}")
    print(f"📦 File size: {len(test_image.getvalue())} bytes")
    
    try:
        # Send as multipart/form-data
        files = {'signature': (filename, test_image, 'image/png')}
        print("\n📤 Sending request...")
        response = requests.post(
            f"{API_URL}/api/clients/{CLIENT_ID}/signatures",
            files=files,
            timeout=30
        )
        
        print(f"\n✓ Response Status: {response.status_code}")
        
        try:
            data = response.json()
            print(f"✓ Response Data:")
            for key, value in data.items():
                print(f"   - {key}: {value}")
            
            if response.status_code == 201:
                print("\n✅✅✅ SUCCESS: Signature uploaded successfully!")
                print(f"Signature ID: {data.get('signature_id', 'N/A')}")
                return True
            else:
                print(f"\n❌ FAILED: {data.get('message', 'Unknown error')}")
                return False
        except:
            print(f"❌ Could not parse response as JSON")
            print(f"Response text: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "🔍 TESTING SIGNATURE UPLOAD API 🔍".center(60))
    print("="*60)
    
    # Check if server is running
    try:
        print("\n🔌 Checking if server is running...")
        response = requests.get(f"{API_URL}/", timeout=5)
        print("✅ Server is running on", API_URL)
    except requests.exceptions.ConnectionError:
        print("❌ Server is NOT running!")
        print("   Start it with: python app.py")
        exit(1)
    except Exception as e:
        print(f"❌ Error connecting to server: {e}")
        exit(1)
    
    # Run test
    success = test_upload_signature()
    
    print("\n" + "="*60)
    if success:
        print("✅ TEST PASSED - Upload is working correctly!")
    else:
        print("❌ TEST FAILED - Check the error messages above")
    print("="*60 + "\n")
