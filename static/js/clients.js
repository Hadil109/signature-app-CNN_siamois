/* ============================================================
   CLIENTS.JS — Version finale stable
   Compatible avec l'API Flask /api/clients
   ============================================================ */

// URL de base de l’API (à adapter si votre backend utilise un préfixe différent)
const API_BASE = (() => {
    if (typeof window !== 'undefined' && window.API_URL) return window.API_URL;
    // Supposons que votre serveur Flask tourne sur le même origin
    return window.location.origin + '/api';
})();

console.log('🔧 API_BASE =', API_BASE);

let allClients = [];
let clientToDelete = null;   // { id, name }
let clientToEdit = null;

// ---------- Utilitaires d'affichage ----------
function showSuccess(message) {
    const el = document.getElementById('success-msg');
    if (el) {
        const span = el.querySelector('span');
        if (span) span.textContent = message;
        el.style.display = 'flex';
        setTimeout(() => el.style.display = 'none', 4000);
    }
}

function showError(message) {
    const el = document.getElementById('error-msg');
    if (el) {
        const span = el.querySelector('span');
        if (span) span.textContent = message;
        el.style.display = 'flex';
        setTimeout(() => el.style.display = 'none', 5000);
    }
    console.error('❌', message);
}

function showLoader(msg = 'Chargement...') {
    let loader = document.getElementById('loading-overlay');
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'loading-overlay';
        loader.innerHTML = '<div class="spinner"></div><p id="loader-msg"></p>';
        document.body.appendChild(loader);
    }
    const p = document.getElementById('loader-msg');
    if (p) p.textContent = msg;
    loader.style.display = 'flex';
}

function hideLoader() {
    const loader = document.getElementById('loading-overlay');
    if (loader) loader.style.display = 'none';
}

