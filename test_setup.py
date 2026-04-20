"""
Tests Unitaires - SecureSign
Tests basiques pour valider les composants principaux
"""

import unittest
import os
import json
import sys
from pathlib import Path

# Ajouter le répertoire racine au chemin
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestConfiguration(unittest.TestCase):
    """Tests de configuration"""
    
    def test_config_exists(self):
        """Vérifie que config.py existe"""
        self.assertTrue(os.path.exists('config.py'))
    
    def test_model_exists(self):
        """Vérifie que le modèle existe"""
        self.assertTrue(os.path.exists('signature_encoder.keras'))
    
    def test_config_json_exists(self):
        """Vérifie que la config JSON existe"""
        self.assertTrue(os.path.exists('verification_config.json'))
    
    def test_config_json_valid(self):
        """Vérifie que la config JSON est valide"""
        with open('verification_config.json', 'r') as f:
            config = json.load(f)
        
        # Vérifier les clés principales
        required_keys = ['threshold', 'embedding_dim', 'img_size']
        for key in required_keys:
            self.assertIn(key, config)
        
        # Vérifier les valeurs
        self.assertEqual(config['embedding_dim'], 128)
        self.assertEqual(config['img_size'], [224, 224])


class TestDirectoryStructure(unittest.TestCase):
    """Tests de la structure de répertoires"""
    
    def test_core_dir_exists(self):
        """Vérifie que le répertoire core existe"""
        self.assertTrue(os.path.isdir('core'))
    
    def test_database_dir_exists(self):
        """Vérifie que le répertoire database existe"""
        self.assertTrue(os.path.isdir('database'))
    
    def test_utils_dir_exists(self):
        """Vérifie que le répertoire utils existe"""
        self.assertTrue(os.path.isdir('utils'))
    
    def test_templates_dir_exists(self):
        """Vérifie que le répertoire templates existe"""
        self.assertTrue(os.path.isdir('templates'))
    
    def test_static_dir_exists(self):
        """Vérifie que le répertoire static existe"""
        self.assertTrue(os.path.isdir('static'))


class TestPythonModules(unittest.TestCase):
    """Tests des modules Python"""
    
    def test_app_exists(self):
        """Vérifie que app.py existe"""
        self.assertTrue(os.path.exists('app.py'))
    
    def test_verification_system_exists(self):
        """Vérifie que verification_system.py existe"""
        self.assertTrue(os.path.exists('core/verification_system.py'))
    
    def test_client_db_exists(self):
        """Vérifie que client_db.py existe"""
        self.assertTrue(os.path.exists('database/client_db.py'))
    
    def test_model_handler_exists(self):
        """Vérifie que model_handler.py existe"""
        self.assertTrue(os.path.exists('utils/model_handler.py'))
    
    def test_image_processor_exists(self):
        """Vérifie que image_processor.py existe"""
        self.assertTrue(os.path.exists('utils/image_processor.py'))


class TestHTMLTemplates(unittest.TestCase):
    """Tests des templates HTML"""
    
    def test_index_exists(self):
        """Vérifie que index.html existe"""
        self.assertTrue(os.path.exists('templates/index.html'))
    
    def test_dashboard_exists(self):
        """Vérifie que dashboard.html existe"""
        self.assertTrue(os.path.exists('templates/dashboard.html'))
    
    def test_enroll_exists(self):
        """Vérifie que enroll.html existe"""
        self.assertTrue(os.path.exists('templates/enroll.html'))
    
    def test_verify_exists(self):
        """Vérifie que verify.html existe"""
        self.assertTrue(os.path.exists('templates/verify.html'))
    
    def test_clients_exists(self):
        """Vérifie que clients.html existe"""
        self.assertTrue(os.path.exists('templates/clients.html'))


class TestStaticAssets(unittest.TestCase):
    """Tests des assets statiques"""
    
    def test_css_exists(self):
        """Vérifie que style.css existe"""
        self.assertTrue(os.path.exists('static/css/style.css'))
    
    def test_main_js_exists(self):
        """Vérifie que main.js existe"""
        self.assertTrue(os.path.exists('static/js/main.js'))
    
    def test_js_files_count(self):
        """Vérifie le nombre de fichiers JavaScript"""
        js_files = [
            'static/js/main.js',
            'static/js/dashboard.js',
            'static/js/enroll.js',
            'static/js/verify.js',
            'static/js/clients.js'
        ]
        
        for js_file in js_files:
            self.assertTrue(os.path.exists(js_file))


class TestDocumentation(unittest.TestCase):
    """Tests de la documentation"""
    
    def test_readme_exists(self):
        """Vérifie que README.md existe"""
        self.assertTrue(os.path.exists('README.md'))
    
    def test_quickstart_exists(self):
        """Vérifie que QUICKSTART.md existe"""
        self.assertTrue(os.path.exists('QUICKSTART.md'))
    
    def test_implementation_exists(self):
        """Vérifie que IMPLEMENTATION.md existe"""
        self.assertTrue(os.path.exists('IMPLEMENTATION.md'))
    
    def test_api_tests_exists(self):
        """Vérifie que API_TESTS.md existe"""
        self.assertTrue(os.path.exists('API_TESTS.md'))


class TestRequirements(unittest.TestCase):
    """Tests des dépendances"""
    
    def test_requirements_exists(self):
        """Vérifie que requirements.txt existe"""
        self.assertTrue(os.path.exists('requirements.txt'))
    
    def test_requirements_not_empty(self):
        """Vérifie que requirements.txt n'est pas vide"""
        with open('requirements.txt', 'r') as f:
            content = f.read().strip()
            self.assertTrue(len(content) > 0)
    
    def test_required_packages(self):
        """Vérifie que les packages requis sont listés"""
        with open('requirements.txt', 'r') as f:
            content = f.read().lower()
        
        required = ['flask', 'tensorflow', 'opencv', 'numpy', 'pillow']
        for package in required:
            self.assertIn(package, content)


def run_tests():
    """Lance tous les tests"""
    # Créer une suite de tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Ajouter tous les tests
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestDirectoryStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestPythonModules))
    suite.addTests(loader.loadTestsFromTestCase(TestHTMLTemplates))
    suite.addTests(loader.loadTestsFromTestCase(TestStaticAssets))
    suite.addTests(loader.loadTestsFromTestCase(TestDocumentation))
    suite.addTests(loader.loadTestsFromTestCase(TestRequirements))
    
    # Lancer les tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Afficher résumé
    print("\n" + "="*60)
    print("  RÉSUMÉ DES TESTS")
    print("="*60)
    print(f"\n✅ Tests réussis: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"❌ Erreurs: {len(result.errors)}")
    print(f"⚠️  Échecs: {len(result.failures)}")
    print(f"\nTotal: {result.testsRun} tests")
    
    if result.wasSuccessful():
        print("\n🎉 TOUS LES TESTS RÉUSSIS!")
        return 0
    else:
        print("\n⚠️  CERTAINS TESTS ONT ÉCHOUÉ")
        return 1


if __name__ == '__main__':
    exit_code = run_tests()
    sys.exit(exit_code)
