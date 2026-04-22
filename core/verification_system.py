"""
core/verification_system.py — VERSION CORRIGÉE COMPLÈTE

Corrections :
  1. Import depuis les bons modules (image_processor / model_handler)
     avec fallback automatique selon le nom de fichier présent
  2. Seuil lu depuis verification_config.json (priorité sur config.py)
  3. list_clients() expose first_name / last_name séparément
  4. get_client_info() expose first_name / last_name pour le frontend
  5. Pipeline verify_signature() robuste avec logs détaillés
"""

import os
import sys
import uuid
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import warnings
warnings.filterwarnings('ignore')

from config import Config
from database import ClientDatabase

# ============================================================
# IMPORT FLEXIBLE DES UTILITAIRES
# Supporte les deux conventions de nommage courantes :
#   • utils.py          (ImagePreprocessor + SiameseModelHandler dans un seul fichier)
#   • image_processor.py + model_handler.py  (deux fichiers séparés)
# ============================================================
try:
    from utils import ImagePreprocessor, SiameseModelHandler
    print("[CORE] Modules chargés depuis utils.py")
except ImportError:
    try:
        from image_processor import ImagePreprocessor
        from model_handler   import SiameseModelHandler
        print("[CORE] Modules chargés depuis image_processor.py + model_handler.py")
    except ImportError as e:
        print(f"[CORE][FATAL] Impossible de charger ImagePreprocessor / SiameseModelHandler : {e}")
        raise


