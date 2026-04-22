"""
TEST COMPLET: ENRÔLEMENT → VÉRIFICATION
Diagnostic du système d'authentification de signatures
"""

import requests
import json
import os
from pathlib import Path
import time

BASE_URL = "http://localhost:5000"
API_URL = f"{BASE_URL}/api"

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

# ============================================================
# TEST 1: Vérifier que le serveur est actif
# ============================================================
def test_server_health():
    print_header("TEST 1: Vérification du serveur")
    try:
        response = requests.get(BASE_URL, timeout=5)
        print_success(f"Serveur actif (HTTP {response.status_code})")
        return True
    except Exception as e:
        print_error(f"Serveur non accessible: {e}")
        return False

# ============================================================
# TEST 2: Lister les clients actuels
# ============================================================
def test_list_clients():
    print_header("TEST 2: Lister les clients existants")
    try:
        response = requests.get(f"{API_URL}/clients")
        if response.status_code != 200:
            print_error(f"HTTP {response.status_code}")
            return None
        
        data = response.json()
        if not data.get('success'):
            print_error(data.get('message', 'Erreur inconnue'))
            return None
        
        clients = data.get('clients', [])
        print_success(f"Total: {len(clients)} client(s)")
        
        for client in clients:
            sigs = client.get('signatures_count', 0)
            status = "✓ Prêt" if sigs >= 2 else f"✗ Besoin {2-sigs} sig(s)"
            print_info(f"  {client['name']} | {sigs} sig(s) | {status}")
        
        return clients
    except Exception as e:
        print_error(f"Exception: {e}")
        return None

# ============================================================
# TEST 3: Créer un client test
# ============================================================
def test_create_client():
    print_header("TEST 3: Créer un client test")
    
    client_data = {
        "first_name": "TestUser",
        "last_name": "Integration",
        "email": f"test_{int(time.time())}@test.com",
        "cin": f"TEST{int(time.time())}"
    }
    
    try:
        response = requests.post(f"{API_URL}/clients", json=client_data)
        if response.status_code not in [200, 201]:
            print_error(f"HTTP {response.status_code}")
            print_info(f"Réponse: {response.text}")
            return None
        
        data = response.json()
        if not data.get('success'):
            print_error(data.get('message', 'Erreur inconnue'))
            return None
        
        client_id = data.get('client_id')
        print_success(f"Client créé: {client_id}")
        print_info(f"  Nom: {client_data['first_name']} {client_data['last_name']}")
        print_info(f"  Email: {client_data['email']}")
        
        return client_id
    except Exception as e:
        print_error(f"Exception: {e}")
        return None

# ============================================================
# TEST 4: Trouver une signature test
# ============================================================
def find_test_signature():
    print_header("TEST 4: Chercher une signature test")
    
    # Chercher dans client_data/signatures ou uploads
    possible_paths = [
        "client_data/signatures",
        "uploads",
        "data/client_signatures"
    ]
    
    for path_base in possible_paths:
        if not os.path.exists(path_base):
            continue
        
        # Parcourir les répertoires
        for root, dirs, files in os.walk(path_base):
            for file in files:
                if file.endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    full_path = os.path.join(root, file)
                    size_kb = os.path.getsize(full_path) / 1024
                    print_success(f"Trouvé: {full_path} ({size_kb:.1f} KB)")
                    return full_path
    
    print_error("Aucune signature trouvée. Créez d'abord un client avec des signatures.")
    return None

# ============================================================
# TEST 5: Charger une signature pour un client
# ============================================================
def test_upload_signature(client_id, signature_path):
    print_header(f"TEST 5: Charger signature pour client {client_id}")
    
    if not os.path.exists(signature_path):
        print_error(f"Fichier introuvable: {signature_path}")
        return False
    
    try:
        with open(signature_path, 'rb') as f:
            files = {'signature': (os.path.basename(signature_path), f, 'image/png')}
            response = requests.post(
                f"{API_URL}/clients/{client_id}/signatures",
                files=files
            )
        
        if response.status_code not in [200, 201]:
            print_error(f"HTTP {response.status_code}")
            print_info(f"Réponse: {response.text}")
            return False
        
        data = response.json()
        if not data.get('success'):
            print_error(data.get('message', 'Erreur inconnue'))
            return False
        
        sig_id = data.get('signature_id')
        dim = data.get('embedding_dim', '?')
        print_success(f"Signature chargée: {sig_id} (dim={dim})")
        
        return True
    except Exception as e:
        print_error(f"Exception: {e}")
        return False

