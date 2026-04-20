"""Module de gestion de la base de données JSON"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import uuid

class ClientDatabase:
    """Gestionnaire de la base de données des clients"""
    
    def __init__(self, db_path='client_data/clients.json'):
        """
        Initialise la base de données
        
        Args:
            db_path: Chemin vers le fichier JSON clients
        """
        self.db_path = db_path
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Crée la base de données s'elle n'existe pas"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        if not os.path.exists(self.db_path):
            self._save_db({})
            print(f"✓ Base de données créée: {self.db_path}")
    
    def _load_db(self) -> Dict:
        """Charge la base de données"""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Erreur chargement DB: {e}")
            return {}
    
    def _save_db(self, data: Dict):
        """Sauvegarde la base de données"""
        try:
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur sauvegarde DB: {e}")
    
    def client_exists_by_cin(self, cin: str) -> bool:
        """Vérifie si un client avec ce CIN existe déjà"""
        db = self._load_db()
        for client_id, client in db.items():
            if client.get('cin') == cin:
                return True
        return False
    
    def create_client(self, first_name: str, last_name: str, 
                     email: str, cin: str) -> Dict:
        """
        Crée un nouveau client
        
        Args:
            first_name: Prénom
            last_name: Nom de famille
            email: Email
            cin: Numéro d'identification (CIN/Passport)
            
        Returns:
            Dict avec informations client
        """
        db = self._load_db()
        
        # Générer ID unique
        client_id = str(uuid.uuid4())[:8]
        
        client = {
            'id': client_id,
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'cin': cin,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'status': 'active',
            'signatures': [],
            'template_embedding': None,
            'verifications_count': 0,
            'authentications_count': 0,
            'rejections_count': 0
        }
        
        db[client_id] = client
        self._save_db(db)
        
        return client
    
    def get_client(self, client_id: str) -> Optional[Dict]:
        """Récupère un client par ID"""
        db = self._load_db()
        return db.get(client_id)
    
    def get_all_clients(self) -> Dict:
        """Retourne tous les clients"""
        return self._load_db()
    
    def update_client(self, client_id: str, **kwargs) -> bool:
        """
        Met à jour un client
        
        Args:
            client_id: ID du client
            **kwargs: Champs à mettre à jour
            
        Returns:
            True si succès
        """
        db = self._load_db()
        
        if client_id not in db:
            return False
        
        # Mettre à jour
        for key, value in kwargs.items():
            if key in db[client_id] and key not in ['id', 'created_at']:
                db[client_id][key] = value
        
        db[client_id]['updated_at'] = datetime.now().isoformat()
        self._save_db(db)
        return True
    
    def add_signature(self, client_id: str, signature_file: str,
                     embedding: List[float] = None) -> bool:
        """
        Ajoute une signature de référence
        
        Args:
            client_id: ID du client
            signature_file: Chemin du fichier image
            embedding: Vecteur embedding
            
        Returns:
            True si succès
        """
        db = self._load_db()
        
        if client_id not in db:
            return False
        
        sig_record = {
            'id': str(uuid.uuid4())[:8],
            'file': signature_file,
            'embedding': embedding,
            'added_at': datetime.now().isoformat()
        }
        
        db[client_id]['signatures'].append(sig_record)
        db[client_id]['updated_at'] = datetime.now().isoformat()
        self._save_db(db)
        
        return True
    
    def remove_signature(self, client_id: str, sig_id: str) -> bool:
        """Supprime une signature"""
        db = self._load_db()
        
        if client_id not in db:
            return False
        
        db[client_id]['signatures'] = [
            s for s in db[client_id]['signatures'] if s['id'] != sig_id
        ]
        db[client_id]['updated_at'] = datetime.now().isoformat()
        self._save_db(db)
        
        return True
    
    def get_signatures(self, client_id: str) -> List[Dict]:
        """Retourne les signatures d'un client"""
        client = self.get_client(client_id)
        return client['signatures'] if client else []
    
    def update_template(self, client_id: str, template_embedding: List[float]) -> bool:
        """Met à jour le template embedding"""
        return self.update_client(
            client_id,
            template_embedding=template_embedding
        )
    
    def record_verification(self, client_id: str, verdict: str, score: float) -> bool:
        """Enregistre une vérification"""
        db = self._load_db()
        
        if client_id not in db:
            return False
        
        db[client_id]['verifications_count'] += 1
        
        if verdict == 'AUTHENTIQUE':
            db[client_id]['authentications_count'] += 1
        else:
            db[client_id]['rejections_count'] += 1
        
        self._save_db(db)
        return True
    
    def delete_client(self, client_id: str) -> bool:
        """Supprime complètement un client"""
        db = self._load_db()
        
        if client_id in db:
            del db[client_id]
            self._save_db(db)
            return True
        
        return False
    
    def get_statistics(self) -> Dict:
        """Retourne les statistiques globales"""
        db = self._load_db()
        
        total_clients = len(db)
        total_signatures = sum(len(c['signatures']) for c in db.values())
        total_verifications = sum(c['verifications_count'] for c in db.values())
        
        return {
            'total_clients': total_clients,
            'total_signatures': total_signatures,
            'total_verifications': total_verifications,
            'active_clients': sum(1 for c in db.values() if c['status'] == 'active')
        }
