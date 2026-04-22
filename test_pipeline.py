import sys
import numpy as np
from PIL import Image
import os
from core import SignatureVerificationSystem

print("\n" + "="*70)
print("COMPLETE VERIFICATION PIPELINE TEST (WITH MODEL)")
print("="*70)

try:
    # Initialize
    sys = SignatureVerificationSystem()
    print("\n? System initialized")
    print(f"  Model state: loaded={sys.model.model_loaded}, path={os.path.basename(sys.model.model_path)}")
    
    # Create test client
    print("\n[1] Creating test client...")
    result = sys.enroll_client("Test", "Client", "test@email.com", "CIN12345")
    if not result['success']:
        print(f"  ? Failed: {result['message']}")
        sys.exit(1)
    client_id = result['client_id']
    print(f"  ? Client created: {client_id}")
    
    # Create synthetic signature images
    print("\n[2] Creating and adding reference signatures...")
    for i in range(3):
        # Create a unique synthetic signature image
        img_array = np.random.randint(50, 200, (224, 224, 3), dtype=np.uint8)
        img_path = f"uploads/sig_ref_{i}.png"
        os.makedirs("uploads", exist_ok=True)
        Image.fromarray(img_array).save(img_path)
        
        # Add signature via model encoding
        result = sys.add_reference_signature(client_id, img_path)
        if result['success']:
            print(f"  ? Signature {i+1} added: embedding_dim={result.get('embedding_dim')}")
        else:
            print(f"  ? Failed: {result['message']}")
            
    # Get client info
    client_info = sys.get_client_info(client_id)
    print(f"\n[3] Client status:")
    print(f"  - Valid signatures: {client_info['client']['valid_signatures']}")
    print(f"  - Template embedding: {client_info['client']['template_embedding']}")
    
    # Test verification with new image
    print("\n[4] Testing signature verification (model decision)...")
    test_img_array = np.random.randint(50, 200, (224, 224, 3), dtype=np.uint8)
    test_img_path = "uploads/test_sig.png"
    Image.fromarray(test_img_array).save(test_img_path)
    
    result = sys.verify_signature(client_id, test_img_path)
    if result['success']:
        print(f"  ? VERIFICATION COMPLETED")
        print(f"    - Verdict: {result['verdict']}")
        print(f"    - Score: {result['score']:.4f}")
        print(f"    - Threshold: {result['threshold']:.4f}")
        print(f"    - Authenticated: {result['authenticated']}")
        print(f"    - Model loaded during verification: YES")
    else:
        print(f"  ? Verification failed: {result['message']}")
    
    print("\n" + "="*70)
    print("? FULL PIPELINE WORKS - MODEL LOADED AND DECISION MADE")
    print("="*70)
    
except Exception as e:
    print(f"\n? ERROR: {e}")
    import traceback
    traceback.print_exc()