class SignatureVerificationSystem:
    """
    Système principal de vérification de signatures bancaires.

    Flux complet :
      Enrôlement  : image → preprocess → embedding → stockage JSON
      Vérification: image → preprocess → embedding → dot(template, query) → décision
    """

    def __init__(self):
        try:
            self.config = Config()
            self.db     = ClientDatabase(self.config.CLIENTS_DB)

            self.model = SiameseModelHandler(
                self.config.MODEL_PATH,
                self.config.CONFIG_PATH          # verification_config.json
            )
            self.preprocessor = ImagePreprocessor(tuple(self.config.IMG_SIZE))

            # ✅ Seuil depuis le JSON (priorité) — sinon fallback config.py
            self.threshold = self._load_threshold()

            self._ensure_directories()

            print(f"[CORE] Système initialisé — seuil actif : {self.threshold:.4f}")

        except Exception as e:
            print(f"[CORE][FATAL] Erreur d'initialisation : {e}")
            import traceback; traceback.print_exc()
            raise

    # ----------------------------------------------------------
    # SEUIL : priorité au JSON entraînement
    # ----------------------------------------------------------
    def _load_threshold(self) -> float:
        """
        Lit le seuil depuis verification_config.json si disponible,
        sinon utilise Config.THRESHOLD.
        Le JSON est la source de vérité car il est calculé à l'entraînement
        via le point EER sur les données de validation.
        """
        try:
            import json
            config_path = getattr(self.config, 'CONFIG_PATH', 'verification_config.json')
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                thr = float(cfg.get('threshold', self.config.THRESHOLD))
                print(f"[CORE] Seuil lu depuis {config_path} : {thr:.4f}")
                return thr
        except Exception as e:
            print(f"[CORE][WARN] Lecture config JSON échouée ({e}), fallback config.py")
        return float(self.config.THRESHOLD)

    def _ensure_directories(self):
        os.makedirs(self.config.UPLOAD_FOLDER,          exist_ok=True)
        os.makedirs(self.config.CLIENT_SIGNATURES_DIR,  exist_ok=True)

    # ==========================================================
    # ENRÔLEMENT CLIENT
    # ==========================================================

    def enroll_client(self, first_name: str, last_name: str,
                      email: str, cin: str) -> Dict:
        try:
            if self.db.client_exists_by_cin(cin):
                return {
                    'success': False,
                    'message': 'Un client avec ce CIN existe déjà'
                }

            client = self.db.create_client(first_name, last_name, email, cin)
            client_dir = os.path.join(
                self.config.CLIENT_SIGNATURES_DIR, client['id']
            )
            os.makedirs(client_dir, exist_ok=True)

            return {
                'success':   True,
                'message':   f'Client {first_name} {last_name} enrôlé avec succès',
                'client_id': client['id'],
                'client':    client
            }

        except Exception as e:
            print(f"[CORE][ERROR] enroll_client : {e}")
            return {
                'success': False,
                'message': f'Erreur enrôlement : {str(e)}'
            }

    # ----------------------------------------------------------
    def add_reference_signature(self, client_id: str, image_path: str) -> Dict:
        print(f"\n[CORE] add_reference_signature : client={client_id}")

        try:
            client = self.db.get_client(client_id)
            if not client:
                return {'success': False, 'message': 'Client non trouvé'}

            if len(client['signatures']) >= self.config.MAX_REF_SIGNATURES:
                return {
                    'success': False,
                    'message': (
                        f'Maximum {self.config.MAX_REF_SIGNATURES} signatures atteint'
                    )
                }

            # 1. Prétraitement (identique à preprocess_signature du script)
            image = self.preprocessor.preprocess(image_path)
            if image is None:
                return {'success': False, 'message': 'Erreur traitement image'}

            # 2. Embedding L2-normalisé
            embedding = self.model.get_embedding(image)
            if embedding is None:
                return {'success': False, 'message': 'Erreur génération embedding'}

            sig_id         = str(uuid.uuid4())[:8]
            embedding_list = embedding.tolist()

            # 3. Stockage en base (embedding comme list[float])
            success = self.db.add_signature(
                client_id, f"sig_{sig_id}.npy", embedding_list
            )
            if not success:
                return {'success': False, 'message': 'Erreur sauvegarde signature'}

            print(
                f"[CORE] Signature {sig_id} ajoutée "
                f"(dim={len(embedding_list)}, norme≈{float(np.linalg.norm(embedding)):.4f})"
            )

            return {
                'success':       True,
                'signature_id':  sig_id,
                'message':       'Signature de référence ajoutée',
                'embedding_dim': len(embedding_list)
            }

        except Exception as e:
            print(f"[CORE][ERROR] add_reference_signature : {e}")
            import traceback; traceback.print_exc()
            return {'success': False, 'message': f'Erreur : {str(e)}'}

    # ==========================================================
    # VÉRIFICATION SIGNATURE
    # ==========================================================

    def verify_signature(self, client_id: str, test_image_path: str) -> Dict:
        """
        Vérifie une signature.

        Pipeline (identique à SignatureVerifier.verify() du script d'entraînement) :
          1. Prétraitement de l'image test
          2. Calcul de l'embedding test (L2-normalisé)
          3. Récupération des embeddings de référence depuis la base
          4. template = safe_l2_normalize(mean(ref_embeddings))
          5. score    = np.dot(template, test_embedding)
          6. décision = (score >= threshold)

        Retourne un dict avec les champs attendus par app.py :
          success, client_id, client_name, verdict,
          authenticated, score, threshold, num_comparisons,
          score_min, score_max, scores_detail, timestamp
        """
        try:
            # --- Client ---
            client = self.db.get_client(client_id)
            if not client:
                return {
                    'success': False,
                    'message': 'Client non trouvé',
                    'verdict': 'ERROR'
                }

            # --- Signatures de référence valides ---
            valid_signatures = [
                s for s in client.get('signatures', [])
                if s.get('embedding') and len(s['embedding']) > 0
            ]

            if len(valid_signatures) < self.config.MIN_REF_SIGNATURES:
                return {
                    'success': False,
                    'message': (
                        f'Minimum {self.config.MIN_REF_SIGNATURES} signatures requises '
                        f'(actuellement {len(valid_signatures)})'
                    ),
                    'verdict': 'ERROR'
                }

            # --- Prétraitement image test ---
            test_image = self.preprocessor.preprocess(test_image_path)
            if test_image is None:
                return {
                    'success': False,
                    'message': 'Erreur traitement image test',
                    'verdict': 'ERROR'
                }

            # --- Embedding test ---
            test_embedding = self.model.get_embedding(test_image)
            if test_embedding is None:
                return {
                    'success': False,
                    'message': 'Erreur génération embedding test',
                    'verdict': 'ERROR'
                }

            # --- Embeddings de référence : list[float] → np.array float32 ---
            ref_embeddings = np.array(
                [np.array(s['embedding'], dtype=np.float32) for s in valid_signatures],
                dtype=np.float32
            )

            print(
                f"[CORE] Vérification — {len(ref_embeddings)} référence(s) | "
                f"ref_shape={ref_embeddings.shape} | "
                f"test_shape={test_embedding.shape} | "
                f"seuil={self.threshold:.4f}"
            )

            # --- Appel model_handler (dot product + template moyen) ---
            result = self.model.verify_signature(
                test_embedding,
                ref_embeddings,
                threshold=self.threshold
            )

            # --- Enregistrement en base ---
            try:
                self.db.record_verification(
                    client_id,
                    result['verdict'],
                    float(result['score'])
                )
            except Exception as db_err:
                print(f"[CORE][WARN] record_verification échoué (non bloquant) : {db_err}")

            # --- Sauvegarde image test (non bloquant) ---
            try:
                client_dir = os.path.join(
                    self.config.CLIENT_SIGNATURES_DIR, client_id
                )
                os.makedirs(client_dir, exist_ok=True)
                ts        = datetime.now().strftime('%Y%m%d_%H%M%S')
                verdict_s = 'OK' if result['authenticated'] else 'REJECT'
                test_save = os.path.join(client_dir, f'test_{ts}_{verdict_s}.png')
                self.preprocessor.save_processed_image(test_image, test_save)
            except Exception as save_err:
                print(f"[CORE][WARN] Sauvegarde image test échouée : {save_err}")

            return {
                'success':         True,
                'client_id':       client_id,
                'client_name':     f'{client.get("first_name","")} {client.get("last_name","")}',
                'verdict':         str(result['verdict']),
                'authenticated':   bool(result['authenticated']),
                'score':           float(result['score']),
                'score_min':       float(result.get('score_min', 0.0)),
                'score_max':       float(result.get('score_max', 0.0)),
                'threshold':       float(result['threshold']),
                'num_comparisons': int(result['num_comparisons']),
                'scores_detail':   result.get('scores_detail', []),
                'timestamp':       datetime.now().isoformat()
            }

        except Exception as e:
            print(f"[CORE][ERROR] verify_signature : {e}")
            import traceback; traceback.print_exc()
            return {
                'success': False,
                'message': f'Erreur vérification : {str(e)}',
                'verdict': 'ERROR'
            }

    # ==========================================================
    # GESTION CLIENT
    # ==========================================================

    def get_client_info(self, client_id: str) -> Dict:
        client = self.db.get_client(client_id)
        if not client:
            return {'success': False, 'message': 'Client non trouvé'}

        valid_sigs = len([
            s for s in client.get('signatures', []) if s.get('embedding')
        ])

        return {
            'success': True,
            'client': {
                'id':                   client_id,
                'first_name':           client.get('first_name', ''),
                'last_name':            client.get('last_name', ''),
                'name':                 f'{client.get("first_name","")} {client.get("last_name","")}',
                'email':                client.get('email', ''),
                'cin':                  client.get('cin', ''),
                'signatures':           client.get('signatures', []),
                'signatures_count':     len(client.get('signatures', [])),
                'valid_signatures':     valid_sigs,
                'verifications_count':  client.get('verifications_count', 0),
                'status':               client.get('status', 'active'),
                'created_at':           client.get('created_at', ''),
                'template_embedding':   client.get('template_embedding') is not None
            }
        }

    # ----------------------------------------------------------
    def list_clients(self) -> Dict:
        """
        Retourne la liste de tous les clients.
        Expose first_name et last_name séparément pour la compatibilité
        avec verify.js (option.dataset.name) et enroll.js.
        """
        clients = self.db.get_all_clients()

        clients_list = []
        for client_id, client in clients.items():
            first = client.get('first_name', '')
            last  = client.get('last_name', '')
            sigs  = client.get('signatures', [])

            clients_list.append({
                'id':                   client_id,
                'first_name':           first,
                'last_name':            last,
                'name':                 f'{first} {last}',
                'email':                client.get('email', ''),
                'cin':                  client.get('cin', ''),
                'signatures_count':     len(sigs),
                'verifications_count':  client.get('verifications_count', 0),
                'status':               client.get('status', 'active'),
                'created_at':           client.get('created_at', '')
            })

        # Tri par date de création décroissante (les plus récents en premier)
        clients_list.sort(
            key=lambda c: c.get('created_at', ''),
            reverse=True
        )

        return {
            'success': True,
            'total':   len(clients_list),
            'clients': clients_list
        }

    # ----------------------------------------------------------
    def delete_client(self, client_id: str) -> Dict:
        import shutil
        import time
        import stat

        try:
            client = self.db.get_client(client_id)
            if not client:
                return {'success': False, 'message': 'Client non trouvé'}

            # Supprimer le répertoire des signatures
            client_dir = os.path.join(
                self.config.CLIENT_SIGNATURES_DIR, client_id
            )
            if os.path.exists(client_dir):
                try:
                    time.sleep(0.1)
                    # Forcer les permissions avant suppression (Windows)
                    for root, dirs, files in os.walk(client_dir):
                        for f in files:
                            os.chmod(
                                os.path.join(root, f),
                                stat.S_IWUSR | stat.S_IRUSR
                            )
                    shutil.rmtree(client_dir)
                    print(f"[CORE] Répertoire supprimé : {client_dir}")
                except Exception as dir_err:
                    print(f"[CORE][WARN] Répertoire non supprimé (non bloquant) : {dir_err}")

            # Supprimer en base
            if self.db.delete_client(client_id):
                return {'success': True, 'message': 'Client supprimé avec succès'}
            else:
                return {'success': False, 'message': 'Erreur suppression base de données'}

        except Exception as e:
            print(f"[CORE][ERROR] delete_client : {e}")
            import traceback; traceback.print_exc()
            return {'success': False, 'message': f'Erreur suppression : {str(e)}'}

    # ==========================================================
    # STATISTIQUES
    # ==========================================================

    def get_statistics(self) -> Dict:
        try:
            stats = self.db.get_statistics()
            return {
                'success': True,
                'statistics': {
                    'total_clients':       int(stats.get('total_clients', 0)),
                    'active_clients':      int(stats.get('active_clients', 0)),
                    'total_signatures':    int(stats.get('total_signatures', 0)),
                    'total_verifications': int(stats.get('total_verifications', 0)),
                    'system_threshold':    round(self.threshold, 4),
                    'system_status': (
                        'OPERATIONAL' if stats.get('total_clients', 0) > 0 else 'EMPTY'
                    )
                }
            }
        except Exception as e:
            print(f"[CORE][ERROR] get_statistics : {e}")
            return {
                'success': True,
                'statistics': {
                    'total_clients': 0, 'active_clients': 0,
                    'total_signatures': 0, 'total_verifications': 0,
                    'system_threshold': round(self.threshold, 4),
                    'system_status': 'EMPTY'
                }
            }

    # ==========================================================
    # SUPPRESSION SIGNATURE INDIVIDUELLE
    # ==========================================================

    def delete_reference_signature(self, client_id: str, signature_id: str) -> Dict:
        """Supprime une signature de référence spécifique."""
        try:
            client = self.db.get_client(client_id)
            if not client:
                return {'success': False, 'message': 'Client non trouvé'}

            # Recherche par ID (stocké comme 8 premiers caractères UUID)
            sigs = client.get('signatures', [])
            match = next(
                (s for s in sigs if signature_id in str(s.get('filename', ''))),
                None
            )
            if not match:
                return {'success': False, 'message': 'Signature introuvable'}

            success = self.db.remove_signature(client_id, match['filename'])
            if success:
                return {'success': True, 'message': 'Signature supprimée'}
            else:
                return {'success': False, 'message': 'Erreur suppression signature'}

        except Exception as e:
            print(f"[CORE][ERROR] delete_reference_signature : {e}")
            return {'success': False, 'message': f'Erreur : {str(e)}'}