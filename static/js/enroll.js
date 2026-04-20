/* ============================================================
   PAGE ENRÔLEMENT - VERSION CORRIGÉE (upload multiple)
   ============================================================ */

let currentClientId = null;
const uploadedSignatures = [];
const API_URL = window.API_URL || (window.location.origin + '/api');

// ============================================================
// FONCTIONS GLOBALES (fallback si main.js ne les expose pas)
// ============================================================
function validateEmail(email) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return regex.test(email);
}

function showLoader(msg) {
    let loader = document.getElementById('loading-overlay');
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'loading-overlay';
        loader.className = 'loading-overlay';
        loader.innerHTML = '<div class="spinner"></div><p>' + msg + '</p>';
        document.body.appendChild(loader);
    }
    loader.style.display = 'flex';
    const p = loader.querySelector('p');
    if (p) p.textContent = msg;
}

function hideLoader() {
    const loader = document.getElementById('loading-overlay');
    if (loader) loader.style.display = 'none';
}

function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.style.cssText = `
        position: fixed; top: 20px; right: 20px; z-index: 3000;
        max-width: 400px; padding: 1rem 1.5rem; border-radius: 8px;
        background: ${type === 'error' ? '#dc3545' : '#28a745'};
        color: white;
    `;
    notification.innerHTML = message;
    document.body.appendChild(notification);
    setTimeout(() => notification.remove(), 3000);
}

function isValidFile(file) {
    const validExtensions = ['png', 'jpg', 'jpeg', 'gif', 'bmp'];
    const maxSize = 5 * 1024 * 1024;
    const extension = file.name.split('.').pop().toLowerCase();
    if (!validExtensions.includes(extension)) {
        showNotification('Format de fichier non autorisé', 'error');
        return false;
    }
    if (file.size > maxSize) {
        showNotification('Fichier trop volumineux (max 5MB)', 'error');
        return false;
    }
    return true;
}

document.addEventListener('DOMContentLoaded', () => {
    setupEnrollment();
});

function setupEnrollment() {
    console.log('[ENROLL] Setting up enrollment page');
    const clientForm = document.getElementById('client-form');
    console.log('[ENROLL] client-form found:', !!clientForm);
    if (clientForm) {
        clientForm.addEventListener('submit', handleClientCreation);
        console.log('[ENROLL] Submit handler attached');
    }

    const backBtn = document.getElementById('back-btn');
    if (backBtn) backBtn.addEventListener('click', goBackToClientInfo);

    const finishBtn = document.getElementById('finish-btn');
    if (finishBtn) finishBtn.addEventListener('click', finishEnrollment);

    setupUploadArea();
}

/* ============================================================
   UPLOAD AREA — clic + drag & drop + MULTIPLE fichiers
   ============================================================ */
function setupUploadArea() {
    const uploadArea = document.getElementById('upload-area');
    const signatureInput = document.getElementById('signature-input');

    if (!uploadArea || !signatureInput) return;

    // ✅ Permettre la sélection de plusieurs fichiers à la fois
    signatureInput.setAttribute('multiple', 'multiple');

    // Clic sur la zone → ouvrir le sélecteur
    uploadArea.addEventListener('click', () => {
        if (uploadedSignatures.length < 5) {
            signatureInput.click();
        }
    });

    // ✅ Changement de fichier → traiter TOUS les fichiers sélectionnés
    signatureInput.addEventListener('change', async (e) => {
        const files = Array.from(e.target.files);
        if (!files.length) return;
        await handleMultipleFiles(files);
        signatureInput.value = ''; // reset pour permettre re-sélection
    });

    // Drag over
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (uploadedSignatures.length < 5) {
            uploadArea.classList.add('drag-over');
        }
    });

    uploadArea.addEventListener('dragleave', (e) => {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('drag-over');
    });

    // ✅ Drop → traiter TOUS les fichiers droppés
    uploadArea.addEventListener('drop', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('drag-over');

        const files = Array.from(e.dataTransfer.files);
        if (files.length) {
            await handleMultipleFiles(files);
        }
    });
}

/* ============================================================
   TRAITEMENT DE PLUSIEURS FICHIERS EN SÉQUENCE
   ============================================================ */
