# 🏦 SecureSign - Guide de Démarrage Rapide

## 1️⃣ Installation

### Étape 1: Installer les dépendances
```bash
cd c:\Users\HADIL\Desktop\sig_app
pip install -r requirements.txt
```

### Étape 2: Vérifier le modèle
```bash
# Le fichier signature_encoder.keras doit être dans le répertoire racine
ls signature_encoder.keras  # ou dir signature_encoder.keras sur Windows
```

## 2️⃣ Lancement

```bash
python app.py
```

L'application démarrera sur: **http://localhost:5000**

## 3️⃣ Accès aux Pages

| Page | URL |
|------|-----|
| 🏠 Accueil | http://localhost:5000 |
| 📊 Tableau de Bord | http://localhost:5000/dashboard |
| 👤 Enrôlement | http://localhost:5000/enroll |
| ✔️ Vérification | http://localhost:5000/verify |
| 👥 Gestion Clients | http://localhost:5000/clients |

## 4️⃣ Premier Teste

### Test 1: Enrôler un client
1. Allez sur `/enroll`
2. Remplissez les infos:
   - Prénom: Jean
   - Nom: Dupont
   - Email: jean@example.com
   - CIN: FR123456
3. Cliquez "Créer le Compte"
4. Uploadez 2-3 signatures test
5. Cliquez "Terminer"

### Test 2: Vérifier une signature
1. Allez sur `/verify`
2. Sélectionnez le client créé
3. Uploadez une signature (même ou différente)
4. Consultez le résultat

### Test 3: Consulter les clients
1. Allez sur `/clients`
2. Consultez la liste
3. Cliquez sur un client pour les détails

## 5️⃣ Points Clés

✅ **Modèle IA**: Siamese Encoder ResNet50
✅ **Accuracy**: 91%+ AUC
✅ **Embedding**: 128 dimensions
✅ **Threshold**: 0.75 (configurable)
✅ **Temps Réponse**: ~1-2 secondes

## 6️⃣ Structure de Fichiers

```
signature_encoder.keras     ← Modèle IA (à avoir!)
verification_config.json    ← Config modèle
app.py                      ← Application Flask
config.py                   ← Configuration
requirements.txt            ← Dépendances Python

core/                       ← Logique métier
database/                   ← Gestion données
utils/                      ← Utilitaires
static/                     ← CSS/JS frontend
templates/                  ← Pages HTML
client_data/                ← Données clients (créé auto)
uploads/                    ← Fichiers temp (créé auto)
```

## 7️⃣ Troubleshooting

**Erreur: ModuleNotFoundError**
```bash
# Réinstaller les dépendances
pip install --upgrade -r requirements.txt
```

**Erreur: Port 5000 utilisé**
```bash
# Modifier dans app.py
app.run(port=5001)
```

**Pas de fichier signature_encoder.keras**
```bash
# Le modèle doit être fourni et être dans la racine
```

## 📞 Support

- Voir `README.md` pour la documentation complète
- Consulter les docstrings du code
- Vérifier les logs de l'application

---

**Bon démarrage! 🚀**
