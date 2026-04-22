#!/usr/bin/env python3
"""
Test pour vérifier si le modèle peut être chargé après mise à jour des dépendances
"""

import os
import sys

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['PYTHONIOENCODING'] = 'utf-8'

import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("TEST POST-UPDATE: Vérification du chargement du modèle")
print("=" * 70)

# ===== CHECK 1: Versions =====
print("\n[CHECK 1] Versions des dépendances")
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

# ===== CHECK 2: Model file =====
print("\n[CHECK 2] Fichier modèle")
model_path = 'signature_encoder.keras'
if os.path.exists(model_path):
    size_mb = os.path.getsize(model_path) / (1024 * 1024)
    print(f"  ✅ Exists: {model_path} ({size_mb:.2f} MB)")
else:
    print(f"  ❌ NOT FOUND: {model_path}")
    sys.exit(1)

# ===== CHECK 3: Essayer de charger le modèle =====
print("\n[CHECK 3] Chargement du modèle Keras")
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    from utils.model_handler import SiameseModelHandler
    from config import Config
    
    config = Config()
    model_handler = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    
    print(f"  ✅ Handler créé")
    
    # Essayer de charger le modèle
    import numpy as np
    test_img = np.random.rand(1, 224, 224, 3).astype(np.float32)
    embedding = model_handler.get_embedding(test_img)
    
    if embedding is None:
        print(f"  ❌ Embedding is None!")
        sys.exit(1)
    else:
        print(f"  ✅ Model loaded successfully!")
        print(f"     - Embedding shape: {embedding.shape}")
        print(f"     - Embedding norm: {np.linalg.norm(embedding):.6f}")
        print(f"\n✅ MODEL IS NOW FUNCTIONAL")
        
except Exception as e:
    print(f"  ❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()
    print(f"\n❌ MODEL IS STILL BROKEN - need different fix")
    sys.exit(1)

print("\n" + "=" * 70)
print("SUCCESS - Le modèle fonctionne!")
print("=" * 70)
