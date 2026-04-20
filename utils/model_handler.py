"""Module de gestion du modèle Siamese"""
import os
import io
import json
import logging
import warnings
from contextlib import redirect_stdout, redirect_stderr

import numpy as np

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_FORCE_GPU_ALLOW_GROWTH"] = "true"

import tensorflow as tf
tf.get_logger().setLevel("FATAL")

# Utiliser keras directement pour éviter les problèmes tf.keras → keras.api
import keras

# ============================================================
# COUCHE PERSONNALISÉE L2
# ============================================================
class L2Normalization(keras.layers.Layer):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def call(self, inputs):
        return tf.math.l2_normalize(inputs, axis=-1)

    def get_config(self):
        return super().get_config()


# ============================================================
# UTILITAIRE : normalisation L2 sûre (identique à l'entraînement)
# ============================================================
def safe_l2_normalize(x, eps=1e-8):
    """Normalisation L2 — identique à safe_l2_normalize du script d'entraînement."""
    norm = np.linalg.norm(x)
    return x / (norm + eps)


class SiameseModelHandler:
    """Gestionnaire du modèle Siamese Encoder ResNet50"""

    def __init__(self, model_path, config_path=None):
        self.model_path = model_path
        self.model = None
        self.model_loaded = False
        self.config = self._load_config(config_path) if config_path else self._default_config()

        print(f"  [OK] Model handler initialized (lazy loading)")
        print(f"       - Model path: {os.path.basename(model_path)}")
        print(f"       - Embedding dim: {self.config.get('embedding_dim', 128)}")
        print(f"       - Threshold: {self.config.get('threshold', 0.75):.4f}")

    # ----------------------------------------------------------
    # CONFIG
    # ----------------------------------------------------------
    def _default_config(self):
        return {
            'threshold': 0.74,
            'embedding_dim': 128,
            'img_size': [224, 224],
            'auc': 0.91
        }

    def _load_config(self, config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return self._default_config()

    # ----------------------------------------------------------
    # CHARGEMENT MODÈLE (lazy)
    # ----------------------------------------------------------
    def _ensure_model_loaded(self):
        if self.model_loaded:
            return
        print("  [*] Loading model on first use...")
        self._load_model()
        self.model_loaded = True

    def _load_model(self):
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Modèle non trouvé: {self.model_path}")

        custom_objects = {
            'L2Normalization': L2Normalization,
            'l2_norm': L2Normalization
        }

        logging.disable(logging.CRITICAL)
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.model = keras.models.load_model(
                    self.model_path,
                    custom_objects=custom_objects,
                    compile=False
                )
        finally:
            logging.disable(logging.NOTSET)

        print(f"  [OK] Model loaded: {os.path.basename(self.model_path)}")

    # ----------------------------------------------------------
    # EMBEDDING
    # ----------------------------------------------------------
    def get_embedding(self, image):
        """
        Génère l'embedding d'une image prétraitée.
        Retourne un vecteur numpy 1-D déjà L2-normalisé (comme à l'entraînement).
        """
        self._ensure_model_loaded()
        try:
            if len(image.shape) == 3:
                image = np.expand_dims(image, axis=0)

            embedding = self.model.predict(image, verbose=0)

            if isinstance(embedding, list):
                embedding = embedding[-1]

            emb = embedding[0]  # shape (128,)

            # ✅ Re-normaliser explicitement — le modèle sort déjà des vecteurs
            #    normalisés via L2Normalization, mais on sécurise ici pour être
            #    certain que np.dot == cosine similarity.
            emb = safe_l2_normalize(emb)
            return emb

        except Exception as e:
            print(f"[ERROR] get_embedding: {e}")
            return None

    def get_batch_embeddings(self, images):
        """Génère les embeddings pour un lot d'images."""
        self._ensure_model_loaded()
        try:
            embeddings = self.model.predict(images, verbose=0)
            if isinstance(embeddings, list):
                embeddings = embeddings[-1]
            # Normaliser chaque vecteur
            return np.array([safe_l2_normalize(e) for e in embeddings])
        except Exception as e:
            print(f"[ERROR] get_batch_embeddings: {e}")
            return None

    # ----------------------------------------------------------
    # SIMILARITÉ  ← CORRECTION PRINCIPALE
    # ----------------------------------------------------------
    def compute_similarity(self, embedding1, embedding2):
        """
        Calcule la similarité entre deux embeddings via np.dot.

        Le modèle a été entraîné avec la métrique :
            score = np.dot(ref_emb, query_emb)
        (vecteurs L2-normalisés → dot product == cosine similarity)

        ⚠️  Ne PAS utiliser sklearn.cosine_similarity ici :
            sklearn normalise en interne et peut donner des valeurs
            légèrement différentes à cause des arrondis float32/float64,
            ce qui déplace le score sous le seuil appris (0.7543).
        """
        try:
            e1 = safe_l2_normalize(np.array(embedding1, dtype=np.float32).flatten())
            e2 = safe_l2_normalize(np.array(embedding2, dtype=np.float32).flatten())
            return float(np.dot(e1, e2))
        except Exception as e:
            print(f"[ERROR] compute_similarity: {e}")
            return None

    # ----------------------------------------------------------
    # VÉRIFICATION
    # ----------------------------------------------------------
    def verify_signature(self, test_embedding, ref_embeddings, threshold=None):
        """
        Vérifie une signature en comparant avec les références.

        Stratégie identique à SignatureVerifier.verify() du script
        d'entraînement :
            1. Calculer l'embedding moyen des références (template)
            2. Re-normaliser le template
            3. Score = np.dot(template, test_embedding)
            4. Décision : score >= threshold → AUTHENTIQUE

        Args:
            test_embedding  : vecteur numpy 1-D (128,)
            ref_embeddings  : array (N, 128) ou liste de vecteurs
            threshold       : seuil (utilise celui du config si None)

        Returns:
            Dict avec verdict, score, détails
        """
        if threshold is None:
            threshold = float(self.config.get('threshold', 0.74))

        try:
            # --- Préparer les embeddings de référence ---
            ref_array = np.array(ref_embeddings, dtype=np.float32)
            if ref_array.ndim == 1:
                ref_array = ref_array.reshape(1, -1)

            # Normaliser chaque référence
            ref_array = np.array([
                safe_l2_normalize(r) for r in ref_array
            ], dtype=np.float32)

            # --- Template = moyenne re-normalisée (identique à l'entraînement) ---
            template = safe_l2_normalize(np.mean(ref_array, axis=0))

            # --- Test embedding ---
            test_emb = safe_l2_normalize(
                np.array(test_embedding, dtype=np.float32).flatten()
            )

            # --- Score principal : dot product sur template ---
            score_template = float(np.dot(template, test_emb))

            # --- Scores individuels pour les détails ---
            scores_individual = []
            for ref_emb in ref_array:
                s = float(np.dot(ref_emb, test_emb))
                scores_individual.append(round(s, 4))

            score_min = float(min(scores_individual))
            score_max = float(max(scores_individual))

            # --- Décision ---
            authenticated = score_template >= threshold
            verdict = 'AUTHENTIQUE' if authenticated else 'FORGÉE'

            print(f"[VERIFY] template_score={score_template:.4f} | "
                  f"threshold={threshold:.4f} | verdict={verdict}")
            print(f"[VERIFY] individual_scores={scores_individual}")

            return {
                'verdict': verdict,
                'score': round(score_template, 4),
                'score_min': round(score_min, 4),
                'score_max': round(score_max, 4),
                'threshold': round(threshold, 4),
                'scores_detail': scores_individual,
                'num_comparisons': len(scores_individual),
                'authenticated': bool(authenticated),   # bool Python natif
            }

        except Exception as e:
            print(f"[ERROR] verify_signature: {e}")
            import traceback
            traceback.print_exc()
            return {
                'verdict': 'ERROR',
                'message': str(e),
                'score': 0.0,
                'threshold': round(float(threshold), 4),
                'num_comparisons': 0,
                'authenticated': False,
            }

    # ----------------------------------------------------------
    # TEMPLATE
    # ----------------------------------------------------------
    def get_template_embedding(self, ref_embeddings):
        """Calcule le template (moyenne L2-normalisée des références)."""
        try:
            arr = np.array(ref_embeddings, dtype=np.float32)
            normalized = np.array([safe_l2_normalize(r) for r in arr])
            return safe_l2_normalize(np.mean(normalized, axis=0))
        except Exception as e:
            print(f"[ERROR] get_template_embedding: {e}")
            return None


