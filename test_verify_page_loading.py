"""
TEST COMPLET: Simule ce qu'un navigateur ferait sur la page /verify
"""
import requests
import re
from bs4 import BeautifulSoup

BASE_URL = "http://localhost:5000"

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
# TEST 1: Charger la page /verify
# ============================================================
def test_load_verify_page():
    print_header("TEST 1: Charger la page /verify")
    
    try:
        response = requests.get(f"{BASE_URL}/verify", timeout=10)
        
        if response.status_code != 200:
            print_error(f"HTTP {response.status_code}")
            return None
        
        print_success(f"Page chargée (HTTP 200)")
        
        # Parser le HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Vérifier les éléments clés
        client_select = soup.find('select', id='client-select')
        signature_file = soup.find('input', id='signature-file')
        verify_form = soup.find('form', id='verify-form')
        
        if client_select:
            print_success("✓ #client-select trouvé")
        else:
            print_error("✗ #client-select NOT FOUND")
            
        if signature_file:
            print_success("✓ #signature-file trouvé")
        else:
            print_error("✗ #signature-file NOT FOUND")
            
        if verify_form:
            print_success("✓ #verify-form trouvé")
        else:
            print_error("✗ #verify-form NOT FOUND")
        
        return response.text
    except Exception as e:
        print_error(f"Erreur: {e}")
        return None

# ============================================================
# TEST 2: Vérifier si les scripts sont chargés
# ============================================================
def test_scripts_loaded(html):
    print_header("TEST 2: Vérifier si les scripts sont chargés")
    
    if not html:
        print_error("Pas de HTML à analyser")
        return
    
    # Chercher les scripts
    verify_js_found = 'js/verify.js' in html or 'verify.js' in html
    main_js_found = 'js/main.js' in html or 'main.js' in html
    
    if verify_js_found:
        print_success("✓ verify.js inclus")
    else:
        print_error("✗ verify.js NOT inclus")
        
    if main_js_found:
        print_warning("⚠ main.js NOT inclus (mais verify.js a un fallback)")
    else:
        print_info("ℹ main.js NON inclus (verify.js utilisera le fallback API_URL)")
    
    # Chercher loading-overlay
    if 'loading-overlay' in html:
        print_success("✓ loading-overlay trouvé")
    else:
        print_error("✗ loading-overlay NOT FOUND")

# ============================================================
# TEST 3: Vérifier la variable VERIFY_API_URL
# ============================================================
def test_api_url_definition(html):
    print_header("TEST 3: Vérifier la variable VERIFY_API_URL")
    
    if not html:
        return
    
    # Chercher la définition de VERIFY_API_URL dans verify.js
    if 'VERIFY_API_URL' in html:
        print_success("✓ VERIFY_API_URL est défini")
        
        # Chercher le pattern
        pattern = r"const VERIFY_API_URL\s*=\s*(.+?)(?:\n|;)"
        match = re.search(pattern, html)
        if match:
            print_info(f"  Définition: {match.group(1).strip()}")
    else:
        print_warning("⚠ VERIFY_API_URL reference NON TROUVÉE dans le HTML")

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("\n" + "█"*70)
    print("█  TEST: Simulation du chargement de la page /verify")
    print("█"*70)
    
    # Test 1: Charger la page
    html = test_load_verify_page()
    
    if html:
        # Test 2: Scripts
        test_scripts_loaded(html)
        
        # Test 3: API URL
        test_api_url_definition(html)
        
        # Test 4: API endpoint
        print_header("TEST 4: Vérifier l'API endpoint /api/clients")
        try:
            response = requests.get(f"{BASE_URL}/api/clients", timeout=10)
            if response.status_code == 200:
                data = response.json()
                total = data.get('total', 0)
                clients = data.get('clients', [])
                print_success(f"API retourne {len(clients)} client(s)")
                
                if not clients:
                    print_error("AUCUN CLIENT dans la base de données!")
                elif all(c.get('signatures_count', 0) == 0 for c in clients):
                    print_warning("⚠ Tous les clients ont 0 signatures")
                    print_warning("  La page affichera 'Aucun client enrôlé'")
                else:
                    ready_clients = [c for c in clients if c.get('signatures_count', 0) >= 2]
                    print_success(f"✓ {len(ready_clients)} client(s) prêt(s) pour vérification")
            else:
                print_error(f"Erreur API: HTTP {response.status_code}")
        except Exception as e:
            print_error(f"Erreur: {e}")
    
    print("\n" + "█"*70)
    print("█  FIN DU TEST")
    print("█"*70 + "\n")
