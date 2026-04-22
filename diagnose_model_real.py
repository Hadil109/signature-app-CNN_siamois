#!/usr/bin/env python3
"""
Diagnostic complet du modèle - vérifie si les embeddings sont vraiment générés
"""

import os
import sys

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Pas 3 pour voir les vrais erreurs
os.environ['PYTHONIOENCODING'] = 'utf-8'

import warnings
warnings.filterwarnings('ignore')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("DIAGNOSTIC MODÈLE - Étape par étape")
print("=" * 70)

# Test 1: Import des dépendances
print("\n[TEST 1] Vérification des dépendances")
try:
    import tensorflow as tf
    import keras
    import numpy as np
    print(f"  ✅ TensorFlow: {tf.__version__}")
    print(f"  ✅ Keras: {keras.__version__}")
    print(f"  ✅ NumPy: {np.__version__}")
except Exception as e:
    print(f"  ❌ {e}")
    sys.exit(1)

# Test 2: Importer le model handler
print("\n[TEST 2] Importer SiameseModelHandler")
try:
    from utils.model_handler import SiameseModelHandler
    print(f"  ✅ SiameseModelHandler importé")
except Exception as e:
    print(f"  ❌ {e}")
    sys.exit(1)

# Test 3: Charger la configuration
print("\n[TEST 3] Charger la configuration")
try:
    from config import Config
    config = Config()
    print(f"  ✅ Config chargée")
    print(f"    - MODEL_PATH: {config.MODEL_PATH}")
    print(f"    - MODEL_EXISTS: {os.path.exists(config.MODEL_PATH)}")
    if os.path.exists(config.MODEL_PATH):
        print(f"    - MODEL_SIZE: {os.path.getsize(config.MODEL_PATH) / 1024 / 1024:.2f} MB")
except Exception as e:
    print(f"  ❌ {e}")
    sys.exit(1)

# Test 4: Créer le handler (lazy loading)
print("\n[TEST 4] Créer SiameseModelHandler (lazy loading)")
try:
    model_handler = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    print(f"  ✅ Handler créé (pas de chargement encore)")
    print(f"    - Model loaded flag: {model_handler.model_loaded}")
    print(f"    - Threshold: {model_handler.config.get('threshold')}")
except Exception as e:
    print(f"  ❌ {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Essayer de charger réellement le modèle
print("\n[TEST 5] CHARGER LE MODÈLE (première utilisation)")
try:
    print(f"  Tentative de chargement avec keras.models.load_model()...")
    
    # Essayer un petit embedding
    test_image = np.random.rand(1, 224, 224, 3).astype(np.float32)
    embedding = model_handler.get_embedding(test_image)
    
    if embedding is None:
        print(f"  ❌ get_embedding() retourna None!")
        print(f"    Le modèle n'a PAS pu être chargé")
    else:
        print(f"  ✅ Modèle chargé et embedding généré")
        print(f"    - Embedding shape: {embedding.shape}")
        print(f"    - Norm: {np.linalg.norm(embedding):.6f}")
        print(f"    - First 5 values: {embedding[:5]}")
        
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()

# Test 6: Vérifier les clients en DB
print("\n[TEST 6] Vérifier les clients enrôlés en DB")
try:
    from core import SignatureVerificationSystem
    system = SignatureVerificationSystem()
    clients = system.db.get_all_clients()
    
    print(f"  Total clients: {len(clients)}")
    
    for client_id, client in list(clients.items())[:2]:
        sigs = client.get('signatures', [])
        valid_sigs = [s for s in sigs if s.get('embedding')]
        print(f"    - {client['first_name']}: {len(sigs)} signatures, {len(valid_sigs)} avec embedding")
        
        if valid_sigs:
            emb = np.array(valid_sigs[0]['embedding'])
            print(f"      First embedding: shape={emb.shape}, norm={np.linalg.norm(emb):.6f}")
            
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("FIN DU DIAGNOSTIC")
print("=" * 70)