function formatDate(dateStr) {
    if (!dateStr) return '—';
    try {
        return new Date(dateStr).toLocaleDateString('fr-FR', {
            year: 'numeric', month: '2-digit', day: '2-digit',
            hour: '2-digit', minute: '2-digit'
        });
    } catch(e) {
        return dateStr;
    }
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

function getInitials(name) {
    if (!name) return '??';
    return name.split(' ').map(w => w[0] || '').join('').toUpperCase().slice(0,2);
}

// ---------- Affichage du tableau ----------
function displayClients(clients) {
    const tbody = document.getElementById('clients-tbody');
    const emptyState = document.getElementById('empty-state');

    if (!tbody) {
        console.error('❌ #clients-tbody introuvable');
        return;
    }

    if (!clients || clients.length === 0) {
        tbody.innerHTML = '';
        if (emptyState) emptyState.style.display = 'block';
        return;
    }

    if (emptyState) emptyState.style.display = 'none';
    tbody.innerHTML = '';

    clients.forEach(client => {
        const id = client.id || client._id;
        const name = client.name || `${client.first_name || ''} ${client.last_name || ''}`.trim() || 'Sans nom';
        const email = client.email || '—';
        const cin = client.cin || '—';
        const sigs = client.signatures_count ?? 0;
        const verifs = client.verifications_count ?? 0;
        const status = client.status || 'active';
        const createdAt = client.created_at || client.createdAt || client.date_joined;

        let pillClass = 'pill-active';
        let pillLabel = 'Actif';
        if (status === 'pending') {
            pillClass = 'pill-pending';
            pillLabel = 'En attente';
        } else if (status === 'inactive') {
            pillClass = 'pill-inactive';
            pillLabel = 'Inactif';
        }

        const row = document.createElement('tr');
        row.innerHTML = `
            <td>
                <div class="client-cell">
                    <div class="client-avatar">${getInitials(name)}</div>
                    <div>
                        <div class="client-name">${escapeHtml(name)}</div>
                        <div class="client-id">${escapeHtml(id)}</div>
                    </div>
                </div>
            </td>
            <td>${escapeHtml(email)}</td>
            <td>${escapeHtml(cin)}</td>
            <td><span class="sig-count"><i class="fas fa-pen-nib"></i> ${sigs}</span></td>
            <td>${verifs}</td>
            <td><span class="pill ${pillClass}">${pillLabel}</span></td>
            <td>${formatDate(createdAt)}</td>
            <td>
                <div class="actions-cell">
                    <button class="btn btn-outline btn-sm" onclick="viewClientDetails('${id}')" title="Détails">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-secondary btn-sm" onclick="openEditClientModal('${id}')" title="Modifier">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-danger btn-sm" onclick="deleteClientPrompt('${id}', '${escapeHtml(name).replace(/'/g, "\\'")}')" title="Supprimer">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// ---------- Chargement des clients ----------
async function loadClients() {
    showLoader('Chargement des clients...');
    try {
        const response = await fetch(`${API_BASE}/clients`);
        console.log('📡 GET /clients - Status:', response.status);
        const data = await response.json();
        console.log('📦 Données reçues:', data);
        hideLoader();

        if (data.success && Array.isArray(data.clients)) {
            allClients = data.clients;
            displayClients(allClients);
        } else {
            console.warn('Format inattendu:', data);
            showError('Erreur de format des données.');
            displayClients([]);
        }
    } catch (error) {
        hideLoader();
        console.error('❌ Erreur chargement:', error);
        showError(`Erreur réseau : ${error.message}`);
        displayClients([]);
    }
}

// ---------- Filtre ----------
function filterClients() {
    const term = (document.getElementById('search-input')?.value || '').toLowerCase().trim();
    if (!term) {
        displayClients(allClients);
        return;
    }
    const filtered = allClients.filter(c => {
        const name = (c.name || `${c.first_name} ${c.last_name}`).toLowerCase();
        const email = (c.email || '').toLowerCase();
        const cin = (c.cin || '').toLowerCase();
        return name.includes(term) || email.includes(term) || cin.includes(term);
    });
    displayClients(filtered);
}

// ---------- Détails client ----------
async function viewClientDetails(clientId) {
    try {
        showLoader('Chargement des détails...');
        const response = await fetch(`${API_BASE}/clients/${clientId}`);
        const data = await response.json();
        hideLoader();

        if (!data.success) {
            showError(data.message || 'Erreur chargement détails');
            return;
        }

        const client = data.client;
        const name = client.name || `${client.first_name} ${client.last_name}`;
        const modalBody = document.getElementById('modal-body');
        if (!modalBody) return;

        let sigsHtml = '<div class="signature-list"><p>Aucune signature</p></div>';
        if (client.signatures && client.signatures.length) {
            sigsHtml = `<div class="signature-list">
                ${client.signatures.map((sig, i) => `
                    <div class="signature-item">
                        <span><i class="fas fa-pen-nib"></i> Signature ${i+1}</span>
                        <span>${formatDate(sig.added_at || sig.created_at)}</span>
                    </div>
                `).join('')}
            </div>`;
        }

        modalBody.innerHTML = `
            <div class="info-grid">
                <div class="info-item"><div class="info-label">ID</div><div class="info-value">${escapeHtml(client.id || client._id)}</div></div>
                <div class="info-item"><div class="info-label">Statut</div><div class="info-value"><span class="pill ${client.status === 'active' ? 'pill-active' : 'pill-inactive'}">${client.status === 'active' ? 'Actif' : 'Inactif'}</span></div></div>
                <div class="info-item"><div class="info-label">Email</div><div class="info-value">${escapeHtml(client.email || '—')}</div></div>
                <div class="info-item"><div class="info-label">CIN</div><div class="info-value">${escapeHtml(client.cin || '—')}</div></div>
                <div class="info-item"><div class="info-label">Signatures</div><div class="info-value">${client.signatures_count ?? 0}</div></div>
                <div class="info-item"><div class="info-label">Vérifications</div><div class="info-value">${client.verifications_count ?? 0}</div></div>
                <div class="info-item"><div class="info-label">Authentifiées</div><div class="info-value" style="color:#5cdb95;">${client.authentications_count ?? 0}</div></div>
                <div class="info-item"><div class="info-label">Rejetées</div><div class="info-value" style="color:#f87171;">${client.rejections_count ?? 0}</div></div>
            </div>
            <div><div class="info-label">Signatures de référence</div>${sigsHtml}</div>
        `;

        document.getElementById('client-modal')?.classList.add('open');
    } catch (error) {
        hideLoader();
        console.error('viewClientDetails error:', error);
        showError('Erreur réseau lors du chargement des détails');
    }
}

function closeClientModal() {
    document.getElementById('client-modal')?.classList.remove('open');
}

// ---------- SUPPRESSION CLIENT (CORRIGÉE) ----------
function deleteClientPrompt(clientId, clientName) {
    if (!clientId) {
        showError('Identifiant client invalide');
        return;
    }
    // Stocker l'objet client à supprimer
    clientToDelete = { id: String(clientId), name: clientName };
    const msgP = document.querySelector('#delete-modal .modal-body p');
    if (msgP) {
        msgP.innerHTML = `Êtes-vous sûr de vouloir supprimer <strong>${escapeHtml(clientName)}</strong> ? Cette action est irréversible et supprimera toutes ses signatures.`;
    }
    document.getElementById('delete-modal')?.classList.add('open');
}

function closeDeleteModal() {
    document.getElementById('delete-modal')?.classList.remove('open');
    // Ne pas réinitialiser clientToDelete ici, car confirmDelete va le faire après traitement
    // On évite de perdre la référence avant la confirmation.
}

async function confirmClientDelete() {
    // Vérification stricte
    if (!clientToDelete || !clientToDelete.id) {
        showError('Aucun client sélectionné pour la suppression. Veuillez réessayer.');
        console.error('❌ clientToDelete est null ou invalide', clientToDelete);
        closeDeleteModal();
        return;
    }

    // Fermer la modale immédiatement pour éviter double clic
    closeDeleteModal();
    showLoader('Suppression en cours...');

    try {
        const url = `${API_BASE}/clients/${clientToDelete.id}`;
        console.log('🗑️ DELETE →', url);
        const response = await fetch(url, { method: 'DELETE' });
        console.log('📡 Statut HTTP:', response.status);

        let data;
        try {
            data = await response.json();
        } catch(e) {
            console.error('Erreur parsing JSON:', e);
            data = { success: false, message: 'Réponse serveur invalide' };
        }
        console.log('📦 Réponse JSON:', data);
        hideLoader();

        if (response.ok && data.success === true) {
            showSuccess(data.message || 'Client supprimé avec succès');
            // Recharger la liste des clients
            await loadClients();
        } else {
            const msg = data.message || `Erreur HTTP ${response.status} - Impossible de supprimer le client`;
            showError(msg);
        }
    } catch (error) {
        hideLoader();
        console.error('❌ Erreur lors du fetch DELETE :', error);
        showError(`Erreur réseau : ${error.message}. Vérifiez la console et l'URL de l'API.`);
    } finally {
        // Nettoyer la variable après tentative, qu'elle ait réussi ou échoué
        clientToDelete = null;
    }
}

// ---------- Édition client ----------
function openEditClientModal(clientId) {
    const client = allClients.find(c => (c.id || c._id) === clientId);
    if (!client) {
        showError('Client non trouvé');
        return;
    }
    clientToEdit = clientId;
    const name = client.name || `${client.first_name || ''} ${client.last_name || ''}`.trim();
    document.getElementById('edit-name').value = name;
    document.getElementById('edit-email').value = client.email || '';
    document.getElementById('edit-modal')?.classList.add('open');
}

function closeEditModal() {
    document.getElementById('edit-modal')?.classList.remove('open');
    document.getElementById('edit-form')?.reset();
    clientToEdit = null;
}

async function saveClientEdits() {
    if (!clientToEdit) return;
    const name = document.getElementById('edit-name').value.trim();
    const email = document.getElementById('edit-email').value.trim();
    if (!name || !email) {
        showError('Le nom et l\'email sont requis');
        return;
    }
    closeEditModal();
    showLoader('Enregistrement...');
    try {
        const response = await fetch(`${API_BASE}/clients/${clientToEdit}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email })
        });
        const data = await response.json();
        hideLoader();
        if (data.success) {
            showSuccess(data.message || 'Client modifié avec succès');
            loadClients();
        } else {
            showError(data.message || 'Erreur lors de la modification');
        }
    } catch (error) {
        hideLoader();
        console.error('Edit error:', error);
        showError('Erreur réseau lors de la modification');
    }
}

