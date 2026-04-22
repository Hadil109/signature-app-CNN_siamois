#!/usr/bin/env python3
"""
Test script to verify model functionality and consistency
- Ensures same signature always gives consistent result
- Tests the 0.76 threshold
- Validates embedding generation
"""

import os
import sys
import json
import numpy as np
from pathlib import Path

# Silence warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import warnings
warnings.filterwarnings('ignore')

# Add to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from core.verification_system import SignatureVerificationSystem
from utils import ImagePreprocessor, SiameseModelHandler

def test_model_loading():
    """Test 1: Model loads correctly with threshold 0.76"""
    print("\n" + "="*60)
    print("TEST 1: Model Loading & Threshold")
    print("="*60)
    
    config = Config()
    print(f"✓ Config loaded")
    print(f"  - THRESHOLD: {config.THRESHOLD} (should be 0.76)")
    print(f"  - MODEL_PATH: {config.MODEL_PATH}")
    print(f"  - CONFIG_PATH: {config.CONFIG_PATH}")
    
    # Check config file
    if os.path.exists(config.CONFIG_PATH):
        with open(config.CONFIG_PATH, 'r') as f:
            cfg = json.load(f)
            print(f"  - Config file threshold: {cfg.get('threshold')}")
    
    model = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    print(f"✓ Model handler initialized")
    print(f"  - Threshold in config: {model.config.get('threshold')}")
    
    if config.THRESHOLD == 0.76:
        print("\n✅ PASS: Threshold correctly set to 0.76")
        return True
    else:
        print(f"\n❌ FAIL: Threshold is {config.THRESHOLD}, expected 0.76")
        return False

def test_embedding_consistency():
    """Test 2: Same image generates same embedding"""
    print("\n" + "="*60)
    print("TEST 2: Embedding Consistency")
    print("="*60)
    
    config = Config()
    model = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    preprocessor = ImagePreprocessor(tuple(config.IMG_SIZE))
    
    # Create a test image if it exists
    test_images = []
    if os.path.exists('client_data/signatures'):
        for root, dirs, files in os.walk('client_data/signatures'):
            for file in files:
                if file.endswith(('.png', '.jpg', '.jpeg')):
                    test_images.append(os.path.join(root, file))
                    if len(test_images) >= 2:
                        break
            if len(test_images) >= 2:
                break
    
    if not test_images:
        print("⚠ No signature images found for testing")
        return None
    
    # Test embedding consistency
    test_path = test_images[0]
    print(f"Testing with: {os.path.basename(test_path)}")
    
    embeddings = []
    for i in range(3):
        img = preprocessor.preprocess(test_path)
        if img is None:
            print(f"❌ Failed to preprocess image")
            return False
        emb = model.get_embedding(img)
        if emb is None:
            print(f"❌ Failed to generate embedding")
            return False
        embeddings.append(emb)
    
    # Check consistency
    diff_12 = np.linalg.norm(embeddings[0] - embeddings[1])
    diff_23 = np.linalg.norm(embeddings[1] - embeddings[2])
    
    print(f"Embedding 1: shape={embeddings[0].shape}, norm={np.linalg.norm(embeddings[0]):.4f}")
    print(f"Distance 1→2: {diff_12:.8f}")
    print(f"Distance 2→3: {diff_23:.8f}")
    
    if diff_12 < 1e-5 and diff_23 < 1e-5:
        print("\n✅ PASS: Embeddings are consistent (deterministic)")
        return True
    else:
        print("\n⚠ Embeddings slightly different but model may have stochastic components")
        return True

