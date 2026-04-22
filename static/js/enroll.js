/* ============================================================
   PAGE ENRÔLEMENT — VERSION CORRIGÉE v2
   Corrections :
   1. Suppression du double déclenchement du file picker
      (le <label> ouvre déjà le picker nativement → on ne rebranche
       PAS un listener click sur uploadArea)
   2. Styles cohérents pour la liste des signatures (pas de chevauchement)
   ============================================================ */

const ENROLL_API_URL = window.API_URL || (window.location.origin + '/api');

let currentClientId = null;
const uploadedSignatures = [];

// ============================================================
// UTILITAIRES
// ============================================================
function _validateEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function _showLoader(msg) {
    let loader = document.getElementById('loading-overlay');
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'loading-overlay';
        loader.style.cssText = `
            position:fixed;inset:0;
            background:rgba(8,17,31,0.95);backdrop-filter:blur(8px);
            z-index:9999;display:flex;flex-direction:column;
            align-items:center;justify-content:center;gap:1rem;
        `;
        loader.innerHTML = `
            <div style="width:36px;height:36px;border:2px solid rgba(255,255,255,0.1);
                border-top-color:#c9a84c;border-radius:50%;
                animation:spin 0.8s linear infinite;"></div>
            <p style="font-size:0.82rem;color:rgba(255,255,255,0.5);letter-spacing:0.05em;">${msg}</p>
        `;
        document.body.appendChild(loader);
    }
    loader.style.display = 'flex';
    const p = loader.querySelector('p');
    if (p) p.textContent = msg;
}

function _hideLoader() {
    const loader = document.getElementById('loading-overlay');
    if (loader) loader.style.display = 'none';
}

function _showNotification(message, type = 'success') {
    const colors = {
        error:   { bg: 'rgba(248,113,113,0.12)', border: 'rgba(248,113,113,0.3)', text: '#f87171' },
        warning: { bg: 'rgba(201,168,76,0.12)',  border: 'rgba(201,168,76,0.3)',  text: '#e8c97a' },
        success: { bg: 'rgba(92,219,149,0.12)',  border: 'rgba(92,219,149,0.3)',  text: '#5cdb95' },
    };
    const c = colors[type] || colors.success;
    const n = document.createElement('div');
    n.style.cssText = `
        position:fixed;top:80px;right:20px;z-index:9998;
        max-width:380px;padding:0.9rem 1.25rem;border-radius:10px;
        background:${c.bg};border:1px solid ${c.border};color:${c.text};
        box-shadow:0 8px 24px rgba(0,0,0,0.3);font-size:0.82rem;
        font-family:'Syne',sans-serif;font-weight:500;
        animation:_notifIn 0.25s ease;
    `;
    n.innerHTML = message;
    document.body.appendChild(n);
    setTimeout(() => { n.style.opacity = '0'; n.style.transition = 'opacity 0.3s'; setTimeout(() => n.remove(), 300); }, 4000);
}

function _isValidFile(file) {
    const validExtensions = ['png', 'jpg', 'jpeg', 'gif', 'bmp'];
    const maxSize = 5 * 1024 * 1024;
    const ext = file.name.split('.').pop().toLowerCase();
    if (!validExtensions.includes(ext)) {
        _showNotification('Format non autorisé (PNG, JPG, GIF, BMP)', 'error');
        return false;
    }
    if (file.size > maxSize) {
        _showNotification('Fichier trop volumineux (max 5 MB)', 'error');
        return false;
    }
    return true;
}

// ============================================================
// INITIALISATION
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('[ENROLL] DOMContentLoaded');
    setupEnrollment();
});

function setupEnrollment() {
    const clientForm = document.getElementById('client-form');
    if (clientForm) {
        clientForm.removeEventListener('submit', handleClientCreation);
        clientForm.addEventListener('submit', handleClientCreation);
    } else {
        console.error('[ENROLL] #client-form introuvable');
    }

    const backBtn   = document.getElementById('back-btn');
    const finishBtn = document.getElementById('finish-btn');
    if (backBtn)   backBtn.addEventListener('click', goBackToClientInfo);
    if (finishBtn) finishBtn.addEventListener('click', finishEnrollment);

    setupUploadArea();
}