async function handleMultipleFiles(files) {
    if (!currentClientId) {
        showNotification('Veuillez d\'abord créer le client', 'error');
        return;
    }

    const remaining = 5 - uploadedSignatures.length;
    if (remaining <= 0) {
        showNotification('Maximum 5 signatures atteint', 'error');
        return;
    }

    // Limiter au nombre restant autorisé
    const filesToProcess = files.slice(0, remaining);

    if (files.length > remaining) {
        showNotification(
            `Seulement ${remaining} signature(s) peuvent être ajoutées (maximum 5 au total)`,
            'warning'
        );
    }

    // Traiter chaque fichier séquentiellement
    let successCount = 0;
    for (const file of filesToProcess) {
        if (!isValidFile(file)) continue;
        const ok = await uploadSingleFile(file);
        if (ok) successCount++;
    }

    if (successCount > 0) {
        showNotification(`${successCount} signature(s) ajoutée(s) avec succès`, 'success');
    }
}

/* ============================================================
   UPLOAD D'UN SEUL FICHIER — retourne true/false
   ============================================================ */
async function uploadSingleFile(file) {
    showLoader(`Upload de ${file.name}...`);

    const formData = new FormData();
    formData.append('signature', file);

    try {
        const response = await fetch(`${API_URL}/clients/${currentClientId}/signatures`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        hideLoader();

        if (response.ok && data.success) {
            uploadedSignatures.push({
                id: data.signature_id,
                name: file.name,
                size: file.size
            });
            updateSignaturesList();
            return true;
        } else {
            console.error('Upload error for', file.name, ':', data);
            showNotification(
                `Erreur pour "${file.name}": ${data.message || 'Upload échoué'}`,
                'error'
            );
            return false;
        }
    } catch (error) {
        hideLoader();
        console.error('Upload exception:', error);
        showNotification(`Erreur réseau pour "${file.name}"`, 'error');
        return false;
    }
}

/* ============================================================
   CRÉATION CLIENT
   ============================================================ */
async function handleClientCreation(e) {
    e.preventDefault();
    e.stopPropagation();
    console.log('[ENROLL] Client creation form submitted');

    const formData = {
        first_name: document.getElementById('first-name').value.trim(),
        last_name: document.getElementById('last-name').value.trim(),
        email: document.getElementById('email').value.trim(),
        cin: document.getElementById('cin').value.trim()
    };

    console.log('[ENROLL] Form data:', formData);

    if (!formData.first_name || !formData.last_name) {
        showNotification('Veuillez remplir tous les champs', 'error');
        return;
    }

    if (!validateEmail(formData.email)) {
        showNotification('Email invalide', 'error');
        return;
    }

    showLoader('Création du compte client...');

    try {
        console.log('[ENROLL] Sending to:', `${API_URL}/clients`);
        const response = await fetch(`${API_URL}/clients`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        console.log('[ENROLL] Response status:', response.status);
        const data = await response.json();
        console.log('[ENROLL] Response data:', data);
        hideLoader();

        if (data.success) {
            currentClientId = data.client_id;
            showNotification(data.message, 'success');

            document.getElementById('client-info-section').style.display = 'none';
            document.getElementById('signatures-section').style.display = 'block';
            document.getElementById('signatures-section').scrollIntoView({ behavior: 'smooth' });

            uploadedSignatures.length = 0;
            updateSignaturesList();
        } else {
            showNotification(data.message || 'Erreur lors de la création', 'error');
        }
    } catch (error) {
        hideLoader();
        console.error('[ENROLL] Exception:', error);
        showNotification('Erreur lors de la création du client', 'error');
    }
}

/* ============================================================
   MISE À JOUR DE LA LISTE DES SIGNATURES
   ============================================================ */
function updateSignaturesList() {
    const count = uploadedSignatures.length;
    document.getElementById('sig-count').textContent = count;

    const progress = (count / 5) * 100;
    document.getElementById('signatures-progress').style.width = progress + '%';

    const list = document.getElementById('signatures-list');
    list.innerHTML = '';

    uploadedSignatures.forEach((sig, index) => {
        const item = document.createElement('div');
        item.className = 'signature-item';
        item.innerHTML = `
            <div class="sig-info">
                <span class="sig-number">${index + 1}</span>
                <div>
                    <p class="sig-name">${sig.name}</p>
                    <small>ID: ${sig.id}</small>
                </div>
            </div>
            <button type="button" class="btn-remove" onclick="removeSignature('${sig.id}')">
                <i class="fas fa-trash"></i>
            </button>
        `;
        list.appendChild(item);
    });

    document.getElementById('finish-btn').disabled = uploadedSignatures.length < 2;

    // Masquer/afficher zone upload + mettre à jour le hint
    const uploadSection = document.getElementById('upload-section');
    if (uploadSection) {
        if (count >= 5) {
            uploadSection.style.display = 'none';
        } else {
            uploadSection.style.display = 'block';
            const hint = uploadSection.querySelector('small');
            if (hint) {
                const remaining = 5 - count;
                hint.textContent = `PNG, JPG, GIF (Max 5MB) — vous pouvez sélectionner jusqu'à ${remaining} fichier(s)`;
            }
        }
    }
}

/* ============================================================
   SUPPRESSION SIGNATURE
   ============================================================ */
async function removeSignature(sigId) {
    showLoader('Suppression...');

    try {
        const response = await fetch(
            `${API_URL}/clients/${currentClientId}/signatures/${sigId}`,
            { method: 'DELETE' }
        );
        hideLoader();

        if (response.ok || response.status === 404) {
            const index = uploadedSignatures.findIndex(s => s.id === sigId);
            if (index > -1) {
                uploadedSignatures.splice(index, 1);
                updateSignaturesList();
                showNotification('Signature supprimée', 'success');
            }
        } else {
            const data = await response.json();
            showNotification(data.message || 'Erreur suppression', 'error');
        }
    } catch (error) {
        hideLoader();
        const index = uploadedSignatures.findIndex(s => s.id === sigId);
        if (index > -1) {
            uploadedSignatures.splice(index, 1);
            updateSignaturesList();
        }
    }
}

/* ============================================================
   NAVIGATION
   ============================================================ */
function goBackToClientInfo() {
    document.getElementById('client-info-section').style.display = 'block';
    document.getElementById('signatures-section').style.display = 'none';
}

/* ============================================================
   FINALISATION
   ============================================================ */
async function finishEnrollment() {
    if (uploadedSignatures.length < 2) {
        showNotification('Minimum 2 signatures requises', 'error');
        return;
    }

    showLoader('Finalisation de l\'enrôlement...');

    try {
        const response = await fetch(`${API_URL}/clients/${currentClientId}`);
        const data = await response.json();
        hideLoader();

        if (data.success) {
            const client = data.client;
            document.getElementById('signatures-section').style.display = 'none';

            const successSection = document.getElementById('success-section');
            successSection.style.display = 'block';

            document.getElementById('success-message').innerHTML = `
                <strong>${client.first_name} ${client.last_name}</strong> a été enrôlé avec succès!<br>
                <small>ID Client: ${client.id}</small><br>
                <small>Signatures enregistrées: ${client.signatures_count}</small>
            `;

            successSection.scrollIntoView({ behavior: 'smooth' });
        } else {
            showNotification(data.message || 'Erreur finalisation', 'error');
        }
    } catch (error) {
        hideLoader();
        showNotification('Erreur lors de la finalisation', 'error');
    }
}

/* ============================================================
   STYLES
   ============================================================ */
const style = document.createElement('style');
style.textContent = `
    .upload-area {
        cursor: pointer;
        transition: all 0.3s ease;
        border: 2px dashed #0066cc;
        padding: 2rem;
        text-align: center;
        border-radius: 8px;
    }
    .upload-area:hover,
    .upload-area.drag-over {
        border-color: #0044aa;
        background: #e8f4f8;
        transform: scale(1.01);
    }
    .signature-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem;
        background: #f5f7fa;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        border-left: 4px solid #0066cc;
    }
    .sig-info { display: flex; align-items: center; gap: 1rem; }
    .sig-number {
        display: inline-flex; align-items: center; justify-content: center;
        width: 2.5rem; height: 2.5rem; background: #0066cc; color: white;
        border-radius: 50%; font-weight: bold; flex-shrink: 0;
    }
    .sig-name { margin: 0; font-weight: 600; }
    .sig-info small { display: block; color: #6c757d; margin-top: 0.25rem; }
    .btn-remove {
        background: #dc3545; color: white; border: none;
        padding: 0.5rem 1rem; border-radius: 4px;
        cursor: pointer; transition: all 0.3s ease;
    }
    .btn-remove:hover { background: #c82333; }
    .progress-container {
        width: 100%; height: 10px; background: #e0e0e0;
        border-radius: 10px; overflow: hidden; margin-bottom: 1rem;
    }
    .progress-bar {
        height: 100%;
        background: linear-gradient(90deg, #0066cc, #00a8e8);
        transition: width 0.3s ease;
    }
    .progress-text { text-align: center; color: #6c757d; margin-bottom: 1rem; }
    .success-card {
        text-align: center; padding: 3rem 2rem;
        background: linear-gradient(135deg, #f5f7fa 0%, #e8f4f8 100%);
    }
    .success-icon { font-size: 3rem; color: #28a745; margin-bottom: 1rem; }
    .success-card h3 { color: #28a745; font-size: 1.8rem; margin-bottom: 0.5rem; }
    .success-card p { color: #6c757d; margin-bottom: 1.5rem; }
`;
document.head.appendChild(style);

console.log('✓ Enroll.js (multiple upload) chargé');