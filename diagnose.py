#!/usr/bin/env python3
"""Diagnostic tool for signature upload issues"""

import os
import json
import sys
from pathlib import Path

def check_environment():
    """Check application environment"""
    print("\n" + "="*70)
    print("ENVIRONMENT CHECK")
    print("="*70)
    
    checks = {
        "📁 App directory": os.path.isdir('.'),
        "📄 app.py exists": os.path.isfile('app.py'),
        "📄 config.py exists": os.path.isfile('config.py'),
        "📁 uploads folder": os.path.isdir('uploads'),
        "📁 client_data folder": os.path.isdir('client_data'),
        "📄 clients.json exists": os.path.isfile('client_data/clients.json'),
    }
    
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check}")
    
    return all(checks.values())

def check_clients():
    """Check registered clients"""
    print("\n" + "="*70)
    print("REGISTERED CLIENTS")
    print("="*70)
    
    try:
        with open('client_data/clients.json', 'r') as f:
            clients = json.load(f)
        
        print(f"\n📊 Total clients: {len(clients)}")
        
        for client_id, client in list(clients.items())[:5]:
            sig_count = len(client.get('signatures', []))
            print(f"\n  ID: {client_id}")
            print(f"     Name: {client['first_name']} {client['last_name']}")
            print(f"     Email: {client['email']}")
            print(f"     Status: {client['status']}")
            print(f"     Signatures: {sig_count}")
        
        if len(clients) > 5:
            print(f"\n  ... and {len(clients) - 5} more clients")
        
        # Check for target client
        target_client_id = "b6b75777"
        if target_client_id in clients:
            print(f"\n✅ Target client b6b75777 found")
            return True
        else:
            print(f"\n❌ Target client b6b75777 NOT found")
            return False
            
    except Exception as e:
        print(f"❌ Error reading clients: {e}")
        return False

def check_config():
    """Check application config"""
    print("\n" + "="*70)
    print("APPLICATION CONFIGURATION")
    print("="*70)
    
    try:
        # Import config
        sys.path.insert(0, os.getcwd())
        from config import Config
        
        print(f"\n📋 Upload Folder: {Config.UPLOAD_FOLDER}")
        print(f"📋 Allowed Extensions: {Config.ALLOWED_EXTENSIONS}")
        print(f"📋 Max File Size: {Config.MAX_FILE_SIZE / 1024 / 1024}MB")
        print(f"📋 Max Signatures per Client: {Config.MAX_REF_SIGNATURES}")
        print(f"📋 Image Size: {Config.IMG_SIZE}")
        print(f"📋 Embedding Dimension: {Config.EMBEDDING_DIM}")
        
        return True
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return False

def check_model():
    """Check if model file exists"""
    print("\n" + "="*70)
    print("MODEL & RESOURCES")
    print("="*70)
    
    checks = {
        "📦 Keras Model": os.path.isfile('signature_encoder.keras'),
        "⚙️ Config JSON": os.path.isfile('verification_config.json'),
    }
    
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check}")
    
    return all(checks.values())

def check_dependencies():
    """Check if required packages are installed"""
    print("\n" + "="*70)
    print("DEPENDENCIES")
    print("="*70)
    
    required = {
        'flask': 'Flask',
        'keras': 'Keras',
        'tensorflow': 'TensorFlow',
        'numpy': 'NumPy',
        'pillow': 'Pillow',
        'flask_cors': 'Flask-CORS',
    }
    
    for module, name in required.items():
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - NOT installed")
    
    return True

def main():
    """Run all checks"""
    print("\n" + "🔍 SIGNATURE UPLOAD DIAGNOSTIC TOOL 🔍".center(70))
    print("="*70)
    
    results = []
    results.append(("Environment", check_environment()))
    results.append(("Clients", check_clients()))
    results.append(("Configuration", check_config()))
    results.append(("Model & Resources", check_model()))
    results.append(("Dependencies", check_dependencies()))
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    all_ok = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
        if not result:
            all_ok = False
    
    print("\n" + "="*70)
    if all_ok:
        print("✅ All checks passed! Your app should work correctly.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Open: http://localhost:5000")
        print("3. Navigate to Clients section")
        print("4. Upload a signature image (PNG or JPG)")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        print("\nFor help:")
        print("- Check FIX_SIGNATURE_UPLOAD.md for details")
        print("- Run: python test_upload.py (after fixing)")
    print("="*70 + "\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDiagnostic interrupted.")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
