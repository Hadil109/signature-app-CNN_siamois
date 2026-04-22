import os
from datetime import timedelta

# Configuration générale
class Config:
    # Flask
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Modèle IA
    MODEL_PATH = 'signature_encoder.keras'
    CONFIG_PATH = 'verification_config.json'
    
    # Image processing
    IMG_SIZE = [224, 224]
    EMBEDDING_DIM = 128
    
    # Verification
    THRESHOLD = 0.76
    MIN_REF_SIGNATURES = 2
    MAX_REF_SIGNATURES = 5
    
    # Fichiers
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    
    # Base de données
    CLIENTS_DB = 'client_data/clients.json'
    CLIENT_SIGNATURES_DIR = 'client_data/signatures'
    
    # Sessions
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    DEBUG = True
    TESTING = True

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True

# Configuration par environnement
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