// ============================================================
// UPLOAD AREA
// FIX DOUBLE PICKER :
//   Le HTML a <label for="signature-input"> qui entoure uploadArea.
//   Le navigateur ouvre le picker nativement au clic sur le label.
//   → On NE rebranche PAS un addEventListener('click') sur uploadArea,
//     ce qui évitait d'ouvrir le picker deux fois.
//   → Seul le drag & drop est géré manuellement.
// ============================================================
function setupUploadArea() {
    const uploadArea     = document.getElementById('upload-area');
    const signatureInput = document.getElementById('signature-input');

    if (!uploadArea || !signatureInput) {
        console.warn('[ENROLL] upload-area ou signature-input introuvable');
        return;
    }

    signatureInput.setAttribute('multiple', 'multiple');

    // Changement de fichier(s) via le picker natif
    signatureInput.addEventListener('change', async (e) => {
        const files = Array.from(e.target.files);
        if (!files.length) return;
        await handleMultipleFiles(files);
        signatureInput.value = '';
    });

    // Drag & drop uniquement (PAS de listener click supplémentaire)
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (uploadedSignatures.length < 5) uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', (e) => {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('drag-over');
        const files = Array.from(e.dataTransfer.files);
        if (files.length) await handleMultipleFiles(files);
    });
}

// ============================================================
// TRAITEMENT MULTIPLE FICHIERS
// ============================================================
async function handleMultipleFiles(files) {
    if (!currentClientId) {
        _showNotification('Veuillez d\'abord créer le client (étape 1)', 'error');
        return;
    }
    const remaining = 5 - uploadedSignatures.length;
    if (remaining <= 0) {
        _showNotification('Maximum 5 signatures atteint', 'warning');
        return;
    }
    const filesToProcess = files.slice(0, remaining);
    if (files.length > remaining) {
        _showNotification(`Seulement ${remaining} signature(s) peuvent être ajoutées`, 'warning');
    }
    let successCount = 0;
    for (const file of filesToProcess) {
        if (!_isValidFile(file)) continue;
        const ok = await uploadSingleFile(file);
        if (ok) successCount++;
    }
    if (successCount > 0) {
        _showNotification(`${successCount} signature(s) ajoutée(s) avec succès`, 'success');
    }
}

// ============================================================
// UPLOAD FICHIER
// ============================================================
async function uploadSingleFile(file) {
    _showLoader(`Upload de ${file.name}…`);
    const formData = new FormData();
    formData.append('signature', file);

    try {
        const response = await fetch(`${ENROLL_API_URL}/clients/${currentClientId}/signatures`, {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        _hideLoader();

        if (response.ok && data.success) {
            uploadedSignatures.push({ id: data.signature_id, name: file.name, size: file.size });
            updateSignaturesList();
            return true;
        } else {
            _showNotification(`Erreur : ${data.message || 'Upload échoué'}`, 'error');
            return false;
        }
    } catch (error) {
        _hideLoader();
        console.error('[ENROLL] Upload exception:', error);
        _showNotification(`Erreur réseau pour "${file.name}"`, 'error');
        return false;
    }
}

// ============================================================
// CRÉATION CLIENT
// ============================================================
async function handleClientCreation(e) {
    e.preventDefault();
    e.stopPropagation();

    const firstName = document.getElementById('first-name')?.value.trim();
    const lastName  = document.getElementById('last-name')?.value.trim();
    const email     = document.getElementById('email')?.value.trim();
    const cin       = document.getElementById('cin')?.value.trim();

    if (!firstName || !lastName) { _showNotification('Prénom et nom requis', 'error'); return; }
    if (!email || !_validateEmail(email)) { _showNotification('Email invalide', 'error'); return; }
    if (!cin) { _showNotification('CIN requis', 'error'); return; }

    _showLoader('Création du compte client…');

    try {
        const response = await fetch(`${ENROLL_API_URL}/clients`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ first_name: firstName, last_name: lastName, email, cin })
        });
        const data = await response.json();
        _hideLoader();

        if (data.success) {
            currentClientId = data.client_id;
            _showNotification(data.message || 'Client créé avec succès !', 'success');

            document.getElementById('client-info-section').style.display = 'none';
            const sigSection = document.getElementById('signatures-section');
            if (sigSection) {
                sigSection.style.display = 'block';
                sigSection.scrollIntoView({ behavior: 'smooth' });
            }
            uploadedSignatures.length = 0;
            updateSignaturesList();
        } else {
            _showNotification(data.message || 'Erreur de création', 'error');
        }
    } catch (error) {
        _hideLoader();
        _showNotification('Erreur réseau — vérifiez que le serveur est démarré', 'error');
    }
}

