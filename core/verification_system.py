"""Module core - Logique métier de l'application bancaire"""
import os
import sys
import uuid
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import warnings
warnings.filterwarnings('ignore')

from config import Config
from utils import ImagePreprocessor, SiameseModelHandler
from database import ClientDatabase


class SignatureVerificationSystem:
    """Système principal de vérification de signatures"""

    def __init__(self):
        try:
            self.config = Config()
            self.db = ClientDatabase(self.config.CLIENTS_DB)
            self.model = SiameseModelHandler(
                self.config.MODEL_PATH,
                self.config.CONFIG_PATH
            )
            self.preprocessor = ImagePreprocessor(tuple(self.config.IMG_SIZE))
            self._ensure_directories()
        except Exception as e:
            print(f"Erreur d'initialisation du système: {e}")
            raise

    def _ensure_directories(self):
        os.makedirs(self.config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(self.config.CLIENT_SIGNATURES_DIR, exist_ok=True)

    # ========== ENRÔLEMENT CLIENT ==========

    def enroll_client(self, first_name: str, last_name: str,
                      email: str, cin: str) -> Dict:
        try:
            if self.db.client_exists_by_cin(cin):
                return {
                    'success': False,
                    'message': 'Un client avec ce CIN existe déjà'
                }

            client = self.db.create_client(first_name, last_name, email, cin)
            client_dir = os.path.join(self.config.CLIENT_SIGNATURES_DIR, client['id'])
            os.makedirs(client_dir, exist_ok=True)

            return {
                'success': True,
                'message': f'Client {first_name} {last_name} enrôlé avec succès',
                'client_id': client['id'],
                'client': client
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erreur enrôlement: {str(e)}',
                'error': str(e)
            }

    def add_reference_signature(self, client_id: str, image_path: str) -> Dict:
        print(f"\n[DEBUG] add_reference_signature: client_id={client_id}")

        try:
            client = self.db.get_client(client_id)
            if not client:
                return {'success': False, 'message': 'Client non trouvé'}

            if len(client['signatures']) >= self.config.MAX_REF_SIGNATURES:
                return {
                    'success': False,
                    'message': f'Nombre max de signatures ({self.config.MAX_REF_SIGNATURES}) atteint'
                }

            # Prétraiter
            image = self.preprocessor.preprocess(image_path)
            if image is None:
                return {'success': False, 'message': 'Erreur traitement image'}

            # Embedding (déjà L2-normalisé par get_embedding)
            embedding = self.model.get_embedding(image)
            if embedding is None:
                return {'success': False, 'message': 'Erreur génération embedding'}

            sig_id = str(uuid.uuid4())[:8]
            embedding_list = embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding)

            success = self.db.add_signature(client_id, f"sig_{sig_id}.npy", embedding_list)
            if not success:
                return {'success': False, 'message': 'Erreur sauvegarde signature'}

            print(f"[DEBUG] Signature {sig_id} sauvegardée (dim={len(embedding_list)})")

            return {
                'success': True,
                'signature_id': sig_id,
                'message': 'Signature ajoutée',
                'embedding_dim': len(embedding_list)
            }
        except Exception as e:
            print(f"[ERROR] add_reference_signature: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'message': f'Erreur: {str(e)}'}

    # ========== VÉRIFICATION SIGNATURE ==========

    def verify_signature(self, client_id: str, test_image_path: str) -> Dict:
        try:
            # Récupérer client
            client = self.db.get_client(client_id)
            if not client:
                return {
                    'success': False,
                    'message': 'Client non trouvé',
                    'verdict': 'ERROR'
                }

            # Vérifier signatures de référence suffisantes
            valid_signatures = [s for s in client['signatures'] if s.get('embedding')]
            if len(valid_signatures) < self.config.MIN_REF_SIGNATURES:
                return {
                    'success': False,
                    'message': (
                        f'Minimum {self.config.MIN_REF_SIGNATURES} signatures de référence '
                        f'requises (actuellement {len(valid_signatures)})'
                    ),
                    'verdict': 'ERROR'
                }

            # Prétraiter image test
            test_image = self.preprocessor.preprocess(test_image_path)
            if test_image is None:
                return {
                    'success': False,
                    'message': 'Erreur traitement image test',
                    'verdict': 'ERROR'
                }

            # Embedding test (L2-normalisé)
            test_embedding = self.model.get_embedding(test_image)
            if test_embedding is None:
                return {
                    'success': False,
                    'message': 'Erreur génération embedding test',
                    'verdict': 'ERROR'
                }

            # ✅ Récupérer et convertir les embeddings de référence
            #    Ils sont stockés comme list[float] en base → convertir en np.float32
            ref_embeddings = np.array(
                [np.array(s['embedding'], dtype=np.float32) for s in valid_signatures],
                dtype=np.float32
            )

            print(f"[VERIFY] {len(ref_embeddings)} références, "
                  f"shapes: ref={ref_embeddings.shape}, test={test_embedding.shape}")

            # Vérifier via model_handler (utilise np.dot + template moyen)
            result = self.model.verify_signature(
                test_embedding,
                ref_embeddings,
                threshold=float(self.config.THRESHOLD)
            )

            # Enregistrer vérification en base
            self.db.record_verification(
                client_id,
                result['verdict'],
                float(result['score'])
            )

            # Sauvegarder image test (non bloquant)
            try:
                client_dir = os.path.join(self.config.CLIENT_SIGNATURES_DIR, client_id)
                os.makedirs(client_dir, exist_ok=True)
                test_id = datetime.now().strftime('%Y%m%d_%H%M%S')
                test_path = os.path.join(
                    client_dir, f'test_{test_id}_{result["verdict"]}.png'
                )
                self.preprocessor.save_processed_image(test_image, test_path)
            except Exception as save_err:
                print(f"[WARN] Sauvegarde image test échouée (non bloquant): {save_err}")

            return {
                'success': True,
                'client_id': client_id,
                'client_name': f'{client["first_name"]} {client["last_name"]}',
                'verdict': str(result['verdict']),
                'score': float(result['score']),
                'score_min': float(result.get('score_min', 0)),
                'score_max': float(result.get('score_max', 0)),
                'threshold': float(result['threshold']),
                'authenticated': bool(result.get('authenticated', False)),
                'num_comparisons': int(result['num_comparisons']),
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'message': f'Erreur vérification: {str(e)}',
                'error': str(e),
                'verdict': 'ERROR'
            }

    # ========== GESTION CLIENT ==========

    def get_client_info(self, client_id: str) -> Dict:
        client = self.db.get_client(client_id)
        if not client:
            return {'success': False, 'message': 'Client non trouvé'}

        valid_sigs = len([s for s in client['signatures'] if s.get('embedding')])

        return {
            'success': True,
            'client': {
                **client,
                'signatures_count': len(client['signatures']),
                'valid_signatures': valid_sigs,
                'verifications_count': client.get('verifications_count', 0),
                'template_embedding': client.get('template_embedding') is not None
            }
        }

    def list_clients(self) -> Dict:
        clients = self.db.get_all_clients()

        clients_list = []
        for client_id, client in clients.items():
            clients_list.append({
                'id': client_id,
                'name': f"{client['first_name']} {client['last_name']}",
                'email': client['email'],
                'cin': client['cin'],
                'signatures_count': len(client['signatures']),
                'verifications_count': client.get('verifications_count', 0),
                'status': client.get('status', 'active'),
                'created_at': client.get('created_at', '')
            })

        return {
            'success': True,
            'total': len(clients_list),
            'clients': clients_list
        }

    def delete_client(self, client_id: str) -> Dict:
        import shutil
        import time
        
        try:
            print(f"\n[DEBUG] delete_client: Début suppression client {client_id}")
            
            # Vérifier si le client existe
            client = self.db.get_client(client_id)
            if not client:
                print(f"[ERROR] Client {client_id} non trouvé")
                return {'success': False, 'message': 'Client non trouvé'}
            
            print(f"[DEBUG] Client trouvé: {client.get('name', 'N/A')}")
            
            # Essayer de supprimer le répertoire des signatures
            client_dir = os.path.join(self.config.CLIENT_SIGNATURES_DIR, client_id)
            print(f"[DEBUG] Tentative suppression répertoire: {client_dir}")
            
            if os.path.exists(client_dir):
                try:
                    # Attendre un peu pour libérer les fichiers
                    time.sleep(0.2)
                    # Forcer la suppression des permissions
                    import stat
                    for root, dirs, files in os.walk(client_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            os.chmod(file_path, stat.S_IWUSR | stat.S_IRUSR)
                        for dir in dirs:
                            dir_path = os.path.join(root, dir)
                            os.chmod(dir_path, stat.S_IWUSR | stat.S_IRUSR | stat.S_IXUSR)
                    # Maintenant supprimer
                    shutil.rmtree(client_dir)
                    print(f"[OK] Répertoire supprimé: {client_dir}")
                except Exception as dir_error:
                    print(f"[WARN] Impossible de supprimer répertoire (continuant...): {dir_error}")
                    # Continuer avec la suppression de la DB même si le répertoire ne peut pas être supprimé
            else:
                print(f"[DEBUG] Répertoire n'existe pas: {client_dir}")
            
            # Supprimer le client de la base de données
            print(f"[DEBUG] Suppression de la base de données...")
            db_result = self.db.delete_client(client_id)
            
            if db_result:
                print(f"[OK] Client {client_id} supprimé avec succès")
                return {'success': True, 'message': f'Client supprimé avec succès'}
            else:
                print(f"[ERROR] Échec suppression en base de données")
                return {'success': False, 'message': 'Erreur suppression base de données'}
                
        except Exception as e:
            import traceback
            print(f"[ERROR] delete_client exception: {e}")
            traceback.print_exc()
            return {'success': False, 'message': f'Erreur suppression: {str(e)}'}

    # ========== STATISTIQUES ==========

    def get_statistics(self) -> Dict:
        stats = self.db.get_statistics()
        return {
            'success': True,
            'statistics': {
                'total_clients': int(stats.get('total_clients', 0)),
                'active_clients': int(stats.get('active_clients', 0)),
                'total_signatures': int(stats.get('total_signatures', 0)),
                'total_verifications': int(stats.get('total_verifications', 0)),
                'system_status': (
                    'OPERATIONAL' if stats.get('total_clients', 0) > 0 else 'EMPTY'
                )
            }
        }