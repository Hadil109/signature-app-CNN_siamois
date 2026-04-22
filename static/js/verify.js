/* ============================================================
   PAGE VÉRIFICATION — VERSION CORRIGÉE
   ============================================================ */

const VERIFY_API_URL = window.API_URL || (window.location.origin + '/api');

let selectedVerifyFile = null;

// ============================================================
// UTILITAIRES
// ============================================================
function _vf_showLoader() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.style.display = 'flex';
}

function _vf_hideLoader() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.style.display = 'none';
}

function _vf_showError(message) {
    const errEl = document.getElementById('error-msg');
    if (errEl) {
        errEl.textContent = message;
        errEl.style.display = 'block';
        setTimeout(() => { errEl.style.display = 'none'; }, 5000);
    }
}

function _vf_isValidFile(file) {
    const validExtensions = ['png', 'jpg', 'jpeg', 'gif', 'bmp'];
    const maxSize = 5 * 1024 * 1024;
    const extension = file.name.split('.').pop().toLowerCase();
    if (!validExtensions.includes(extension)) {
        _vf_showError('Format non autorisé (PNG, JPG, GIF, BMP uniquement)');
        return false;
    }
    if (file.size > maxSize) {
        _vf_showError('Fichier trop volumineux (maximum 5 MB)');
        return false;
    }
    return true;
}

// ============================================================
// INITIALISATION
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('[VERIFY] DOMContentLoaded');
    loadClientsForVerify();
    setupClientSelect();
    setupFileInput();
    setupForm();

    const newVerifyBtn = document.getElementById('new-verify-btn');
    if (newVerifyBtn) newVerifyBtn.addEventListener('click', resetVerifyForm);
});

// ============================================================
// CHARGEMENT CLIENTS
// ============================================================
async function loadClientsForVerify() {
    const selectEl = document.getElementById('client-select');
    if (!selectEl) return;

    selectEl.innerHTML = '<option value="">Chargement...</option>';
    selectEl.disabled = true;

    try {
        const response = await fetch(`${VERIFY_API_URL}/clients`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();

        selectEl.innerHTML = '<option value="">— Sélectionnez un client —</option>';
        selectEl.disabled = false;

        if (data.success && data.clients && data.clients.length > 0) {
            data.clients.forEach(client => {
                const option = document.createElement('option');
                option.value = client.id;
                const name = client.name || `${client.first_name} ${client.last_name}`;
                const sigs = client.signatures_count ?? 0;
                option.textContent = `${name} — ${client.cin || client.email}`;

                option.dataset.name  = name;
                option.dataset.email = client.email || '';
                option.dataset.cin   = client.cin || '';
                option.dataset.sigs  = sigs;

                if (sigs === 0) {
                    option.textContent += ' (aucune signature)';
                    option.style.color = '#94a3b8';
                }
                selectEl.appendChild(option);
            });
            console.log(`[VERIFY] ${data.clients.length} client(s) chargé(s)`);
        } else {
            selectEl.innerHTML = '<option value="">Aucun client enrôlé</option>';
        }

    } catch (error) {
        console.error('[VERIFY] Erreur chargement clients:', error);
        selectEl.innerHTML = '<option value="">Erreur de chargement</option>';
        selectEl.disabled = false;
        _vf_showError('Impossible de charger la liste des clients');
    }
}

// ============================================================
// AFFICHAGE INFOS CLIENT + AFFICHAGE CARTE UPLOAD
// FIX: client-info avait display:none dans le HTML, on le gère ici
// ============================================================
function setupClientSelect() {
    const selectEl   = document.getElementById('client-select');
    const infoBox    = document.getElementById('client-info');
    const uploadCard = document.getElementById('upload-card');

    if (!selectEl) return;

    selectEl.addEventListener('change', () => {
        const opt = selectEl.options[selectEl.selectedIndex];

        if (!opt || !opt.value) {
            // Cacher les deux panneaux
            if (infoBox)    { infoBox.style.display = 'none'; }
            if (uploadCard) { uploadCard.style.display = 'none'; }
            return;
        }

        const sigs = parseInt(opt.dataset.sigs || '0');

        // Afficher la boîte d'info
        if (infoBox) {
            infoBox.style.display = 'block';
            infoBox.innerHTML = `
                <strong>${opt.dataset.name || ''}</strong><br>
                <span style="color:var(--txt-mid, #94a3b8);">Email : ${opt.dataset.email || '—'}</span><br>
                <span style="color:var(--txt-mid, #94a3b8);">CIN : ${opt.dataset.cin || '—'}</span><br>
                <span style="color:${sigs > 0 ? '#5cdb95' : '#f87171'}; font-weight:600;">
                    ${sigs} signature(s) de référence
                </span>
            `;
        }

        // Afficher la carte d'upload seulement si le client a des signatures
        if (uploadCard) {
            if (sigs > 0) {
                uploadCard.style.display = 'block';
                uploadCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            } else {
                uploadCard.style.display = 'none';
                _vf_showError('Ce client n\'a aucune signature de référence. Veuillez d\'abord l\'enrôler.');
            }
        }
    });
}

// ============================================================
// GESTION FICHIER
// FIX: suppression du double listener click sur uploadArea
// La zone est déjà dans un <label for="signature-file">, donc le
// navigateur ouvre nativement le picker → on NE rebranche PAS click.
// On gère uniquement drag & drop ici.
// ============================================================
function setupFileInput() {
    const fileInput   = document.getElementById('signature-file');
    const uploadArea  = document.getElementById('verify-upload-area');
    const previewArea = document.getElementById('file-preview');

    if (!fileInput) {
        console.error('[VERIFY] #signature-file introuvable');
        return;
    }

    // Sélection via le file picker natif (déclenché par le <label> parent)
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) handleFileSelect(file, previewArea, uploadArea);
    });

    // Drag & drop uniquement — PAS de listener click supplémentaire
    if (uploadArea) {
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            e.stopPropagation();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            e.stopPropagation();
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            e.stopPropagation();
            uploadArea.classList.remove('drag-over');
            const file = e.dataTransfer.files[0];
            if (file) handleFileSelect(file, previewArea, uploadArea);
        });
    }
}

