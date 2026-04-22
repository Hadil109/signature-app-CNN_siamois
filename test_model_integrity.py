#!/usr/bin/env python3
"""
Test d'intégrité du modèle - Vérifie si le modèle fonctionne vraiment
"""

import os
import sys
import json
import numpy as np

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import warnings
warnings.filterwarnings('ignore')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from utils import SiameseModelHandler, ImagePreprocessor
from core import SignatureVerificationSystem

print("=" * 70)
print("TEST D'INTÉGRITÉ DU MODÈLE")
print("=" * 70)

# ===== TEST 1: Vérifier que le modèle existe =====
config = Config()
print(f"\n[TEST 1] Vérification du fichier modèle")
print(f"  Model path: {config.MODEL_PATH}")
print(f"  Exists: {os.path.exists(config.MODEL_PATH)}")
if os.path.exists(config.MODEL_PATH):
    size_mb = os.path.getsize(config.MODEL_PATH) / (1024 * 1024)
    print(f"  Size: {size_mb:.2f} MB")

# ===== TEST 2: Charger le modèle =====
print(f"\n[TEST 2] Chargement du modèle")
try:
    model = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    print(f"  ✅ Model handler créé (lazy loading)")
    print(f"  Threshold config: {model.config.get('threshold', 'N/A')}")
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    sys.exit(1)

# ===== TEST 3: Générer un embedding de test =====
print(f"\n[TEST 3] Génération d'embedding test")
try:
    # Créer une image de test (random)
    test_img = np.random.rand(224, 224, 3).astype(np.float32) / 255.0
    
    embedding = model.get_embedding(test_img)
    if embedding is None:
        print(f"  ❌ ERREUR: Embedding is None")
        sys.exit(1)
    
    print(f"  ✅ Embedding généré")
    print(f"  Shape: {embedding.shape}")
    print(f"  Norm L2: {np.linalg.norm(embedding):.6f}")
    print(f"  Values (first 5): {embedding[:5]}")
    print(f"  Min: {embedding.min():.6f}, Max: {embedding.max():.6f}")
    
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ===== TEST 4: Vérifier la consistance =====
print(f"\n[TEST 4] Test de consistance (même image → même embedding?)")
try:
    test_img = np.random.rand(224, 224, 3).astype(np.float32) / 255.0
    
    emb1 = model.get_embedding(test_img)
    emb2 = model.get_embedding(test_img)
    
    diff = np.linalg.norm(emb1 - emb2)
    print(f"  Distance entre 2 embeddings de la même image: {diff:.8f}")
    
    if diff < 1e-5:
        print(f"  ✅ Embeddings sont déterministes")
    else:
        print(f"  ⚠️ Embeddings varient légèrement (peut être OK)")
        
except Exception as e:
    print(f"  ❌ ERREUR: {e}")

# ===== TEST 5: Test de similarité =====
print(f"\n[TEST 5] Test de similarité entre embeddings")
try:
    # Créer 2 images différentes
    img1 = np.random.rand(224, 224, 3).astype(np.float32) / 255.0
    img2 = np.random.rand(224, 224, 3).astype(np.float32) / 255.0
    
    emb1 = model.get_embedding(img1)
    emb2 = model.get_embedding(img2)
    
    score = model.compute_similarity(emb1, emb2)
    print(f"  ✅ Score de similarité: {score:.6f}")
    
    if score is not None:
        if -1.0 <= score <= 1.0:
            print(f"  ✅ Score dans la plage [-1, 1] (attendu pour cosine similarity)")
        else:
            print(f"  ⚠️ Score en dehors de la plage [-1, 1]: {score}")
    else:
        print(f"  ❌ compute_similarity retourna None")
        
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()

# ===== TEST 6: Vérifier avec de vraies signatures =====
print(f"\n[TEST 6] Vérification avec de vraies signatures (si disponibles)")
try:
    system = SignatureVerificationSystem()
    clients = system.db.get_all_clients()
    
    if not clients:
        print(f"  ⚠️ Aucun client en base de données")
    else:
        # Trouver un client avec des signatures
        for client_id, client in clients.items():
            valid_sigs = [s for s in client['signatures'] if s.get('embedding')]
            if len(valid_sigs) >= 2:
                print(f"  Client trouvé: {client['first_name']} {client['last_name']}")
                print(f"  Signatures: {len(valid_sigs)}")
                
                # Récupérer les embeddings
                embeddings = []
                for sig in valid_sigs[:2]:
                    emb = np.array(sig['embedding'], dtype=np.float32)
                    embeddings.append(emb)
                
                # Calculer la similarité entre elles
                sim = model.compute_similarity(embeddings[0], embeddings[1])
                print(f"  Similarité entre ref 1 et ref 2: {sim:.6f}")
                
                # Vérifier via verify_signature
                result = model.verify_signature(
                    embeddings[0],  # test = ref1
                    np.array(embeddings, dtype=np.float32),  # refs = [ref1, ref2]
                    threshold=0.76
                )
                
                print(f"  Verification result:")
                print(f"    - Verdict: {result['verdict']}")
                print(f"    - Score: {result['score']:.6f}")
                print(f"    - Threshold: {result['threshold']:.6f}")
                print(f"    - Authenticated: {result['authenticated']}")
                break
        else:
            print(f"  ⚠️ Aucun client avec ≥2 signatures")
            
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("FIN DES TESTS D'INTÉGRITÉ")
print("=" * 70)