// ============================================================
// LISTE DES SIGNATURES
// FIX CHEVAUCHEMENT :
//   - Suppression du style inline conflictuel hérité de enrollStyle
//   - Utilisation de CSS variables du thème
//   - Chaque ligne est un flex row bien structuré
// ============================================================
function updateSignaturesList() {
    const countEl      = document.getElementById('sig-count');
    const progressEl   = document.getElementById('signatures-progress');
    const listEl       = document.getElementById('signatures-list');
    const finishBtn    = document.getElementById('finish-btn');
    const uploadSection= document.getElementById('upload-section');
    const sigMinHint   = document.getElementById('sig-min-hint');

    const count = uploadedSignatures.length;

    // Compteur texte
    if (countEl) countEl.textContent = `${count} / 5 signatures`;
    if (progressEl) progressEl.style.width = ((count / 5) * 100) + '%';
    if (sigMinHint) sigMinHint.textContent = count >= 2 ? '✓ Minimum atteint' : 'Minimum 2 requis';
    if (finishBtn) finishBtn.disabled = count < 2;

    // Affichage zone upload
    if (uploadSection) {
        uploadSection.style.display = count >= 5 ? 'none' : 'block';
        const hint = uploadSection.querySelector('small');
        if (hint) hint.textContent = count >= 5
            ? 'Maximum atteint'
            : `PNG, JPG, GIF, BMP — max 5 MB (${5 - count} emplacement(s) restant(s))`;
    }

    // Liste des signatures uploadées
    if (!listEl) return;
    listEl.innerHTML = '';

    uploadedSignatures.forEach((sig, index) => {
        const item = document.createElement('div');
        // Utilisation d'une classe CSS définie ci-dessous — pas de style inline complex
        item.className = 'sig-item';
        item.innerHTML = `
            <div class="sig-item-left">
                <div class="sig-item-badge">${index + 1}</div>
                <div class="sig-item-info">
                    <div class="sig-item-name">${sig.name}</div>
                    <div class="sig-item-meta">${(sig.size / 1024).toFixed(1)} KB &nbsp;·&nbsp; ID: ${sig.id}</div>
                </div>
            </div>
            <button type="button" class="sig-item-remove" onclick="removeSignature('${sig.id}')" title="Supprimer">
                <i class="fas fa-trash-alt"></i>
            </button>
        `;
        listEl.appendChild(item);
    });
}

// ============================================================
// SUPPRESSION SIGNATURE
// ============================================================
async function removeSignature(sigId) {
    _showLoader('Suppression…');
    try {
        const response = await fetch(`${ENROLL_API_URL}/clients/${currentClientId}/signatures/${sigId}`, { method: 'DELETE' });
        _hideLoader();

        if (response.ok || response.status === 404) {
            const index = uploadedSignatures.findIndex(s => s.id === sigId);
            if (index > -1) {
                uploadedSignatures.splice(index, 1);
                updateSignaturesList();
                _showNotification('Signature supprimée', 'success');
            }
        } else {
            const data = await response.json().catch(() => ({}));
            _showNotification(data.message || 'Erreur suppression', 'error');
        }
    } catch (error) {
        _hideLoader();
        const index = uploadedSignatures.findIndex(s => s.id === sigId);
        if (index > -1) { uploadedSignatures.splice(index, 1); updateSignaturesList(); }
    }
}

// ============================================================
// NAVIGATION
// ============================================================
function goBackToClientInfo() {
    document.getElementById('client-info-section').style.display = 'block';
    document.getElementById('signatures-section').style.display  = 'none';
}