function handleFileSelect(file, previewArea, uploadArea) {
    if (!_vf_isValidFile(file)) return;

    selectedVerifyFile = file;
    console.log('[VERIFY] Fichier sélectionné:', file.name, `(${(file.size / 1024).toFixed(1)} KB)`);

    // Aperçu image
    if (previewArea) {
        const reader = new FileReader();
        reader.onload = (ev) => {
            previewArea.innerHTML = `
                <div class="file-preview">
                    <img src="${ev.target.result}" alt="Aperçu signature" style="max-width:100%;max-height:200px;border-radius:8px;display:block;margin:0 auto 0.75rem;">
                    <div class="file-name" style="font-size:0.75rem;color:var(--txt-muted,#94a3b8);text-align:center;">
                        <i class="fas fa-file-image" style="color:#1a56db;"></i>
                        ${file.name} &nbsp;·&nbsp; ${(file.size / 1024).toFixed(1)} KB
                        &nbsp;<span style="color:#22c55e;font-weight:600;">✓ Prêt</span>
                    </div>
                </div>
            `;
        };
        reader.readAsDataURL(file);
    }

    // Feedback visuel sur la zone upload
    if (uploadArea) {
        uploadArea.style.borderColor = '#22c55e';
        uploadArea.style.background  = 'rgba(34,197,94,0.06)';
        const icon = uploadArea.querySelector('i');
        const p    = uploadArea.querySelector('p');
        const sm   = uploadArea.querySelector('small');
        if (icon) { icon.className = 'fas fa-check-circle'; icon.style.color = '#22c55e'; }
        if (p)    p.innerHTML = `<strong style="color:#22c55e;">${file.name}</strong>`;
        if (sm)   sm.textContent = `${(file.size / 1024).toFixed(1)} KB — prêt pour vérification`;
    }
}

// ============================================================
// SOUMISSION FORMULAIRE
// ============================================================
function setupForm() {
    const form = document.getElementById('verify-form');
    if (!form) {
        console.error('[VERIFY] #verify-form introuvable');
        return;
    }
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        await handleVerification();
    });
}

