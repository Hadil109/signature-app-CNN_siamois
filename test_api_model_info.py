#!/usr/bin/env python
"""Test l'API /api/model/info"""
import requests
import json

try:
    print("Test de l'API /api/model/info...")
    r = requests.get('http://localhost:5000/api/model/info', timeout=5)
    print(f'Status: {r.status_code}')
    print(f'Content-Type: {r.headers.get("content-type")}')
    
    if r.status_code == 200:
        data = r.json()
        print(f'\n✓ Réponse JSON valide!')
        print(f'Clés principales: {list(data.keys())}')
        if 'model_info' in data:
            print(f'Sections du modèle: {list(data["model_info"].keys())}')
        print(f'\nPremiers 500 caractères:\n{r.text[:500]}')
    else:
        print(f'Erreur: Status {r.status_code}')
        print(f'Response: {r.text[:500]}')
except Exception as e:
    print(f'Erreur: {e}')
    import traceback
    traceback.print_exc()
