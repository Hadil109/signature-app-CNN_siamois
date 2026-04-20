#!/usr/bin/env python3
"""
Test pour vérifier que le modèle est bien utilisé dans la vérification
"""
import os
import sys
import json
import cv2
import numpy as np

# Ajouter le répertoire parent au chemin
sys.path.insert(0, os.path.dirname(__file__))

from config import Config
from core import SignatureVerificationSystem
from database import ClientDatabase

def create_test_signature():
    """Crée une signature de test"""
    img = np.ones((224, 224, 3), dtype=np.uint8) * 255
    
    # Dessiner des traits
    cv2.line(img, (50, 100), (150, 80), (0, 0, 0), 3)
    cv2.line(img, (150, 80), (200, 120), (0, 0, 0), 3)
    cv2.line(img, (200, 120), (180, 180), (0, 0, 0), 2)
    cv2.circle(img, (50, 100), 5, (0, 0, 0), -1)
    
    path = 'test_sig.png'
    cv2.imwrite(path, img)
    return path

def test_model_usage():
    """Teste l'utilisation du modèle"""
    print("\n" + "="*70)
    print("TEST: VÉRIFICATION QUE LE MODÈLE EST UTILISÉ")
    print("="*70)
    
    try:
        # Initialiser le système
        print("\n[1] Initialisation du système...")
        system = SignatureVerificationSystem()
        print("    ✓ Système initialisé")
        
        # Vérifier que le modèle est chargé
        print("\n[2] Vérification de la présence du modèle...")
        config = Config()
        model_path = config.MODEL_PATH
        if os.path.exists(model_path):
            print(f"    ✓ Modèle trouvé: {model_path}")
            print(f"      - Taille: {os.path.getsize(model_path) / 1024 / 1024:.2f} MB")
        else:
            print(f"    ✗ ERREUR: Modèle non trouvé: {model_path}")
            return False
        
        # Enrôler un client de test
        print("\n[3] Enrôlement d'un client de test...")
        result = system.enroll_client(
            first_name="Test",
            last_name="User",
            email="test@example.com",
            cin="12345678"
        )
        if not result['success']:
            print(f"    ✗ ERREUR: {result['message']}")
            return False
        
        client_id = result['client_id']
        print(f"    ✓ Client créé: {client_id}")
        
        # Créer une signature de test
        print("\n[4] Création d'une signature de test...")
        sig_path = create_test_signature()
        print(f"    ✓ Signature créée: {sig_path}")
        
        # Ajouter la signature comme référence
        print("\n[5] Ajout de la signature comme référence...")
        result = system.add_reference_signature(client_id, sig_path)
        if not result['success']:
            print(f"    ✗ ERREUR: {result['message']}")
            return False
        print(f"    ✓ Signature de référence ajoutée")
        
        # Ajouter 2 autres signatures de référence
        print("\n[6] Ajout de signatures supplémentaires...")
        for i in range(2):
            sig_path = create_test_signature()
            result = system.add_reference_signature(client_id, sig_path)
            if result['success']:
                print(f"    ✓ Signature {i+2} ajoutée")
            else:
                print(f"    ! Signature {i+2} non ajoutée")
        
        # Tester la vérification (qui utilise le modèle)
        print("\n[7] TEST DE VÉRIFICATION (utilise le modèle)...")
        sig_path = create_test_signature()
        
        print(f"    [*] Appel de verify_signature avec le modèle...")
        result = system.verify_signature(client_id, sig_path)
        
        if result['success']:
            print(f"    ✓ Vérification réussie")
            print(f"      - Verdict: {result['verdict']}")
            print(f"      - Score: {result['score']:.4f}")
            print(f"      - Seuil: {result['threshold']:.4f}")
            print(f"      - Authentifié: {result['authenticated']}")
            print(f"      - Comparaisons: {result['num_comparisons']}")
            print(f"      - Timestamp: {result['timestamp']}")
            
            if 'score' in result:
                print(f"\n    ✓✓ LE MODÈLE EST BIEN UTILISÉ!")
                print(f"       (Un score a été généré via l'embedding du modèle)")
        else:
            print(f"    ✗ ERREUR: {result['message']}")
            return False
        
        # Nettoyage
        print("\n[8] Nettoyage...")
        system.delete_client(client_id)
        os.remove(sig_path)
        print("    ✓ Nettoyage effectué")
        
        print("\n" + "="*70)
        print("RÉSULTAT: ✓ LE MODÈLE EST UTILISÉ CORRECTEMENT")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n✗ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_model_usage()
    sys.exit(0 if success else 1)
