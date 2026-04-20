/* ============================================================
   PAGE VÉRIFICATION - VERSION CORRIGÉE
   ============================================================ */

// ============================================================
// FONCTIONS DE FALLBACK (sécurité si main.js ne les expose pas)
// ============================================================
function showLoader(msg) {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.style.display = 'flex';
        const p = overlay.querySelector('p');
        if (p && msg) p.textContent = msg;
    }
}

function hideLoader() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.style.display = 'none';
}

function showNotification(msg, type) {
    // Utilise la fonction de main.js si disponible, sinon fallback visuel
    if (typeof window.showToast === 'function') {
        window.showToast(msg, type);
        return;
    }
    const color = type === 'error' ? '#dc3545' : '#28a745';
    const toast = document.createElement('div');
    toast.textContent = msg;
    toast.style.cssText = `
        position: fixed; top: 20px; right: 20px; z-index: 9999;
        background: ${color}; color: white; padding: 1rem 1.5rem;
        border-radius: 8px; font-size: 0.95rem; box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        animation: slideIn 0.3s ease;
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

function isValidFile(file) {
    const maxSize = 5 * 1024 * 1024; // 5MB
    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/bmp'];
    const allowedExts = ['.png', '.jpg', '.jpeg', '.gif', '.bmp'];
    const ext = file.name.toLowerCase().slice(file.name.lastIndexOf('.'));

    if (!allowedTypes.includes(file.type) && !allowedExts.includes(ext)) {
        showNotification('Format non supporté. Utilisez PNG, JPG, GIF ou BMP.', 'error');
        return false;
    }
    if (file.size > maxSize) {
        showNotification('Fichier trop volumineux. Maximum 5MB.', 'error');
        return false;
    }
    return true;
}

function formatScore(score) {
    // score est entre 0 et 1, on affiche en pourcentage avec 1 décimale
    return (score * 100).toFixed(1);
}

function validateEmail(email) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return regex.test(email);
}

// ============================================================
// VARIABLE GLOBALE
// ============================================================
let selectedClientId = null;

// URL de l'API - à adapter selon votre configuration
const API_URL = window.API_URL || (window.location.origin + '/api');

// ============================================================
// INITIALISATION
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    setupVerification();
});

function setupVerification() {
    loadClientsList();

    // Client select
    const clientSelect = document.getElementById('client-select');
    if (clientSelect) {
        clientSelect.addEventListener('change', onClientSelected);
    }

    // ✅ FIX BUG 1 : Clic sur la zone upload → ouvre le sélecteur de fichiers
    const uploadArea = document.getElementById('verify-upload-area');
    const fileInput = document.getElementById('signature-file');

    if (uploadArea && fileInput) {
        uploadArea.style.cursor = 'pointer';

        uploadArea.addEventListener('click', (e) => {
            // Éviter la double-activation si on clique directement sur l'input
            if (e.target !== fileInput) {
                fileInput.click();
            }
        });

        // Drag & drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                // Injecter le fichier dans l'input via DataTransfer
                const dt = new DataTransfer();
                dt.items.add(files[0]);
                fileInput.files = dt.files;
                displayFilePreview(files[0]);
            }
        });
    }

    // Changement de fichier → aperçu uniquement (pas de vérification auto)
    if (fileInput) {
        fileInput.addEventListener('change', () => {
            if (fileInput.files.length > 0) {
                displayFilePreview(fileInput.files[0]);
            }
        });
    }

    // ✅ FIX BUG 2 : Soumission du formulaire → vérification
    const verifyForm = document.getElementById('verify-form');
    if (verifyForm) {
        verifyForm.addEventListener('submit', handleVerification);
    }

    // Bouton nouvelle vérification
    const newVerifyBtn = document.getElementById('new-verify-btn');
    if (newVerifyBtn) {
        newVerifyBtn.addEventListener('click', resetVerification);
    }
}

// ============================================================
// APERÇU DU FICHIER SÉLECTIONNÉ
// ============================================================
function displayFilePreview(file) {
    const preview = document.getElementById('file-preview');
    if (!preview) return;

    const reader = new FileReader();
    reader.onload = (e) => {
        preview.innerHTML = `
            <div style="padding: 1rem; background: #f5f7fa; border-radius: 8px; display: flex; align-items: center; gap: 1rem;">
                <img src="${e.target.result}" alt="Aperçu signature"
                     style="max-width: 120px; max-height: 80px; object-fit: contain; border: 1px solid #ddd; border-radius: 4px; background: white; padding: 4px;">
                <div>
                    <p style="margin: 0; font-weight: 600;">${file.name}</p>
                    <small style="color: #6c757d;">${(file.size / 1024).toFixed(2)} KB</small>
                    <br>
                    <small style="color: #28a745;">✓ Fichier prêt pour la vérification</small>
                </div>
            </div>
        `;
    };
    reader.readAsDataURL(file);
}

// ============================================================
// CHARGEMENT DE LA LISTE DES CLIENTS
// ============================================================
async function loadClientsList() {
    try {
        console.log('[VERIFY] Loading clients from:', `${API_URL}/clients`);
        const response = await fetch(`${API_URL}/clients`);
        const data = await response.json();
        console.log('[VERIFY] Clients loaded:', data);

        const select = document.getElementById('client-select');
        if (!select) {
            console.error('[VERIFY] client-select element not found');
            return;
        }

        if (data.success && data.clients && data.clients.length > 0) {
            select.innerHTML = '<option value="">-- Sélectionnez un client --</option>';
            data.clients.forEach(client => {
                const option = document.createElement('option');
                option.value = client.id;
                option.textContent = `${client.name} (${client.signatures_count} sig.)`;
                select.appendChild(option);
            });
        } else {
            select.innerHTML = '<option value="">Aucun client disponible</option>';
        }
    } catch (error) {
        console.error('[VERIFY] Erreur chargement clients:', error);
        const select = document.getElementById('client-select');
        if (select) select.innerHTML = '<option value="">Erreur de chargement</option>';
    }
}

// ============================================================
// SÉLECTION D'UN CLIENT
// ============================================================
async function onClientSelected(e) {
    selectedClientId = e.target.value;

    const infoBox = document.getElementById('client-info');
    if (!infoBox) return;

    if (!selectedClientId) {
        infoBox.innerHTML = '<p>Sélectionnez un client pour voir ses informations</p>';
        return;
    }

    infoBox.innerHTML = '<p><em>Chargement...</em></p>';

    try {
        const response = await fetch(`${API_URL}/clients/${selectedClientId}`);
        const data = await response.json();

        if (data.success) {
            const c = data.client;
            infoBox.innerHTML = `
                <div class="client-info-content">
                    <p><strong>${c.first_name} ${c.last_name}</strong></p>
                    <small>Email : ${c.email}</small><br>
                    <small>CIN : ${c.cin}</small><br>
                    <small>Signatures enregistrées : <strong>${c.signatures_count}</strong></small><br>
                    <small>Vérifications effectuées : ${c.verifications_count}</small>
                </div>
            `;
        } else {
            infoBox.innerHTML = '<p style="color:#dc3545;">Impossible de charger les informations.</p>';
        }
    } catch (error) {
        console.error('Erreur:', error);
        infoBox.innerHTML = '<p style="color:#dc3545;">Erreur réseau.</p>';
    }
}

// ============================================================
// ✅ GESTION DE LA VÉRIFICATION (FIX BUG 2)
// ============================================================
async function handleVerification(e) {
    e.preventDefault();
    e.stopPropagation();

    // --- Vérifications préalables AVANT d'afficher le loader ---
    if (!selectedClientId) {
        showNotification('Veuillez sélectionner un client.', 'error');
        return;
    }

    const fileInput = document.getElementById('signature-file');
    if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
        showNotification('Veuillez sélectionner une image de signature.', 'error');
        return;
    }

    const file = fileInput.files[0];
    if (!isValidFile(file)) {
        fileInput.value = '';
        return;
    }

    // --- Tout est OK → afficher le loader ---
    showLoader('Vérification en cours...');

    const formData = new FormData();
    formData.append('client_id', selectedClientId);
    formData.append('signature', file);

    try {
        const response = await fetch(`${API_URL}/verify`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        hideLoader();

        if (data.success) {
            displayVerificationResult(data);
        } else {
            showNotification(data.message || 'Erreur lors de la vérification.', 'error');
        }
    } catch (error) {
        hideLoader();
        console.error('Erreur vérification:', error);
        showNotification('Erreur réseau. Vérifiez votre connexion.', 'error');
    }
}

// ============================================================
// AFFICHAGE DU RÉSULTAT
// ============================================================
function displayVerificationResult(result) {
    const isAuthentic = result.verdict === 'AUTHENTIQUE';
    const scorePercent = formatScore(result.score);
    const thresholdPercent = formatScore(result.threshold);

    // Masquer le formulaire, afficher les résultats
    const form = document.getElementById('verify-form');
    const resultSection = document.getElementById('result-section');
    if (form) form.style.display = 'none';
    if (resultSection) resultSection.style.display = 'block';

    // Bandeau verdict
    const verdictBanner = document.getElementById('verdict-banner');
    if (verdictBanner) {
        verdictBanner.className = `verdict-banner ${isAuthentic ? 'authentic' : 'forged'}`;
        verdictBanner.innerHTML = `
            <div class="verdict-content">
                <i class="fas fa-${isAuthentic ? 'check-circle' : 'times-circle'}" style="font-size:2rem;color:${isAuthentic ? '#28a745' : '#dc3545'}"></i>
                <div>
                    <h3 style="margin:0">${result.verdict}</h3>
                    <p style="margin:0.25rem 0 0;color:#6c757d">
                        ${isAuthentic ? 'La signature est authentique.' : 'La signature est détectée comme forgée.'}
                    </p>
                </div>
            </div>
        `;
    }

    // Détails chiffrés
    const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setVal('result-verdict', result.verdict);
    setVal('result-score', scorePercent + '%');
    setVal('result-threshold', thresholdPercent + '%');
    setVal('result-comparisons', result.num_comparisons ?? '-');
    setVal('display-score', scorePercent + '%');

    // Barre de score
    const scoreFill = document.getElementById('score-fill');
    const thresholdLine = document.getElementById('threshold-line');
    if (scoreFill) scoreFill.style.width = (result.score * 100) + '%';
    if (thresholdLine) thresholdLine.style.left = (result.threshold * 100) + '%';

    // Recommandation
    const recBox = document.getElementById('recommendation-box');
    if (recBox) {
        recBox.className = `recommendation-box ${isAuthentic ? 'success' : 'error'}`;
        recBox.innerHTML = isAuthentic
            ? `<i class="fas fa-thumbs-up" style="font-size:2rem;color:#28a745;margin-top:0.25rem"></i>
               <p><strong>✓ Vérification Positive</strong><br>
               Le score de ${scorePercent}% dépasse le seuil de ${thresholdPercent}%.
               La signature peut être acceptée.</p>`
            : `<i class="fas fa-thumbs-down" style="font-size:2rem;color:#dc3545;margin-top:0.25rem"></i>
               <p><strong>✗ Vérification Négative</strong><br>
               Le score de ${scorePercent}% est inférieur au seuil de ${thresholdPercent}%.
               La signature doit être rejetée.</p>`;
    }

    if (resultSection) resultSection.scrollIntoView({ behavior: 'smooth' });
}

// ============================================================
// RÉINITIALISATION
// ============================================================
function resetVerification() {
    const form = document.getElementById('verify-form');
    const preview = document.getElementById('file-preview');
    const resultSection = document.getElementById('result-section');
    const fileInput = document.getElementById('signature-file');

    if (form) { form.reset(); form.style.display = 'block'; }
    if (preview) preview.innerHTML = '';
    if (resultSection) resultSection.style.display = 'none';
    if (fileInput) fileInput.value = '';
    selectedClientId = null;
}

// ============================================================
// STYLES INJECTÉS
// ============================================================
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(20px); }
        to   { opacity: 1; transform: translateX(0); }
    }

    .upload-area {
        border: 2px dashed #0066cc;
        border-radius: 8px;
        padding: 2rem;
        text-align: center;
        transition: background 0.2s, border-color 0.2s;
        cursor: pointer;
    }
    .upload-area:hover,
    .upload-area.drag-over {
        background: rgba(0, 102, 204, 0.05);
        border-color: #004a99;
    }

    .client-info-box {
        padding: 1rem;
        background: #f5f7fa;
        border-radius: 8px;
        border-left: 4px solid #0066cc;
    }
    .client-info-content p  { margin: 0 0 0.25rem; }
    .client-info-content small { display: block; color: #6c757d; }

    .verdict-banner {
        padding: 1.5rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
    }
    .verdict-banner.authentic { background: rgba(40,167,69,.1);  border-left: 5px solid #28a745; }
    .verdict-banner.forged    { background: rgba(220,53,69,.1);  border-left: 5px solid #dc3545; }
    .verdict-content { display: flex; align-items: center; gap: 1rem; }

    .result-details {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin-bottom: 2rem;
    }
    .detail-item  { padding: 1rem; background: #f5f7fa; border-radius: 8px; }
    .detail-label { display: block; color: #6c757d; font-size: .9rem; margin-bottom: .25rem; }
    .detail-value { display: block; font-size: 1.5rem; font-weight: bold; color: #0066cc; }

    .score-visualization {
        margin: 2rem 0; padding: 1.5rem;
        background: #f5f7fa; border-radius: 8px;
    }
    .score-visualization h3 { margin-top: 0; }
    .score-bar {
        position: relative; width: 100%; height: 30px;
        background: #e0e0e0; border-radius: 15px; overflow: hidden; margin-bottom: .5rem;
    }
    .score-fill {
        height: 100%;
        background: linear-gradient(90deg, #0066cc, #00a8e8);
        transition: width 0.6s ease;
    }
    .threshold-line {
        position: absolute; top: 0;
        width: 3px; height: 100%; background: #dc3545;
        transition: left 0.6s ease;
    }
    .score-labels { display: flex; justify-content: space-between; font-size: .85rem; color: #6c757d; }

    .recommendation-box {
        padding: 1.5rem; border-radius: 8px;
        display: flex; align-items: flex-start; gap: 1rem; margin: 1.5rem 0;
    }
    .recommendation-box.success { background: rgba(40,167,69,.1); border-left: 5px solid #28a745; }
    .recommendation-box.error   { background: rgba(220,53,69,.1);  border-left: 5px solid #dc3545; }
    .recommendation-box p { margin: 0; }

    .loading-overlay {
        position: fixed; inset: 0;
        background: rgba(0,0,0,.5);
        display: flex; flex-direction: column;
        align-items: center; justify-content: center;
        z-index: 3000;
    }
    .spinner {
        width: 50px; height: 50px;
        border: 4px solid rgba(255,255,255,.3);
        border-top-color: white;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-overlay p { color: white; margin-top: 1rem; font-size: 1.1rem; }
`;
document.head.appendChild(style);

console.log('✓ verify.js chargé (version corrigée)');