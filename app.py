from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import sys
import numpy as np

# Suppress Keras output BEFORE any imports
import silence_keras

from datetime import datetime

from config import Config, config
from core import SignatureVerificationSystem

# Initialiser Flask
app = Flask(__name__)
CORS(app)

# Configuration
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

print("=" * 60)
print("STARTING SIGNATURE VERIFICATION APPLICATION")
print("=" * 60)

# Initialiser le système
try:
    print(">> Loading verification system...")
    system = SignatureVerificationSystem()
    print("[OK] System initialized successfully")
except Exception as e:
    print(f"[ERROR] Initialization failed: {e}")
    sys.exit(1)

# ============================================================
# UTILITAIRE JSON  ← CORRECTION PRINCIPALE
# ============================================================

def sanitize_for_json(obj):
    """
    Convertit récursivement tous les types NumPy en types Python
    natifs afin d'éviter l'erreur :
        TypeError: Object of type bool_ is not JSON serializable
    """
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
    """Vérifie si le fichier est autorisé"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_client_or_abort(client_id):
    """Récupère un client ou retourne une erreur"""
    client_info = system.get_client_info(client_id)
    if not client_info['success']:
        return None
    return client_info['client']

# ============================================================
# ROUTES HTML (Frontend)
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
    """Crée un nouveau client"""
    data = request.get_json(silent=True)
    if data is None:
        data = request.form.to_dict() if request.form else {}

    if not data or not all(k in data for k in ['first_name', 'last_name', 'email', 'cin']):
        print(f"[ERROR] Missing required fields. Received: {data}")
        return jsonify({'success': False, 'message': 'Données manquantes'}), 400

    result = system.enroll_client(
        data['first_name'],
        data['last_name'],
        data['email'],
        data['cin']
    )

    result = sanitize_for_json(result)
    return jsonify(result), 201 if result['success'] else 400

@app.route('/api/clients', methods=['GET'])
def api_list_clients():
    """Liste tous les clients"""
    result = system.list_clients()
    result = sanitize_for_json(result)
    return jsonify(result)

@app.route('/api/clients/<client_id>', methods=['GET'])
def api_get_client(client_id):
    """Récupère les infos d'un client"""
    result = system.get_client_info(client_id)
    result = sanitize_for_json(result)
    return jsonify(result), 200 if result['success'] else 404

@app.route('/api/clients/<client_id>', methods=['DELETE'])
def api_delete_client(client_id):
    """Supprime un client"""
    result = system.delete_client(client_id)
    result = sanitize_for_json(result)
    return jsonify(result), 200 if result['success'] else 404

# ============================================================
# API REST - SIGNATURES
# ============================================================