# ============================================================
# TEST 6: Vérifier les infos du client
# ============================================================
def test_get_client_info(client_id):
    print_header(f"TEST 6: Infos détaillées du client {client_id}")
    
    try:
        response = requests.get(f"{API_URL}/clients/{client_id}")
        if response.status_code != 200:
            print_error(f"HTTP {response.status_code}")
            return None
        
        data = response.json()
        if not data.get('success'):
            print_error(data.get('message', 'Erreur inconnue'))
            return None
        
        client = data.get('client', {})
        print_success(f"Client: {client.get('first_name')} {client.get('last_name')}")
        print_info(f"  Signatures: {len(client.get('signatures', []))} / {client.get('signatures_count', 0)} valides")
        print_info(f"  Vérifications: {client.get('verifications_count', 0)}")
        
        # Afficher les embeddings
        sigs = client.get('signatures', [])
        for sig in sigs:
            has_emb = "✓" if sig.get('embedding') else "✗"
            print_info(f"    [{has_emb}] {sig.get('id', '?')}: embedding_dim={len(sig.get('embedding', [])) if sig.get('embedding') else 0}")
        
        return client
    except Exception as e:
        print_error(f"Exception: {e}")
        return None

# ============================================================
# TEST 7: Vérifier une signature authentique
# ============================================================
def test_verify_authentic(client_id, signature_path):
    print_header(f"TEST 7: Vérifier signature authentique pour {client_id}")
    
    if not os.path.exists(signature_path):
        print_error(f"Fichier introuvable: {signature_path}")
        return None
    
    try:
        with open(signature_path, 'rb') as f:
            files = {'signature': (os.path.basename(signature_path), f, 'image/png')}
            data = {'client_id': client_id}
            response = requests.post(
                f"{API_URL}/verify",
                data=data,
                files=files
            )
        
        if response.status_code not in [200, 201]:
            print_error(f"HTTP {response.status_code}")
            print_info(f"Réponse: {response.text}")
            return None
        
        result = response.json()
        if not result.get('success'):
            print_error(result.get('message', 'Erreur inconnue'))
            return None
        
        verdict = "✓ AUTHENTIQUE" if result.get('is_authentic') else "✗ REJETÉE"
        score = result.get('similarity_score', 0)
        threshold = result.get('threshold', 0)
        comparisons = result.get('comparisons_count', 0)
        
        print_success(f"Vérification complète")
        print_info(f"  Verdict: {verdict}")
        print_info(f"  Score: {score:.4f} (seuil: {threshold:.4f})")
        print_info(f"  Comparaisons: {comparisons}")
        print_info(f"  Confiance: {result.get('confidence', '?')}")
        
        if result.get('scores_detail'):
            print_info(f"  Détails: min={result.get('score_min', 0):.4f}, "
                      f"max={result.get('score_max', 0):.4f}")
            print_info(f"    Scores individuels: {result.get('scores_detail')}")
        
        return result
    except Exception as e:
        print_error(f"Exception: {e}")
        return None

# ============================================================
# TEST 8: Vérifier que le client apparaît dans la liste
# ============================================================
def test_verify_client_in_list(client_id):
    print_header(f"TEST 8: Vérifier que {client_id} est dans la liste des clients")
    
    clients = test_list_clients()
    if not clients:
        print_error("Impossible de récupérer la liste des clients")
        return False
    
    found = False
    for client in clients:
        if client.get('id') == client_id:
            found = True
            print_success(f"Client trouvé dans la liste!")
            print_info(f"  {client['name']} — {client.get('signatures_count', 0)} sig(s)")
            break
    
    if not found:
        print_error(f"Client {client_id} NE PAS dans la liste!")
    
    return found

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("\n" + "█"*70)
    print("█  TEST COMPLET: SYSTÈME D'AUTHENTIFICATION DE SIGNATURES")
    print("█"*70)
    
    # Test 1: Server health
    if not test_server_health():
        print("\n❌ Le serveur n'est pas accessible. Lancez-le d'abord!")
        exit(1)
    
    # Test 2: List clients
    existing_clients = test_list_clients()
    
    # Si des clients existent avec des signatures, tester la vérification
    if existing_clients:
        ready_clients = [c for c in existing_clients if c.get('signatures_count', 0) >= 2]
        
        if ready_clients:
            print_header("CLIENTS PRÊTS POUR VÉRIFICATION TROUVÉS!")
            client_to_test = ready_clients[0]
            sig_path = find_test_signature()
            
            if sig_path:
                print_info(f"Utilisation du client: {client_to_test['name']} ({client_to_test['id']})")
                test_get_client_info(client_to_test['id'])
                result = test_verify_authentic(client_to_test['id'], sig_path)
                
                if result:
                    print_header("RÉSULTATS FINAUX")
                    print_success("✓ Vérification complète!")
                    if result.get('is_authentic'):
                        print_success("✓ Score suffisant pour signature authentique")
                    else:
                        print_error("✗ Score trop bas pour signature authentique")
                        print_info(f"  Score: {result.get('similarity_score', 0):.4f}")
                        print_info(f"  Seuil: {result.get('threshold', 0):.4f}")
            else:
                print_error("Aucune signature trouvée pour tester la vérification")
    
    print("\n" + "█"*70)
    print("█  FIN DES TESTS")
    print("█"*70 + "\n")
