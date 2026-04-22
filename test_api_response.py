"""
TEST API: Vérifier exactement ce que retourne le serveur
"""
import requests
import json

BASE_URL = "http://localhost:5000"
API_URL = f"{BASE_URL}/api"

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

print_header("TEST: API /clients Response")

try:
    response = requests.get(f"{API_URL}/clients", timeout=10)
    print(f"  Status Code: {response.status_code}")
    print(f"  Content-Type: {response.headers.get('content-type')}")
    
    data = response.json()
    print(f"\n  Raw JSON Response:")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
    # Vérifier les champs attendus par le frontend
    print_header("Vérification des champs attendus par frontend")
    
    if 'clients' in data:
        print(f"  ✓ Clé 'clients' présente ({len(data['clients'])} clients)")
        
        if data['clients']:
            first_client = data['clients'][0]
            print(f"\n  Premier client:")
            print(f"    - id: {first_client.get('id', '?')}")
            print(f"    - name: {first_client.get('name', '?')}")
            print(f"    - email: {first_client.get('email', '?')}")
            print(f"    - cin: {first_client.get('cin', '?')}")
            print(f"    - signatures_count: {first_client.get('signatures_count', '?')}")
            
            # Vérifier si tous les champs requis sont présents
            required_fields = ['id', 'name', 'email', 'cin', 'signatures_count']
            missing = [f for f in required_fields if f not in first_client]
            
            if missing:
                print(f"\n  ✗ Champs manquants: {missing}")
            else:
                print(f"\n  ✓ Tous les champs requis présents")
    else:
        print(f"  ✗ Clé 'clients' NOT FOUND!")
        
except Exception as e:
    print(f"  ✗ Erreur: {e}")