@app.route('/api/clients/<client_id>/signatures', methods=['POST'])
def api_add_signature(client_id):
    """Ajoute une signature de référence"""
    print("\n" + "="*60)
    print("[ENDPOINT HIT] api_add_signature called!")
    print(f"[DEBUG] client_id={client_id}")
    print(f"[DEBUG] Request method: {request.method}")
    print(f"[DEBUG] Request content-type: {request.content_type}")
    print(f"[DEBUG] Request files: {list(request.files.keys())}")
    print(f"[DEBUG] Request form: {list(request.form.keys())}")

    # Vérifier client existe
    if not get_client_or_abort(client_id):
        print(f"[DEBUG] Client {client_id} not found")
        return jsonify({'success': False, 'message': 'Client non trouvé'}), 404

    print(f"[DEBUG] Client {client_id} found")

    # Vérifier fichier
    if 'signature' not in request.files:
        print("[DEBUG] No 'signature' field in request.files")
        print(f"[DEBUG] Available fields: {list(request.files.keys())}")
        return jsonify({'success': False, 'message': 'Aucun fichier fourni'}), 400

    file = request.files['signature']
    print(f"[DEBUG] File received: {file.filename}")

    if file.filename == '':
        print("[DEBUG] Filename is empty")
        return jsonify({'success': False, 'message': 'Fichier vide'}), 400

    if not allowed_file(file.filename):
        print(f"[DEBUG] File type not allowed: {file.filename}")
        print(f"[DEBUG] Allowed extensions: {app.config['ALLOWED_EXTENSIONS']}")
        return jsonify({'success': False, 'message': 'Format non autorisé'}), 400

    # Sauvegarder fichier temporaire
    filename = secure_filename(f"temp_{datetime.now().timestamp()}_{file.filename}")
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    print(f"[DEBUG] Saving file to: {temp_path}")

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    file.save(temp_path)

    if os.path.exists(temp_path):
        print(f"[DEBUG] File saved successfully, size: {os.path.getsize(temp_path)} bytes")
    else:
        print(f"[DEBUG] ERROR: File not saved!")
        return jsonify({'success': False, 'message': 'Erreur de sauvegarde du fichier'}), 400

    print(f"[DEBUG] Calling add_reference_signature with temp_path={temp_path}")
    try:
        result = system.add_reference_signature(client_id, temp_path)
        print(f"[DEBUG] Result: {result}")
    except Exception as e:
        print(f"[ERROR] Exception in add_reference_signature: {str(e)}")
        import traceback
        traceback.print_exc()
        result = {'success': False, 'message': f'Erreur système: {str(e)}'}
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify(sanitize_for_json(result)), 400

    # Nettoyer fichier temporaire
    if os.path.exists(temp_path):
        os.remove(temp_path)
        print(f"[DEBUG] Temp file cleaned up")

    result = sanitize_for_json(result)
    status_code = 201 if result['success'] else 400
    print(f"[DEBUG] Returning {status_code}: {result}")
    return jsonify(result), status_code

# ============================================================
# API REST - VÉRIFICATION  ← CORRECTION PRINCIPALE
# ============================================================

@app.route('/api/verify', methods=['POST'])
def api_verify_signature():
    """Vérifie une signature"""

    # Vérifier données
    if 'client_id' not in request.form:
        return jsonify({'success': False, 'message': 'ID client manquant'}), 400

    if 'signature' not in request.files:
        return jsonify({'success': False, 'message': 'Signature manquante'}), 400

    client_id = request.form['client_id']
    file = request.files['signature']

    # Vérifier fichier
    if file.filename == '':
        return jsonify({'success': False, 'message': 'Fichier vide'}), 400

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Format non autorisé'}), 400

    # Sauvegarder fichier temporaire
    filename = secure_filename(f"temp_{datetime.now().timestamp()}_{file.filename}")
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    file.save(temp_path)

    try:
        # Vérifier signature
        result = system.verify_signature(client_id, temp_path)
    except Exception as e:
        print(f"[ERROR] verify_signature exception: {e}")
        import traceback
        traceback.print_exc()
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'success': False, 'message': f'Erreur système: {str(e)}'}), 500
    finally:
        # Nettoyer fichier temporaire dans tous les cas
        if os.path.exists(temp_path):
            os.remove(temp_path)

    # ✅ CORRECTION : convertir tous les types NumPy avant jsonify
    result = sanitize_for_json(result)

    return jsonify(result), 200 if result['success'] else 400

# ============================================================
# API REST - STATISTIQUES
# ============================================================

@app.route('/api/statistics', methods=['GET'])
def api_get_statistics():
    """Récupère les statistiques"""
    result = system.get_statistics()
    result = sanitize_for_json(result)
    return jsonify(result)

# ============================================================
# GESTION ERREURS
# ============================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'File too large'}), 413

# ============================================================
# RUN
# ============================================================

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    print("""
    ====================================================
    |  BANKING APPLICATION - SIGNATURE VERIFICATION   |
    |                                                  |
    |  Web Interface: http://localhost:5000           |
    |                                                  |
    |  Siamese Encoder Verification System            |
    ====================================================
    """)

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG'],
        threaded=True
    )