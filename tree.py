#!/usr/bin/env python
"""
Script pour afficher la structure complète du projet
"""

import os
from pathlib import Path

def get_tree(directory, prefix="", max_depth=4, current_depth=0):
    """Génère un arbre de répertoire"""
    if current_depth >= max_depth:
        return ""
    
    try:
        items = sorted(os.listdir(directory))
    except PermissionError:
        return ""
    
    # Ignorer les dossiers
    ignore = {'.git', '__pycache__', '.vscode', '.idea', 'node_modules', 'venv', 'env', '.eggs'}
    items = [i for i in items if i not in ignore and not i.startswith('.')]
    
    tree = ""
    dirs = [i for i in items if os.path.isdir(os.path.join(directory, i))]
    files = [i for i in items if os.path.isfile(os.path.join(directory, i))]
    
    # Afficher les fichiers d'abord
    for i, file in enumerate(files):
        is_last = (i == len(files) - 1) and len(dirs) == 0
        connector = "└── " if is_last else "├── "
        tree += f"{prefix}{connector}{file}\n"
    
    # Puis les dossiers
    for i, dir_name in enumerate(dirs):
        is_last = i == len(dirs) - 1
        connector = "└── " if is_last else "├── "
        tree += f"{prefix}{connector}{dir_name}/\n"
        
        # Récursif
        extension = "    " if is_last else "│   "
        subdir_path = os.path.join(directory, dir_name)
        tree += get_tree(subdir_path, prefix + extension, max_depth, current_depth + 1)
    
    return tree

def main():
    print("\n")
    print("╔" + "="*60 + "╗")
    print("║" + " "*12 + "📂 STRUCTURE DU PROJET SECURESIGN" + " "*14 + "║")
    print("╚" + "="*60 + "╝")
    print()
    print("sig_app/")
    print(get_tree("."))
    
    print("\n" + "="*60)
    print("  DESCRIPTION DES DOSSIERS")
    print("="*60 + "\n")
    
    descriptions = {
        "core/": {
            "description": "Logique métier principale",
            "files": [
                "verification_system.py - Système de vérification signatures",
            ]
        },
        "database/": {
            "description": "Gestion de la base de données",
            "files": [
                "client_db.py - Gestionnaire base de données JSON",
            ]
        },
        "utils/": {
            "description": "Utilitaires et modules support",
            "files": [
                "image_processor.py - Traitement et prétraitement images",
                "model_handler.py - Gestion du modèle Siamese",
            ]
        },
        "templates/": {
            "description": "Pages HTML du frontend",
            "files": [
                "index.html - Page d'accueil avec hero section",
                "dashboard.html - Tableau de bord système",
                "enroll.html - Page d'enrôlement clients",
                "verify.html - Page de vérification signatures",
                "clients.html - Gestion des clients",
                "client_details.html - Détails d'un client",
            ]
        },
        "static/": {
            "description": "Assets statiques (CSS, JS)",
            "files": [
                "css/style.css - Feuille de styles principale",
                "js/main.js - JavaScript utilitaires",
                "js/dashboard.js - Logique tableau de bord",
                "js/enroll.js - Logique enrôlement",
                "js/verify.js - Logique vérification",
                "js/clients.js - Logique gestion clients",
            ]
        },
        "client_data/": {
            "description": "Données clients (généré automatiquement)",
            "files": [
                "clients.json - Base de données JSON",
                "signatures/ - Dossier des images signatures",
            ]
        },
        "uploads/": {
            "description": "Fichiers temporaires uploadés",
            "files": []
        }
    }
    
    for folder, info in descriptions.items():
        print(f"📁 {folder}")
        print(f"   {info['description']}")
        if info['files']:
            for file in info['files']:
                print(f"   - {file}")
        print()
    
    print("\n" + "="*60)
    print("  FICHIERS RACINE")
    print("="*60 + "\n")
    
    root_files = {
        "app.py": "Application Flask principale",
        "config.py": "Configuration centralisée",
        "requirements.txt": "Dépendances Python",
        "validate.py": "Script de validation",
        "tree.py": "Affichage structure projet",
        "signature_encoder.keras": "Modèle IA Siamese Encoder",
        "verification_config.json": "Configuration du modèle",
        "README.md": "Documentation complète",
        "QUICKSTART.md": "Guide démarrage rapide",
        "IMPLEMENTATION.md": "Détails implémentation",
    }
    
    for file, description in root_files.items():
        exists = "✅" if os.path.exists(file) else "❌"
        print(f"{exists} {file}")
        print(f"   └─ {description}")
    
    print("\n" + "="*60)
    print("  STATISTIQUES")
    print("="*60 + "\n")
    
    # Compter les fichiers
    def count_files(ext):
        count = 0
        for root, dirs, files in os.walk("."):
            for file in files:
                if file.endswith(ext):
                    count += 1
        return count
    
    stats = {
        ".py": "Fichiers Python",
        ".html": "Pages HTML",
        ".css": "Feuilles CSS",
        ".js": "Fichiers JavaScript",
        ".json": "Fichiers JSON",
        ".md": "Documentation",
    }
    
    for ext, description in stats.items():
        count = count_files(ext)
        print(f"  {description}: {count} fichier(s)")
    
    print("\n" + "="*60)
    print()

if __name__ == '__main__':
    main()
