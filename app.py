from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import sys
import numpy as np

import silence_keras

from datetime import datetime

from config import Config, config
from core import SignatureVerificationSystem

app = Flask(__name__)
CORS(app)

env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

print("=" * 60)
print("STARTING SIGNATURE VERIFICATION APPLICATION")
print("=" * 60)

try:
    print(">> Loading verification system...")
    system = SignatureVerificationSystem()
    print("[OK] System initialized successfully")
except Exception as e:
    print(f"[ERROR] Initialization failed: {e}")
    sys.exit(1)

# ============================================================
# UTILITAIRE JSON
# ============================================================

def sanitize_for_json(obj):
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(i) for i in obj]
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj

# ============================================================
# UTILITAIRES
# ============================================================

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_client_or_none(client_id):
    try:
        client_info = system.get_client_info(client_id)
        if not client_info.get('success'):
            return None
        return client_info['client']
    except Exception as e:
        print(f"[ERROR] get_client_or_none({client_id}): {e}")
        return None

def error_response(message, status=400):
    return jsonify({'success': False, 'message': message}), status

def save_temp_file(file):
    filename = secure_filename(f"temp_{datetime.now().timestamp()}_{file.filename}")
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    try:
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(temp_path)
        if not os.path.exists(temp_path):
            return None
        return temp_path
    except Exception as e:
        print(f"[ERROR] save_temp_file: {e}")
        return None

def cleanup_temp_file(path):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception as e:
        print(f"[WARN] cleanup_temp_file({path}): {e}")

# ============================================================
# ROUTES HTML
# ============================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/enroll')
def enroll_page():
    return render_template('enroll.html')

@app.route('/verify')
def verify_page():
    return render_template('verify.html')

@app.route('/clients')
def clients_page():
    return render_template('clients.html')

@app.route('/client/<client_id>')
def client_details_page(client_id):
    return render_template('client_details.html', client_id=client_id)

# ============================================================
# API REST - CLIENTS
# ============================================================

@app.route('/api/clients', methods=['POST'])
def api_create_client():
    data = request.get_json(silent=True)
    if not data:
        data = request.form.to_dict() if request.form else {}

    required_fields = ['first_name', 'last_name', 'email', 'cin']
    missing = [f for f in required_fields if not data.get(f, '').strip()]
    if missing:
        return error_response(f"Champs manquants : {', '.join(missing)}")

    try:
        result = system.enroll_client(
            data['first_name'].strip(),
            data['last_name'].strip(),
            data['email'].strip(),
            data['cin'].strip()
        )
        result = sanitize_for_json(result)
        return jsonify(result), 201 if result.get('success') else 400
    except Exception as e:
        print(f"[ERROR] api_create_client: {e}")
        return error_response(f"Erreur serveur : {str(e)}", 500)


@app.route('/api/clients', methods=['GET'])
def api_list_clients():
    try:
        result = system.list_clients()
        result = sanitize_for_json(result)
        return jsonify(result)
    except Exception as e:
        print(f"[ERROR] api_list_clients: {e}")
        return error_response(f"Erreur serveur : {str(e)}", 500)


@app.route('/api/clients/<client_id>', methods=['GET'])
def api_get_client(client_id):
    try:
        result = system.get_client_info(client_id)
        result = sanitize_for_json(result)
        return jsonify(result), 200 if result.get('success') else 404
    except Exception as e:
        print(f"[ERROR] api_get_client({client_id}): {e}")
        return error_response(f"Erreur serveur : {str(e)}", 500)


@app.route('/api/clients/<client_id>', methods=['DELETE'])
def api_delete_client(client_id):
    try:
        result = system.delete_client(client_id)
        result = sanitize_for_json(result)
        return jsonify(result), 200 if result.get('success') else 404
    except Exception as e:
        print(f"[ERROR] api_delete_client({client_id}): {e}")
        return error_response(f"Erreur serveur : {str(e)}", 500)

# ============================================================
# API REST - SIGNATURES
# ============================================================

@app.route('/api/clients/<client_id>/signatures', methods=['POST'])
def api_add_signature(client_id):
    print(f"\n[SIGNATURE] POST /api/clients/{client_id}/signatures")

    if not get_client_or_none(client_id):
        return error_response('Client non trouvé', 404)

    if 'signature' not in request.files:
        return error_response('Aucun fichier fourni')

    file = request.files['signature']
    if not file or file.filename == '':
        return error_response('Fichier vide')
    if not allowed_file(file.filename):
        return error_response('Format non autorisé')

    temp_path = save_temp_file(file)
    if not temp_path:
        return error_response('Erreur de sauvegarde du fichier', 500)

    try:
        result = system.add_reference_signature(client_id, temp_path)
    except Exception as e:
        print(f"[ERROR] add_reference_signature: {e}")
        result = {'success': False, 'message': f'Erreur système : {str(e)}'}
    finally:
        cleanup_temp_file(temp_path)

    result = sanitize_for_json(result)
    return jsonify(result), 201 if result.get('success') else 400


