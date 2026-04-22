"""
Module de gestion du modèle Siamese — VERSION CORRIGÉE

Alignement garanti avec le script d'entraînement :
  • Prétraitement identique à preprocess_signature()
  • safe_l2_normalize() identique
  • Score = np.dot(template, query_emb)
    où template = safe_l2_normalize(mean(ref_embeddings))
  • Seuil lu depuis verification_config.json (0.76 d'après vos métriques)
  • is_authentic = (score >= threshold)
"""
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

import keras

# ============================================================
# COUCHE PERSONNALISÉE L2 — identique au script d'entraînement
# ============================================================
class L2Normalization(keras.layers.Layer):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def call(self, inputs):
        return tf.math.l2_normalize(inputs, axis=-1)

    def get_config(self):
        return super().get_config()


# ============================================================
# NORMALISATION L2 — identique à safe_l2_normalize() du script
# ============================================================
def safe_l2_normalize(x, eps=1e-8):
    """
    Normalisation L2 — identique à safe_l2_normalize() du script d'entraînement.
    Ne pas utiliser np.linalg.norm seul car il peut renvoyer 0 sur un vecteur nul.
    """
    norm = np.linalg.norm(x)
    return x / (norm + eps)


class SiameseModelHandler:
    """
    Gestionnaire du modèle Siamese Encoder ResNet50.

    Pipeline de vérification (identique à SignatureVerifier.verify() du script) :
      1. Préprocesser l'image (même pipeline que preprocess_signature())
      2. Calculer l'embedding → vecteur 128-D L2-normalisé
      3. Template = safe_l2_normalize(mean(ref_embeddings))
      4. Score     = np.dot(template, query_embedding)  ← cosine similarity
      5. Décision  = (score >= threshold)
    """

    def __init__(self, model_path, config_path=None):
        self.model_path   = model_path
        self.model        = None
        self.model_loaded = False
        self.config       = self._load_config(config_path) if config_path else self._default_config()

        print(f"  [OK] Model handler initialized (lazy loading)")
        print(f"       - Model path     : {os.path.basename(model_path)}")
        print(f"       - Embedding dim  : {self.config.get('embedding_dim', 128)}")
        print(f"       - Threshold      : {self.config.get('threshold', 0.76):.4f}")
        print(f"       - AUC            : {self.config.get('auc', '?')}")

    # ----------------------------------------------------------
    # CONFIG
    # ----------------------------------------------------------
    def _default_config(self):
        # Valeurs issues de votre verification_config.json
        return {
            'threshold':     0.76,
            'eer':           0.1585,
            'auc':           0.9112,
            'far':           0.1591,
            'frr':           0.1579,
            'embedding_dim': 128,
            'img_size':      [224, 224],
            'num_ref_eval':  5,
        }

    def _load_config(self, config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            # S'assurer que le seuil est bien présent
            if 'threshold' not in cfg:
                cfg['threshold'] = 0.76
            print(f"  [OK] Config loaded from {config_path}")
            print(f"       - threshold={cfg['threshold']:.4f}, AUC={cfg.get('auc','?')}")
            return cfg
        except Exception as e:
            print(f"  [WARN] Config load failed ({e}), using defaults")
            return self._default_config()

    # ----------------------------------------------------------
    # CHARGEMENT MODÈLE (lazy)
    # ----------------------------------------------------------
    def _ensure_model_loaded(self):
        if self.model_loaded:
            return
        print("  [*] Loading model on first use…")
        self._load_model()
        self.model_loaded = True

    def _load_model(self):
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Modèle introuvable : {self.model_path}")

        custom_objects = {
            'L2Normalization': L2Normalization,
            'l2_norm':         L2Normalization,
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

        print(f"  [OK] Model loaded : {os.path.basename(self.model_path)}")

    # ----------------------------------------------------------
    # EMBEDDING
    # ----------------------------------------------------------
    def get_embedding(self, image):
        """
        Génère l'embedding d'une image prétraitée (sortie de ImagePreprocessor.preprocess).
        Retourne un vecteur numpy 1-D de forme (128,), L2-normalisé.

        Le modèle inclut déjà une couche L2Normalization en sortie (identique à
        L2Normalization dans le script d'entraînement), mais on renormalise
        explicitement pour absorber d'éventuels arrondis float32/float64.
        """
        self._ensure_model_loaded()
        try:
            img = np.array(image, dtype=np.float32)
            if img.ndim == 3:
                img = np.expand_dims(img, axis=0)  # (1, 224, 224, 3)

            raw_emb = self.model.predict(img, verbose=0)

            # Si le modèle retourne plusieurs sorties, prendre la dernière
            if isinstance(raw_emb, list):
                raw_emb = raw_emb[-1]

            emb = raw_emb[0]  # shape (128,), dtype float32

            # Re-normalisation explicite (identique à safe_l2_normalize du script)
            emb = safe_l2_normalize(emb.astype(np.float64))

            return emb.astype(np.float32)

        except Exception as e:
            print(f"[ERROR] get_embedding: {e}")
            import traceback; traceback.print_exc()
            return None

    def get_batch_embeddings(self, images):
        """Génère les embeddings pour un lot d'images prétraitées."""
        self._ensure_model_loaded()
        try:
            batch = np.array(images, dtype=np.float32)
            raw   = self.model.predict(batch, verbose=0)
            if isinstance(raw, list):
                raw = raw[-1]
            return np.array([
                safe_l2_normalize(e.astype(np.float64)).astype(np.float32)
                for e in raw
            ])
        except Exception as e:
            print(f"[ERROR] get_batch_embeddings: {e}")
            return None

    # ----------------------------------------------------------
    # SIMILARITÉ
    # ----------------------------------------------------------
    def compute_similarity(self, embedding1, embedding2):
        """
        Calcule la similarité entre deux embeddings.

        Méthode : np.dot(e1_normalized, e2_normalized)
        = cosine similarity sur vecteurs L2-normalisés.

        C'est exactement ce que fait le script d'entraînement :
            score = np.dot(ref_template, query_emb)
        """
        try:
            e1 = safe_l2_normalize(np.array(embedding1, dtype=np.float64).flatten())
            e2 = safe_l2_normalize(np.array(embedding2, dtype=np.float64).flatten())
            return float(np.dot(e1, e2))
        except Exception as e:
            print(f"[ERROR] compute_similarity: {e}")
            return None

    # ----------------------------------------------------------
    # VÉRIFICATION — pipeline identique à SignatureVerifier.verify()
    # ----------------------------------------------------------
    def verify_signature(self, test_embedding, ref_embeddings, threshold=None):
        """
        Vérifie une signature par rapport aux références.

        Pipeline IDENTIQUE à SignatureVerifier.verify() du script d'entraînement :
          1. Normaliser chaque embedding de référence
          2. Calculer le template = safe_l2_normalize(mean(ref_normalized))
          3. Normaliser l'embedding test
          4. score = np.dot(template, test_emb)
          5. authenticated = (score >= threshold)

        Args:
            test_embedding  : vecteur numpy 1-D (128,)
            ref_embeddings  : liste ou array (N, 128)
            threshold       : seuil flottant (utilise config si None, défaut 0.76)

        Returns:
            dict avec les champs attendus par app.py :
              authenticated, score, threshold, num_comparisons,
              verdict, score_min, score_max, scores_detail
        """
        if threshold is None:
            threshold = float(self.config.get('threshold', 0.76))

        try:
            # --- Embeddings de référence ---
            ref_array = np.array(ref_embeddings, dtype=np.float64)
            if ref_array.ndim == 1:
                ref_array = ref_array.reshape(1, -1)

            # Normaliser chaque référence
            ref_normalized = np.array([
                safe_l2_normalize(r) for r in ref_array
            ], dtype=np.float64)

            # --- Template : moyenne re-normalisée (= SignatureVerifier.enroll) ---
            template = safe_l2_normalize(np.mean(ref_normalized, axis=0))

            # --- Embedding test ---
            test_emb = safe_l2_normalize(
                np.array(test_embedding, dtype=np.float64).flatten()
            )

            # --- Score principal (dot product sur template) ---
            score_template = float(np.dot(template, test_emb))

            # --- Scores individuels pour les détails ---
            scores_individual = [
                round(float(np.dot(ref_emb, test_emb)), 4)
                for ref_emb in ref_normalized
            ]

            score_min = float(min(scores_individual))
            score_max = float(max(scores_individual))

            # --- Décision ---
            authenticated = bool(score_template >= threshold)
            verdict = 'AUTHENTIQUE' if authenticated else 'FORGÉE'

            print(
                f"[MODEL] template_score={score_template:.4f} | "
                f"threshold={threshold:.4f} | verdict={verdict} | "
                f"individual={scores_individual}"
            )

            return {
                # Champs primaires lus par app.py
                'authenticated':   authenticated,
                'score':           round(score_template, 4),
                'threshold':       round(threshold, 4),
                'num_comparisons': len(scores_individual),
                'verdict':         verdict,

                # Champs détail
                'score_min':       round(score_min, 4),
                'score_max':       round(score_max, 4),
                'scores_detail':   scores_individual,
            }

        except Exception as e:
            print(f"[ERROR] verify_signature: {e}")
            import traceback; traceback.print_exc()
            return {
                'authenticated':   False,
                'score':           0.0,
                'threshold':       round(float(threshold), 4),
                'num_comparisons': 0,
                'verdict':         'ERROR',
                'score_min':       0.0,
                'score_max':       0.0,
                'scores_detail':   [],
                'message':         str(e),
            }

    # ----------------------------------------------------------
    # TEMPLATE
    # ----------------------------------------------------------
    def get_template_embedding(self, ref_embeddings):
        """
        Calcule le template (moyenne L2-normalisée des références).
        Identique à SignatureVerifier.enroll().
        """
        try:
            arr = np.array(ref_embeddings, dtype=np.float64)
            normalized = np.array([safe_l2_normalize(r) for r in arr])
            return safe_l2_normalize(np.mean(normalized, axis=0)).astype(np.float32)
        except Exception as e:
            print(f"[ERROR] get_template_embedding: {e}")
            return None