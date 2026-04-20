#!/usr/bin/env python
"""
Script de validation de l'installation - SecureSign
Vérifie que tous les composants sont correctement configurés
"""

import os
import sys
import json

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_file(filename, description):
    """Vérifie l'existence d'un fichier"""
    exists = os.path.exists(filename)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {filename}")
    return exists

def check_directory(dirname, description):
    """Vérifie l'existence d'un dossier"""
    exists = os.path.isdir(dirname)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {dirname}")
    return exists

def check_imports():
    """Vérifie les imports Python"""
    print_header("Vérification des Importations Python")
    
    packages = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'tensorflow': 'TensorFlow',
        'cv2': 'OpenCV',
        'numpy': 'NumPy',
        'PIL': 'Pillow',
        'sklearn': 'Scikit-learn'
    }
    
    all_ok = True
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - NON INSTALLÉ")
            all_ok = False
    
    return all_ok

def check_files():
    """Vérifie les fichiers essentiels"""
    print_header("Vérification des Fichiers Essentiels")
    
    files = [
        ('app.py', 'Application Flask principale'),
        ('config.py', 'Configuration'),
        ('requirements.txt', 'Dépendances'),
        ('signature_encoder.keras', 'Modèle IA'),
        ('verification_config.json', 'Config du modèle'),
        ('README.md', 'Documentation'),
    ]
    
    all_ok = True
    for filename, description in files:
        if not check_file(filename, description):
            all_ok = False
    
    return all_ok

def check_directories():
    """Vérifie les répertoires essentiels"""
    print_header("Vérification des Répertoires")
    
    dirs = [
        ('core', 'Module core'),
        ('database', 'Module database'),
        ('utils', 'Module utils'),
        ('static', 'Assets static'),
        ('templates', 'Templates HTML'),
    ]
    
    all_ok = True
    for dirname, description in dirs:
        if not check_directory(dirname, description):
            all_ok = False
    
    return all_ok

def check_config():
    """Vérifie la configuration du modèle"""
    print_header("Vérification de la Configuration du Modèle")
    
    try:
        with open('verification_config.json', 'r') as f:
            config = json.load(f)
        
        print(f"✅ Fichier de configuration valide")
        print(f"   - Seuil: {config.get('threshold', 'N/A')}")
        print(f"   - Précision (AUC): {config.get('auc', 'N/A')}")
        print(f"   - Dimension embedding: {config.get('embedding_dim', 'N/A')}")
        print(f"   - Taille image: {config.get('img_size', 'N/A')}")
        return True
    except Exception as e:
        print(f"❌ Erreur lecture config: {e}")
        return False

def check_modules():
    """Vérifie les modules Python"""
    print_header("Vérification des Modules Python")
    
    modules = [
        ('core', 'verification_system.py'),
        ('database', 'client_db.py'),
        ('utils', 'image_processor.py'),
        ('utils', 'model_handler.py'),
    ]
    
    all_ok = True
    for folder, filename in modules:
        path = os.path.join(folder, filename)
        if not check_file(path, f"Module {filename}"):
            all_ok = False
    
    return all_ok

def check_templates():
    """Vérifie les templates HTML"""
    print_header("Vérification des Templates HTML")
    
    templates = [
        ('templates/index.html', 'Page accueil'),
        ('templates/dashboard.html', 'Page tableau de bord'),
        ('templates/enroll.html', 'Page enrôlement'),
        ('templates/verify.html', 'Page vérification'),
        ('templates/clients.html', 'Page clients'),
    ]
    
    all_ok = True
    for filepath, description in templates:
        if not check_file(filepath, description):
            all_ok = False
    
    return all_ok

def check_static():
    """Vérifie les assets statiques"""
    print_header("Vérification des Assets Statiques")
    
    assets = [
        ('static/css/style.css', 'Stylesheet CSS'),
        ('static/js/main.js', 'JavaScript global'),
        ('static/js/dashboard.js', 'JS dashboard'),
        ('static/js/enroll.js', 'JS enrôlement'),
        ('static/js/verify.js', 'JS vérification'),
        ('static/js/clients.js', 'JS clients'),
    ]
    
    all_ok = True
    for filepath, description in assets:
        if not check_file(filepath, description):
            all_ok = False
    
    return all_ok

def main():
    """Fonction principale"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "🏦 VALIDATION SECURESIGN" + " "*18 + "║")
    print("║" + " "*58 + "║")
    print("║" + " Application Bancaire de Vérification de Signatures" + " "*6 + "║")
    print("╚" + "="*58 + "╝")
    
    results = {
        'Fichiers essentiels': check_files(),
        'Répertoires': check_directories(),
        'Modules Python': check_modules(),
        'Templates HTML': check_templates(),
        'Assets statiques': check_static(),
        'Configuration du modèle': check_config(),
        'Importations Python': check_imports(),
    }
    
    print_header("Résumé de Validation")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    for check_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {check_name}")
    
    print(f"\n{'='*60}")
    print(f"  RÉSULTAT: {passed}/{total} vérifications réussies")
    print(f"{'='*60}\n")
    
    if failed == 0:
        print("🎉 TOUS LES CONTRÔLES RÉUSSIS!")
        print("L'application est prête pour démarrer.\n")
        print("Lancez avec: python app.py")
        print("Accédez à: http://localhost:5000\n")
        return 0
    else:
        print(f"⚠️  {failed} contrôle(s) échoué(s)")
        print("Veuillez corriger les problèmes avant de démarrer.\n")
        return 1

if __name__ == '__main__':
    sys.exit(main())