@app.route('/api/clients/<client_id>/signatures/<signature_id>', methods=['DELETE'])
def api_delete_signature(client_id, signature_id):
    try:
        if not get_client_or_none(client_id):
            return error_response('Client non trouvé', 404)

        if hasattr(system, 'delete_reference_signature'):
            result = system.delete_reference_signature(client_id, signature_id)
        else:
            success = system.db.remove_signature(client_id, signature_id)
            result = {
                'success': success,
                'message': 'Signature supprimée' if success else 'Signature introuvable'
            }

        result = sanitize_for_json(result)
        return jsonify(result), 200 if result.get('success') else 404
    except Exception as e:
        print(f"[ERROR] api_delete_signature: {e}")
        return error_response(f"Erreur serveur : {str(e)}", 500)

# ============================================================
# API REST - VÉRIFICATION  ← CORRECTION PRINCIPALE
# ============================================================

@app.route('/api/verify', methods=['POST'])
def api_verify_signature():
    print("\n[VERIFY] POST /api/verify")

    if 'client_id' not in request.form:
        return error_response('ID client manquant')
    if 'signature' not in request.files:
        return error_response('Signature manquante')

    client_id = request.form['client_id'].strip()
    file      = request.files['signature']

    if not client_id:
        return error_response('ID client vide')
    if not file or file.filename == '':
        return error_response('Fichier vide')
    if not allowed_file(file.filename):
        return error_response('Format non autorisé')

    client = get_client_or_none(client_id)
    if not client:
        return error_response('Client non trouvé', 404)

    if (client.get('signatures_count') or 0) == 0:
        return error_response(
            'Ce client n\'a aucune signature de référence. '
            'Veuillez d\'abord enrôler ses signatures.'
        )

    temp_path = save_temp_file(file)
    if not temp_path:
        return error_response('Erreur de sauvegarde du fichier', 500)

    try:
        raw = system.verify_signature(client_id, temp_path)
        print(f"[VERIFY] Raw result from core: {raw}")
    except Exception as e:
        print(f"[ERROR] verify_signature: {e}")
        import traceback; traceback.print_exc()
        raw = {'success': False, 'message': f'Erreur système : {str(e)}'}
    finally:
        cleanup_temp_file(temp_path)

    if not raw.get('success'):
        return jsonify(sanitize_for_json(raw)), 400

    # ✅ CORRECTION PRINCIPALE
    # core.py retourne : authenticated, score, num_comparisons
    # verify.js attend  : is_authentic, similarity_score, comparisons_count
    # On normalise ici pour que le frontend reçoive toujours les bons champs.
    result = {
        'success':          True,
        'client_id':        raw.get('client_id', client_id),
        'client_name':      raw.get('client_name', ''),
        'verdict':          raw.get('verdict', ''),

        # ✅ Champs normalisés pour verify.js
        'is_authentic':     bool(raw.get('authenticated', False)),
        'similarity_score': float(raw.get('score', 0.0)),
        'threshold':        float(raw.get('threshold', 0.5)),
        'comparisons_count': int(raw.get('num_comparisons', 0)),

        # Champs bonus pour les détails
        'score_min':        float(raw.get('score_min', 0.0)),
        'score_max':        float(raw.get('score_max', 0.0)),
        'scores_detail':    raw.get('scores_detail', []),
        'confidence':       _compute_confidence(
                                float(raw.get('score', 0.0)),
                                float(raw.get('threshold', 0.5))
                            ),
        'timestamp':        raw.get('timestamp', datetime.now().isoformat()),
    }

    print(f"[VERIFY] Normalized response → is_authentic={result['is_authentic']}, "
          f"similarity_score={result['similarity_score']:.4f}, "
          f"threshold={result['threshold']:.4f}")

    return jsonify(sanitize_for_json(result)), 200


def _compute_confidence(score: float, threshold: float) -> str:
    """Calcule un niveau de confiance textuel basé sur l'écart au seuil."""
    gap = abs(score - threshold)
    if gap >= 0.15:
        return 'Très élevée'
    elif gap >= 0.08:
        return 'Élevée'
    elif gap >= 0.03:
        return 'Moyenne'
    else:
        return 'Faible'

# ============================================================
# API REST - STATISTIQUES
# ============================================================

@app.route('/api/statistics', methods=['GET'])
def api_get_statistics():
    try:
        result = system.get_statistics()
        result = sanitize_for_json(result)
        return jsonify(result)
    except Exception as e:
        print(f"[ERROR] api_get_statistics: {e}")
        return error_response(f"Erreur serveur : {str(e)}", 500)

# ============================================================
# API REST - HEALTH CHECK
# ============================================================

@app.route('/api/health', methods=['GET'])
def api_health():
    return jsonify({
        'success': True,
        'status': 'OPERATIONAL',
        'timestamp': datetime.now().isoformat()
    })

# ============================================================
# GESTION ERREURS
# ============================================================

@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'Ressource introuvable'}), 404
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Erreur interne du serveur'}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'success': False, 'error': 'Fichier trop volumineux'}), 413

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'success': False, 'error': 'Méthode non autorisée'}), 405

# ============================================================
# RUN
# ============================================================

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    print("""
    ====================================================
    |  BANKING APPLICATION - SIGNATURE VERIFICATION   |
    |                                                  |
    |  Web Interface : http://localhost:5000           |
    |  API Health    : http://localhost:5000/api/health|
    |                                                  |
    |  Siamese Encoder Verification System            |
    ====================================================
    """)

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config.get('DEBUG', False),
        threaded=True
    )