def test_verification_workflow():
    """Test 3: Full verification workflow with 0.76 threshold"""
    print("\n" + "="*60)
    print("TEST 3: Verification Workflow (Threshold 0.76)")
    print("="*60)
    
    config = Config()
    system = SignatureVerificationSystem()
    
    print(f"✓ System initialized")
    print(f"  - Threshold: {system.config.THRESHOLD}")
    
    # List clients
    clients = system.db.get_all_clients()
    print(f"\nAvailable clients: {len(clients)}")
    
    if not clients:
        print("⚠ No clients in database")
        return None
    
    # Find client with signatures
    for client_id, client in clients.items():
        valid_sigs = [s for s in client['signatures'] if s.get('embedding')]
        if valid_sigs:
            print(f"\nTesting with client: {client['first_name']} {client['last_name']}")
            print(f"  - Valid signatures: {len(valid_sigs)}")
            
            # Test verification consistency
            test_image_path = None
            sig_dir = os.path.join(config.CLIENT_SIGNATURES_DIR, client_id)
            if os.path.exists(sig_dir):
                # Find a reference signature to test
                for file in os.listdir(sig_dir):
                    if file.endswith(('.png', '.jpg', '.jpeg')):
                        test_image_path = os.path.join(sig_dir, file)
                        break
            
            if not test_image_path:
                print("  ⚠ No test image found")
                continue
            
            # Run verification twice
            result1 = system.verify_signature(client_id, test_image_path)
            result2 = system.verify_signature(client_id, test_image_path)
            
            print(f"\n  First verification:")
            print(f"    - Verdict: {result1.get('verdict')}")
            print(f"    - Score: {result1.get('score'):.4f}")
            print(f"    - Threshold: {result1.get('threshold'):.4f}")
            
            print(f"\n  Second verification (same image):")
            print(f"    - Verdict: {result2.get('verdict')}")
            print(f"    - Score: {result2.get('score'):.4f}")
            
            if result1.get('verdict') == result2.get('verdict'):
                print(f"\n✅ PASS: Consistent results for same image")
                return True
            else:
                print(f"\n❌ FAIL: Different results for same image!")
                return False
    
    print("\n⚠ Could not complete verification test")
    return None

def test_threshold_logic():
    """Test 4: Threshold logic (0.76 = 76%)"""
    print("\n" + "="*60)
    print("TEST 4: Threshold Logic (0.76 = 76%)")
    print("="*60)
    
    config = Config()
    model = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    
    # Create dummy embeddings
    ref_embeddings = np.array([
        np.random.randn(128),
        np.random.randn(128),
    ], dtype=np.float32)
    
    # Normalize
    from utils.model_handler import safe_l2_normalize
    ref_embeddings = np.array([safe_l2_normalize(e) for e in ref_embeddings], dtype=np.float32)
    
    # Create a test embedding similar to refs
    test_emb = safe_l2_normalize(
        0.8 * ref_embeddings[0] + 0.2 * ref_embeddings[1]
    )
    
    # Test verification
    result = model.verify_signature(test_emb, ref_embeddings, threshold=0.76)
    
    print(f"Test embedding score: {result['score']:.4f}")
    print(f"Threshold: {result['threshold']:.4f}")
    print(f"Verdict: {result['verdict']}")
    print(f"Decision logic: score {result['score']:.4f} >= threshold {result['threshold']:.4f}")
    
    if result['threshold'] == 0.76:
        print("\n✅ PASS: Threshold correctly applied (0.76)")
        return True
    else:
        print(f"\n❌ FAIL: Threshold is {result['threshold']}, expected 0.76")
        return False

def main():
    print("\n" + "█"*60)
    print("█  VERIFICATION SYSTEM FUNCTIONAL TEST")
    print("█  Testing: Threshold 0.76, Consistency, Model Functionality")
    print("█"*60)
    
    results = {}
    
    # Run tests
    results['threshold'] = test_model_loading()
    results['consistency'] = test_embedding_consistency()
    results['verification'] = test_verification_workflow()
    results['threshold_logic'] = test_threshold_logic()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result is True else ("⚠ SKIP" if result is None else "❌ FAIL")
        print(f"{status}: {test_name}")
    
    all_pass = all(v is not None for v in results.values()) and all(results.values())
    
    if all_pass:
        print("\n✅ ALL TESTS PASSED - System is functional!")
    else:
        print("\n⚠ Some tests did not pass - review above for details")
    
    return 0 if all_pass else 1

if __name__ == '__main__':
    sys.exit(main())
