"""
DIAGNOSTIC DÉTAILLÉ: Vérifier les embeddings et les scores
Teste avec les véritables signatures de référence du client
"""

import json
import numpy as np
from pathlib import Path
import sys

# Ajouter le path pour importer les modules
sys.path.insert(0, r'c:\Users\HADIL\Desktop\sig_app')

from utils.model_handler import SiameseModelHandler, safe_l2_normalize
from database.client_db import ClientDatabase
from config import Config

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_info(text):
    print(f"  ℹ  {text}")

def print_success(text):
    print(f"  ✓  {text}")

def print_error(text):
    print(f"  ✗  {text}")

def print_warning(text):
    print(f"  ⚠  {text}")

# ============================================================
# TEST 1: Vérifier les embeddings en base de données
# ============================================================
def test_embeddings_in_db():
    print_header("TEST 1: Vérifier les embeddings en base de données")
    
    db = ClientDatabase('client_data/clients.json')
    clients = db.get_all_clients()
    
    for client_id, client in clients.items():
        sigs = client.get('signatures', [])
        if len(sigs) >= 2:
            print_success(f"Client: {client['first_name']} {client['last_name']} ({client_id})")
            print_info(f"  Signatures: {len(sigs)}")
            
            for i, sig in enumerate(sigs[:3]):  # Afficher les 3 premières
                emb = sig.get('embedding', [])
                if emb:
                    arr = np.array(emb, dtype=np.float32)
                    norm = np.linalg.norm(arr)
                    print_info(f"    [{i}] {sig.get('id', '?')}: dim={len(emb)}, norm={norm:.6f}")
                    
                    # Vérifier si elle est normalisée (norm ≈ 1.0)
                    if abs(norm - 1.0) > 0.01:
                        print_warning(f"        Embedding NON normalisé! (norm={norm:.6f})")
                    else:
                        print_success(f"        Normalisé correctement")
                else:
                    print_error(f"    [{i}] {sig.get('id', '?')}: AUCUN EMBEDDING!")
            
            return client_id, client  # Retourner le premier client prêt
    
    print_error("Aucun client avec 2+ signatures trouvé")
    return None, None

# ============================================================
# TEST 2: Vérifier le modèle et sa normalisation
# ============================================================
def test_model_normalization(config):
    print_header("TEST 2: Vérifier le modèle et sa normalisation")
    
    model = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    
    print_info(f"Threshold du modèle: {model.config.get('threshold', 0.74):.4f}")
    print_info(f"Embedding dim: {model.config.get('embedding_dim', 128)}")
    
    # Créer deux vecteurs de test
    test_vec1 = np.random.randn(128).astype(np.float32)
    test_vec2 = np.random.randn(128).astype(np.float32)
    
    # Les normaliser avec la fonction utilisée
    norm_vec1 = safe_l2_normalize(test_vec1)
    norm_vec2 = safe_l2_normalize(test_vec2)
    
    # Vérifier la norme
    norm1 = np.linalg.norm(norm_vec1)
    norm2 = np.linalg.norm(norm_vec2)
    
    print_info(f"Norme du vec normalisé 1: {norm1:.6f}")
    print_info(f"Norme du vec normalisé 2: {norm2:.6f}")
    
    if abs(norm1 - 1.0) < 0.0001 and abs(norm2 - 1.0) < 0.0001:
        print_success("Normalisation correcte (normes ≈ 1.0)")
    else:
        print_error("Problème de normalisation!")
    
    # Tester le dot product
    similarity = float(np.dot(norm_vec1, norm_vec2))
    print_info(f"Dot product entre deux vecteurs aléatoires: {similarity:.6f}")
    print_info(f"  (Attendu entre -1.0 et 1.0)")

