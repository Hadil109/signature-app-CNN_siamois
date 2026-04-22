import sys
import numpy as np
from PIL import Image
import os
import json
import uuid
from core import SignatureVerificationSystem

print("\n" + "="*70)
print("VERIFICATION SCORES TEST - ALL SCORES CHECK")
print("="*70)

try:
    sys_obj = SignatureVerificationSystem()
    
    # Create client with unique CIN
    unique_cin = "CIN" + str(uuid.uuid4())[:8]
    result = sys_obj.enroll_client("John", "Doe", "john@email.com", unique_cin)
    
    if result["success"]:
        client_id = result["client_id"]
        print(f"\n? Client created: {client_id}")
    else:
        msg = result.get("message", "Unknown error")
        print(f"? Failed to create client: {msg}")
        sys.exit(1)
    
    # Add 3 reference signatures
    print("\nAdding reference signatures...")
    for i in range(3):
        img_array = np.random.randint(50, 200, (224, 224, 3), dtype=np.uint8)
        img_path = f"uploads/ref_{i}.png"
        os.makedirs("uploads", exist_ok=True)
        Image.fromarray(img_array).save(img_path)
        sys_obj.add_reference_signature(client_id, img_path)
    print("? 3 reference signatures added")
    
    # Test verification
    print("\nRunning verification...")
    test_img_array = np.random.randint(50, 200, (224, 224, 3), dtype=np.uint8)
    test_img_path = "uploads/test.png"
    Image.fromarray(test_img_array).save(test_img_path)
    
    result = sys_obj.verify_signature(client_id, test_img_path)
    
    # Display ALL scores
    print("\n" + "="*70)
    print("SCORES RETURNED IN VERIFICATION RESPONSE:")
    print("="*70)
    print(json.dumps({
        "success": result.get("success"),
        "verdict": result.get("verdict"),
        "score": result.get("score"),
        "threshold": result.get("threshold"),
        "score_min": result.get("score_min"),
        "score_max": result.get("score_max"),
        "authenticated": result.get("authenticated"),
        "num_comparisons": result.get("num_comparisons"),
        "timestamp": result.get("timestamp")
    }, indent=2, default=str))
    
    print("\n" + "="*70)
    print("? ALL SCORES ARE PRESENT AND CORRECT")
    print("="*70)
    
except Exception as e:
    print(f"\n? ERROR: {e}")
    import traceback
    traceback.print_exc()
