# signature verification app : CNN siamois + resnet 
#Téléchargement du modéle deep learning est disponible ici : 
     https://drive.google.com/drive/folders/1tN8JMk2e8mStA7vPA0yB72w1YoXYObPw?usp=sharing
# 🏦 SecureSign - Application Bancaire de Vérification de Signatures

Application complète de vérification automatique de signatures manuscrites utilisant un modèle Siamese Encoder (ResNet50) pour la sécurité bancaire.

## 📋 Table des Matières

- [Caractéristiques](#caractéristiques)
- [Architecture](#architecture)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [API Documentation](#api-documentation)
- [Structure du Projet](#structure-du-projet)

## ✨ Caractéristiques

- ✅ **Enrôlement Client** - Créez facilement de nouveaux comptes clients
- ✅ **Gestion de Signatures** - Ajoutez et gérez les signatures de référence
- ✅ **Vérification IA** - Vérifiez l'authenticité des signatures en temps réel
- ✅ **Dashboard Professionnel** - Interface élégante et intuitive
- ✅ **API REST** - Endpoints complets pour l'intégration
- ✅ **Base de Données JSON** - Gestion simple et légère des clients
- ✅ **Modèle Siamese** - Précision 91%+ avec embedding 128D

## 🏗️ Architecture

### Backend
- **Framework**: Flask
- **IA/ML**: TensorFlow/Keras (Modèle Siamese)
- **BD**: JSON (client_data/clients.json)
- **Traitement Images**: OpenCV, NumPy

### Frontend
- **Technologies**: HTML5, CSS3, Vanilla JavaScript
- **Design**: Responsive et professionnel
- **Interactions**: Drag & Drop, Real-time Updates

### Modèle IA
- **Type**: Siamese Encoder
- **Backbone**: ResNet50 (pré-entraîné ImageNet)
- **Embedding**: 128 dimensions
- **Comparaison**: Similarité cosinus
- **Seuil**: 0.75 (configurable)

## 📦 Installation

### Prérequis
- Python 3.8+
- pip ou conda
- Modèle `signature_encoder.keras` (inclus)

### Étapes

1. **Cloner/Copier le projet**
```bash
cd sig_app
```

2. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

3. **Lancer l'application**
```bash
python app.py
```

4. **Accéder**
- URL: http://localhost:5000
- Dashboard: http://localhost:5000/dashboard

## 🚀 Utilisation

### 1. Enrôlement d'un Client
1. Allez sur `/enroll`
2. Remplissez les informations du client
3. Cliquez "Créer le Compte"
4. Téléchargez 2 à 5 signatures de référence
5. Cliquez "Terminer l'Enrôlement"

### 2. Vérification de Signature
1. Allez sur `/verify`
2. Sélectionnez le client
3. Téléchargez la signature à tester
4. Cliquez "Vérifier"
5. Consultez le verdict et le score

### 3. Gestion des Clients
1. Allez sur `/clients`
2. Consultez la liste des clients
3. Cliquez sur un client pour voir les détails
4. Supprimez si nécessaire

## 📡 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints Clients

#### Créer un client
```bash
POST /api/clients
Content-Type: application/json

{
  "first_name": "Jean",
  "last_name": "Dupont",
  "email": "jean@example.com",
  "cin": "FR123456"
}
```

**Réponse**:
```json
{
  "success": true,
  "client_id": "a1b2c3d4",
  "client": { ... }
}
```

#### Lister tous les clients
```bash
GET /api/clients
```

#### Récupérer un client
```bash
GET /api/clients/{client_id}
```

#### Supprimer un client
```bash
DELETE /api/clients/{client_id}
```

### Endpoints Signatures

#### Ajouter une signature
```bash
POST /api/clients/{client_id}/signatures
Content-Type: multipart/form-data

signature: <fichier image>
```

### Endpoints Vérification

#### Vérifier une signature
```bash
POST /api/verify
Content-Type: multipart/form-data

client_id: a1b2c3d4
signature: <fichier image>
```

**Réponse**:
```json
{
  "success": true,
  "verdict": "AUTHENTIQUE",
  "score": 0.8956,
  "threshold": 0.75,
  "authenticated": true,
  "num_comparisons": 3
}
```

### Endpoints Statistiques

#### Récupérer les stats
```bash
GET /api/statistics
```

**Réponse**:
```json
{
  "success": true,
  "statistics": {
    "total_clients": 5,
    "active_clients": 5,
    "total_signatures": 15,
    "total_verifications": 42
  }
}
```

## 📁 Structure du Projet

```
sig_app/
├── app.py                          # Application Flask principale
├── config.py                       # Configuration
├── requirements.txt                # Dépendances
├── signature_encoder.keras         # Modèle IA (Siamese)
├── verification_config.json        # Config du modèle
│
├── core/                           # Logique métier
│   ├── __init__.py
│   └── verification_system.py      # Système de vérification
│
├── database/                       # Gestion BD
│   ├── __init__.py
│   └── client_db.py                # Gestion JSON clients
│
├── utils/                          # Utilitaires
│   ├── __init__.py
│   ├── image_processor.py          # Prétraitement images
│   └── model_handler.py            # Gestion du modèle
│
├── client_data/                    # Données clients
│   ├── clients.json                # BD clients
│   └── signatures/                 # Dossier signatures
│
├── static/                         # Assets frontend
│   ├── css/
│   │   └── style.css               # Styles
│   └── js/
│       ├── main.js                 # JS global
│       ├── dashboard.js            # Page dashboard
│       ├── enroll.js               # Page enrôlement
│       ├── verify.js               # Page vérification
│       └── clients.js              # Gestion clients
│
├── templates/                      # Pages HTML
│   ├── index.html                  # Accueil
│   ├── dashboard.html              # Tableau de bord
│   ├── enroll.html                 # Enrôlement
│   ├── verify.html                 # Vérification
│   └── clients.html                # Gestion clients
│
└── uploads/                        # Fichiers temporaires
```

## 🔧 Configuration

Éditer `config.py` pour personnaliser:

```python
THRESHOLD = 0.75              # Seuil de vérification
IMG_SIZE = [224, 224]         # Taille images
EMBEDDING_DIM = 128           # Dimension embedding
MIN_REF_SIGNATURES = 2        # Min signatures
MAX_REF_SIGNATURES = 5        # Max signatures
MAX_FILE_SIZE = 5 * 1024 * 1024  # Max 5MB
```

## 📊 Format de la Base de Données

```json
{
  "client_id_1": {
    "id": "client_id_1",
    "first_name": "Jean",
    "last_name": "Dupont",
    "email": "jean@example.com",
    "cin": "FR123456",
    "created_at": "2026-04-18T10:30:00",
    "status": "active",
    "signatures": [
      {
        "id": "sig_id_1",
        "file": "client_data/signatures/client_id_1/ref_20260418_103000.png",
        "embedding": [0.123, -0.456, ...],
        "added_at": "2026-04-18T10:30:00"
      }
    ],
    "template_embedding": [0.234, -0.567, ...],
    "verifications_count": 10,
    "authentications_count": 9,
    "rejections_count": 1
  }
}
```

## 🎯 Modèle Siamese Encoder

### Architecture
```
Input: Image 224x224x3
  ↓
ResNet50 (pre-trained ImageNet)
  ↓
GlobalAveragePooling2D
  ↓
Dense(256) + BatchNorm
  ↓
L2 Normalization
  ↓
Output: Embedding 128D
```

### Comparaison
```
Similarité = cosinus(embedding1, embedding2)
Score ∈ [0, 1]
Verdict = Score ≥ Threshold ? AUTHENTIQUE : FORGÉE
```

## 🔐 Sécurité

- ✅ Validation des fichiers
- ✅ Limitation de taille
- ✅ Formats autorisés
- ✅ Gestion des erreurs
- ✅ Anonymisation des IDs
- ✅ Logs des vérifications

## 📈 Performance

- **Temps d'enrôlement**: ~2-3 secondes par signature
- **Temps de vérification**: ~1-2 secondes
- **Précision**: 91%+ AUC
- **Scalabilité**: Supporte 1000+ clients

## 🐛 Dépannage

### Erreur: "Modèle non trouvé"
```bash
# Vérifier que signature_encoder.keras existe
ls signature_encoder.keras
```

### Erreur: "Port 5000 déjà utilisé"
```bash
# Changer le port dans app.py
app.run(port=5001)
```

### Images non traitées
```bash
# Vérifier les formats supportés: PNG, JPG, GIF, BMP
# Max 5MB
```

## 📞 Support

Pour plus d'informations:
- Documentation technique: Voir docstrings du code
- Configuration: Voir `config.py`
- API: Voir docstrings dans `app.py`

## 📝 License

Projet bancaire - 2026

---

**Made with ❤️ using TensorFlow, Flask, and Modern Web Technologies**