async function handleVerification() {
    const selectEl = document.getElementById('client-select');

    if (!selectEl || !selectEl.value) {
        _vf_showError('Veuillez sélectionner un client');
        return;
    }
    if (!selectedVerifyFile) {
        _vf_showError('Veuillez sélectionner une image de signature');
        return;
    }

    const clientId = selectEl.value;
    _vf_showLoader();

    const formData = new FormData();
    formData.append('client_id', clientId);
    formData.append('signature', selectedVerifyFile);

    try {
        console.log('[VERIFY] POST /api/verify — client:', clientId);
        const response = await fetch(`${VERIFY_API_URL}/verify`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        console.log('[VERIFY] Résultat:', data);
        _vf_hideLoader();

        if (data.success) {
            displayVerifyResult(data);
        } else {
            _vf_showError(data.message || 'Erreur lors de la vérification');
        }

    } catch (error) {
        _vf_hideLoader();
        console.error('[VERIFY] Exception:', error);
        _vf_showError('Erreur réseau — vérifiez que le serveur est démarré');
    }
}

// ============================================================
// AFFICHAGE DU RÉSULTAT
// Utilise les champs normalisés par app.py :
//   is_authentic, similarity_score, threshold, comparisons_count
// Score correct : dot product sur embeddings L2-normalisés (= cosine)
// Seuil : 0.76 (issu de verification_config.json)
// Décision : is_authentic = (score >= threshold)
// ============================================================
function displayVerifyResult(data) {
    const isAuthentic  = data.is_authentic === true;
    const scoreRaw     = typeof data.similarity_score === 'number' ? data.similarity_score : 0;

    // Le score est déjà en [0,1] (cosine similarity sur vecteurs L2-normalisés)
    // On l'affiche en pourcentage pour la lisibilité
    const scorePct     = (scoreRaw * 100).toFixed(1);
    const threshold    = typeof data.threshold === 'number' ? data.threshold : 0.76;
    const thresholdPct = (threshold * 100).toFixed(1);
    const comparisons  = data.comparisons_count ?? '—';

    // Verdict banner
    const verdictBanner = document.getElementById('verdict-banner');
    if (verdictBanner) {
        verdictBanner.className = `verdict-banner ${isAuthentic ? 'authentic' : 'rejected'}`;
        verdictBanner.innerHTML = `
            <div class="verdict-icon">
                <i class="fas ${isAuthentic ? 'fa-check' : 'fa-times'}"></i>
            </div>
            <div>
                <div class="verdict-title">
                    ${isAuthentic ? 'Signature authentique' : 'Signature rejetée'}
                </div>
                <div class="verdict-sub">
                    ${isAuthentic
                        ? 'Correspond aux références enregistrées'
                        : 'Ne correspond pas aux références enregistrées'}
                </div>
            </div>
        `;
    }

    // Champs détails
    const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    set('result-verdict',     isAuthentic ? '✓ Authentique' : '✗ Rejetée');
    set('result-score',       `${scorePct}%`);
    set('result-threshold',   `${thresholdPct}%`);
    set('result-comparisons', comparisons);

    // Barre de score
    const scoreFill = document.getElementById('score-fill');
    if (scoreFill) {
        scoreFill.style.width = `${scorePct}%`;
        scoreFill.className   = `score-fill ${isAuthentic ? 'authentic' : 'rejected'}`;
    }

    // Marqueur de seuil
    const thresholdLine = document.getElementById('threshold-line');
    if (thresholdLine) {
        thresholdLine.style.cssText = `position: absolute; top: 0; left: ${thresholdPct}%; width: 0;`;
        thresholdLine.innerHTML = `
            <div style="position:absolute;top:-4px;left:0;width:3px;height:18px;background:#64748b;border-radius:2px;transform:translateX(-50%);"></div>
            <span style="position:absolute;top:-20px;left:0;font-size:10px;color:#64748b;font-weight:600;white-space:nowrap;transform:translateX(-50%);">Seuil ${thresholdPct}%</span>
        `;
    }

    const displayScore = document.getElementById('display-score');
    if (displayScore) displayScore.textContent = `Score : ${scorePct}%`;

    // Recommandation
    const recBox = document.getElementById('recommendation-box');
    if (recBox) {
        recBox.className = `recommendation-box ${isAuthentic ? 'authentic' : 'rejected'}`;
        recBox.innerHTML = isAuthentic
            ? `<i class="fas fa-check-circle"></i> <strong>Approuvée</strong> — La transaction peut être autorisée.`
            : `<i class="fas fa-exclamation-triangle"></i> <strong>Rejetée</strong> — Vérification manuelle recommandée avant toute autorisation.`;
    }

    // Afficher résultat, masquer placeholder
    const resultSection     = document.getElementById('result-section');
    const resultPlaceholder = document.getElementById('result-placeholder');
    if (resultSection)     resultSection.style.display = 'block';
    if (resultPlaceholder) resultPlaceholder.style.display = 'none';

    resultSection?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ============================================================
// RÉINITIALISATION
// ============================================================
function resetVerifyForm() {
    selectedVerifyFile = null;

    const fileInput   = document.getElementById('signature-file');
    const previewArea = document.getElementById('file-preview');
    const uploadArea  = document.getElementById('verify-upload-area');
    const uploadCard  = document.getElementById('upload-card');
    const infoBox     = document.getElementById('client-info');
    const selectEl    = document.getElementById('client-select');

    if (fileInput)   fileInput.value = '';
    if (previewArea) previewArea.innerHTML = '';

    if (uploadArea) {
        uploadArea.style.borderColor = '';
        uploadArea.style.background  = '';
        const icon = uploadArea.querySelector('i');
        const p    = uploadArea.querySelector('p');
        const sm   = uploadArea.querySelector('small');
        if (icon) { icon.className = 'fas fa-cloud-upload-alt'; icon.style.color = ''; }
        if (p)    p.innerHTML = 'Glissez-déposez ou <strong>cliquez pour parcourir</strong>';
        if (sm)   sm.textContent = 'PNG, JPG, GIF, BMP — max 5 MB';
    }

    // Cacher la carte upload et l'info client
    if (uploadCard) uploadCard.style.display = 'none';
    if (infoBox)    infoBox.style.display = 'none';

    // Réinitialiser le select
    if (selectEl) selectEl.value = '';

    const resultSection     = document.getElementById('result-section');
    const resultPlaceholder = document.getElementById('result-placeholder');
    if (resultSection)     resultSection.style.display = 'none';
    if (resultPlaceholder) resultPlaceholder.style.display = 'flex';

    loadClientsForVerify();
    document.getElementById('form-card')?.scrollIntoView({ behavior: 'smooth' });
    document.getElementById('verify-form-section')?.scrollIntoView({ behavior: 'smooth' });
}

console.log('✓ verify.js (corrigé v2) chargé');