// ============================================================
// FINALISATION
// ============================================================
async function finishEnrollment() {
    if (uploadedSignatures.length < 2) {
        _showNotification('Minimum 2 signatures requises', 'error');
        return;
    }
    _showLoader('Finalisation…');
    try {
        const response = await fetch(`${ENROLL_API_URL}/clients/${currentClientId}`);
        const data = await response.json();
        _hideLoader();

        if (data.success) {
            const client = data.client;
            document.getElementById('signatures-section').style.display = 'none';
            const successSection = document.getElementById('success-section');
            const successMsg     = document.getElementById('success-message');
            if (successSection) {
                successSection.style.display = 'block';
                if (successMsg) {
                    successMsg.innerHTML = `
                        <strong>${client.first_name} ${client.last_name}</strong> a été enrôlé avec succès !<br>
                        <small style="color:var(--txt-muted,#94a3b8);">ID Client : ${client.id}</small><br>
                        <small style="color:var(--txt-muted,#94a3b8);">Signatures enregistrées : ${client.signatures_count}</small>
                    `;
                }
                successSection.scrollIntoView({ behavior: 'smooth' });
            }
        } else {
            _showNotification(data.message || 'Erreur de finalisation', 'error');
        }
    } catch (error) {
        _hideLoader();
        _showNotification('Erreur lors de la finalisation', 'error');
    }
}

// ============================================================
// STYLES — injectés une seule fois, cohérents avec le thème dark
// FIX CHEVAUCHEMENT : structure flex claire, pas de positions absolues
//   conflictuelles, tailles de texte explicites
// ============================================================
const _enrollStyle = document.createElement('style');
_enrollStyle.textContent = `
    @keyframes _notifIn { from { opacity:0; transform:translateX(20px); } to { opacity:1; transform:translateX(0); } }
    @keyframes spin      { to   { transform:rotate(360deg); } }

    /* Zone upload */
    .upload-area.drag-over {
        border-color: var(--gold, #c9a84c) !important;
        background: var(--gold-pale, rgba(201,168,76,0.12)) !important;
        transform: scale(1.01);
        transition: all 0.2s;
    }

    /* ── Liste des signatures uploadées ─────────────────── */
    #signatures-list {
        display: flex;
        flex-direction: column;
        gap: 0.6rem;
        margin-top: 1.25rem;
    }

    .sig-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: 0.75rem 1rem;
        background: var(--ink-3, #152540);
        border: 1px solid rgba(255,255,255,0.07);
        border-left: 3px solid var(--gold, #c9a84c);
        border-radius: 10px;
        min-height: 56px;           /* hauteur fixe pour éviter les débordements */
        box-sizing: border-box;
    }

    .sig-item-left {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        flex: 1;
        min-width: 0;               /* permet le text-overflow dans les enfants */
    }

    .sig-item-badge {
        flex-shrink: 0;
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background: var(--gold-pale, rgba(201,168,76,0.12));
        border: 1px solid var(--gold, #c9a84c);
        color: var(--gold-2, #e8c97a);
        font-size: 0.75rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .sig-item-info {
        flex: 1;
        min-width: 0;               /* nécessaire pour que overflow:hidden fonctionne */
        display: flex;
        flex-direction: column;
        gap: 0.15rem;
    }

    .sig-item-name {
        font-size: 0.82rem;
        font-weight: 600;
        color: var(--white, #fff);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .sig-item-meta {
        font-size: 0.68rem;
        color: var(--txt-muted, rgba(255,255,255,0.4));
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .sig-item-remove {
        flex-shrink: 0;
        width: 32px;
        height: 32px;
        border-radius: 8px;
        background: rgba(248,113,113,0.1);
        border: 1px solid rgba(248,113,113,0.25);
        color: #f87171;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.75rem;
        transition: all 0.2s;
    }

    .sig-item-remove:hover {
        background: rgba(248,113,113,0.2);
        border-color: rgba(248,113,113,0.5);
        transform: scale(1.05);
    }
`;
document.head.appendChild(_enrollStyle);

console.log('✓ enroll.js (corrigé v2 — double picker + chevauchement) chargé');