# ============================================================
# TEST 3: Vérifier le calcul du template
# ============================================================
def test_template_calculation(client_id, client, model):
    print_header(f"TEST 3: Vérifier le calcul du template pour {client_id}")
    
    embeddings = []
    sigs = client.get('signatures', [])
    
    for i, sig in enumerate(sigs):
        emb = sig.get('embedding', [])
        if emb:
            arr = np.array(emb, dtype=np.float32)
            embeddings.append(arr)
            print_info(f"  Signature {i}: dim={len(emb)}, norm={np.linalg.norm(arr):.6f}")
    
    if len(embeddings) < 2:
        print_error(f"Pas assez d'embeddings ({len(embeddings)})")
        return None
    
    # Calculer le template comme le fait le model
    ref_array = np.array(embeddings, dtype=np.float32)
    if ref_array.ndim == 1:
        ref_array = ref_array.reshape(1, -1)
    
    # Normaliser chaque référence
    ref_array_norm = np.array([
        safe_l2_normalize(r) for r in ref_array
    ], dtype=np.float32)
    
    print_info(f"  Après normalisation individuelle:")
    for i in range(len(ref_array_norm)):
        print_info(f"    [{i}] norm={np.linalg.norm(ref_array_norm[i]):.6f}")
    
    # Créer le template
    template = safe_l2_normalize(np.mean(ref_array_norm, axis=0))
    template_norm = np.linalg.norm(template)
    
    print_success(f"Template créé:")
    print_info(f"  Norme du template: {template_norm:.6f}")
    print_info(f"  Dim: {len(template)}")
    
    # Tester la similarité du template avec chaque référence
    print_info(f"  Similarités avec les références:")
    for i, ref in enumerate(ref_array_norm):
        sim = float(np.dot(template, ref))
        print_info(f"    Template vs Ref[{i}]: {sim:.6f}")
    
    return template, ref_array_norm

# ============================================================
# TEST 4: Tester la vérification avec une signature de référence
# ============================================================
def test_verify_with_reference(client_id, client, model, template, ref_embeddings):
    print_header(f"TEST 4: Tester la vérification avec les références")
    
    config = Config()
    threshold = float(config.THRESHOLD)
    
    print_info(f"Seuil utilisé: {threshold:.4f}")
    
    # Tester chaque référence comme si c'était une signature de test
    sigs = client.get('signatures', [])
    for i, sig in enumerate(sigs):
        emb = sig.get('embedding', [])
        if emb:
            test_emb = safe_l2_normalize(np.array(emb, dtype=np.float32))
            score = float(np.dot(template, test_emb))
            
            decision = "✓ AUTHENTIQUE" if score >= threshold else "✗ REJETÉE"
            print_info(f"  Ref[{i}] comme test: score={score:.6f} → {decision}")
    
    # Tester avec une moyenne des references (devrait donner le meilleur score)
    print_info(f"\n  Template vs. Références:")
    avg_ref = safe_l2_normalize(np.mean(ref_embeddings, axis=0))
    score_avg = float(np.dot(template, avg_ref))
    print_success(f"  Score avg refs: {score_avg:.6f}")

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("\n" + "█"*70)
    print("█  DIAGNOSTIC: Vérification des Embeddings et Scores")
    print("█"*70)
    
    # Test 1: Embeddings en DB
    client_id, client = test_embeddings_in_db()
    
    if not client:
        print("\n❌ Impossible de continuer sans client prêt")
        exit(1)
    
    # Configuration
    config = Config()
    
    # Test 2: Modèle et normalisation
    test_model_normalization(config)
    
    # Charger le modèle
    print_header("Chargement du modèle...")
    model = SiameseModelHandler(config.MODEL_PATH, config.CONFIG_PATH)
    print_success("Modèle chargé")
    
    # Test 3: Template
    template, ref_embeddings = test_template_calculation(client_id, client, model)
    
    if template is not None:
        # Test 4: Vérification
        test_verify_with_reference(client_id, client, model, template, ref_embeddings)
    
    print("\n" + "█"*70)
    print("█  FIN DU DIAGNOSTIC")
    print("█"*70 + "\n")