// ---------- Initialisation au chargement de la page ----------
document.addEventListener('DOMContentLoaded', () => {
    console.log('✅ clients.js chargé et prêt');
    loadClients();

    // Recherche
    const searchInput = document.getElementById('search-input');
    if (searchInput) searchInput.addEventListener('input', filterClients);
    const searchBtn = document.getElementById('search-btn');
    if (searchBtn) searchBtn.addEventListener('click', filterClients);

    // Fermeture modale détails
    document.getElementById('modal-close')?.addEventListener('click', closeClientModal);
    document.getElementById('modal-close-btn')?.addEventListener('click', closeClientModal);

    // Fermeture modale suppression
    document.getElementById('cancel-delete')?.addEventListener('click', closeDeleteModal);
    document.getElementById('confirm-delete')?.addEventListener('click', confirmClientDelete);

    // Fermeture modale édition
    document.getElementById('edit-modal-close')?.addEventListener('click', closeEditModal);
    document.getElementById('edit-modal-cancel')?.addEventListener('click', closeEditModal);
    document.getElementById('edit-modal-save')?.addEventListener('click', saveClientEdits);

    // Fermeture des modales en cliquant sur le fond
    const modals = ['client-modal', 'delete-modal', 'edit-modal'];
    modals.forEach(id => {
        const modal = document.getElementById(id);
        if (modal) {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) modal.classList.remove('open');
            });
        }
    });
});

// Exposer les fonctions nécessaires dans le scope global pour les onclick
window.viewClientDetails = viewClientDetails;
window.openEditClientModal = openEditClientModal;
window.deleteClientPrompt = deleteClientPrompt;