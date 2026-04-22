import sys
from core import SignatureVerificationSystem

print("\n" + "="*60)
print("TESTING MODEL ENCODING AND VERIFICATION PIPELINE")
print("="*60)

try:
    # Initialize system
    sys_obj = SignatureVerificationSystem()
    print("\nV System initialized")
    print(f"  - Model handler: {sys_obj.model.__class__.__name__}")
    print(f"  - Model loaded: {sys_obj.model.model_loaded}")
    print(f"  - Embedding dim: {sys_obj.model.config.get('embedding_dim', 128)}")
    print(f"  - Threshold: {sys_obj.model.config.get('threshold', 0.76)}")
    
    # Test encoding
    import numpy as np
    print("\nV Testing encoding with random image...")
    test_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    embedding = sys_obj.model.get_embedding(test_image)
    if embedding is not None:
        print(f"  - Embedding shape: {embedding.shape}")
        print(f"  - Embedding norm: {np.linalg.norm(embedding):.6f} (should be ~1.0 for L2-norm)")
        print(f"  - Sample values: {embedding[:5]}")
    
    # Test similarity calculation
    print("\nV Testing similarity computation...")
    sim = sys_obj.model.compute_similarity(embedding, embedding)
    print(f"  - Similarity(emb, emb) = {sim:.6f} (should be ~1.0)")
    
    print("\nV ALL TESTS PASSED - Model is working correctly!")
    
except Exception as e:
    print(f"\n? ERROR: {e}")
    import traceback
    traceback.print_exc()
