#!/usr/bin/env python
"""Test de chargement du modèle signature_encoder.keras"""

from core import SignatureVerificationSystem
from PIL import Image
import numpy as np
import os
import tempfile

print("=" * 60)
print("TEST DE CHARGEMENT DU MODÈLE")
print("=" * 60)

print("\n[1] Initialisation du système...")
sys = SignatureVerificationSystem()

# Créer une image de test simple
print("\n[2] Création d'une image de test...")
with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
    tmp_path = tmp.name
    img = Image.new('L', (224, 224), color=128)
    img.save(tmp_path)
    print(f"    Image créée: {tmp_path}")

try:
    print("\n[3] Test du modèle - génération d'embedding...")
    test_image = sys.preprocessor.preprocess(tmp_path)
    
    if test_image is not None:
        print(f"    Image prétraitée: shape={test_image.shape}")
        
        embedding = sys.model.get_embedding(test_image)
        
        if embedding is not None:
            print(f"\n✓ SUCCESS - Embedding généré!")
            print(f"  • Dimension: {embedding.shape}")
            print(f"  • Type: {embedding.dtype}")
            print(f"  • Norme L2: {np.linalg.norm(embedding):.4f}")
            
            status = sys.model.get_status()
            print(f"\n✓ Statut du modèle:")
            print(f"  • Chargé: {status['loaded']}")
            print(f"  • Disponible: {status['available']}")
            print(f"  • Seuil: {status['threshold']:.4f}")
            print(f"  • Chemin: {status['path']}")
            
        else:
            print("✗ ERREUR: Embedding vide")
    else:
        print("✗ ERREUR: Image non prétraitée")
        
finally:
    if os.path.exists(tmp_path):
        os.remove(tmp_path)
        print(f"\n[4] Fichier temporaire supprimé")

print("\n" + "=" * 60)
print("TEST TERMINÉ")
print("=" * 60)
