/* ============================================================
   PAGE GESTION CLIENTS
   ============================================================ */

let allClients = [];
let clientToDelete = null;
const API_URL = window.API_URL || (window.location.origin + '/api');

document.addEventListener('DOMContentLoaded', () => {
    setupClientsPage();
});

function setupClientsPage() {
    loadClients();
    
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', filterClients);
    }
    
    const searchBtn = document.getElementById('search-btn');
    if (searchBtn) {
        searchBtn.addEventListener('click', () => filterClients());
    }
    
    // Modal
    const modalClose = document.getElementById('modal-close');
    if (modalClose) {
        modalClose.addEventListener('click', closeModal);
    }
    
    const cancelDelete = document.getElementById('cancel-delete');
    if (cancelDelete) {
        cancelDelete.addEventListener('click', closeDeleteModal);
    }
    
    const confirmDelete = document.getElementById('confirm-delete');
    if (confirmDelete) {
        confirmDelete.addEventListener('click', confirmClientDelete);
    }
}

async function loadClients() {
    showLoader('Chargement des clients...');
    
    try {
        const response = await fetch(`${API_URL}/clients`);
        const data = await response.json();
        hideLoader();
        
        if (data.success) {
            allClients = data.clients;
            displayClients(allClients);
        } else {
            showNotification('Erreur chargement clients', 'error');
        }
    } catch (error) {
        hideLoader();
        console.error('Erreur:', error);
        showNotification('Erreur lors du chargement', 'error');
    }
}

function displayClients(clients) {
    const tbody = document.getElementById('clients-tbody');
    const emptyState = document.getElementById('empty-state');
    const totalClients = document.getElementById('total-clients');
    
    totalClients.textContent = clients.length;
    
    if (clients.length === 0) {
        tbody.innerHTML = '';
        emptyState.style.display = 'flex';
        return;
    }
    
    emptyState.style.display = 'none';
    tbody.innerHTML = '';
    
    clients.forEach(client => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><strong>${client.name}</strong></td>
            <td>${client.email}</td>
            <td>${client.cin}</td>
            <td>
                <span class="badge badge-primary">${client.signatures_count}</span>
            </td>
            <td>
                <span class="badge badge-info">${client.verifications_count}</span>
            </td>
            <td>
                <span class="badge ${client.status === 'active' ? 'badge-success' : 'badge-warning'}">
                    ${client.status}
                </span>
            </td>
            <td>${formatDate(client.created_at)}</td>
            <td>
                <button onclick="viewClientDetails('${client.id}')" class="btn-action" title="Voir détails">
                    <i class="fas fa-eye"></i>
                </button>
                <button onclick="deleteClientPrompt('${client.id}', '${client.name}')" class="btn-action btn-danger" title="Supprimer">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function filterClients() {
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    
    const filtered = allClients.filter(client => 
        client.name.toLowerCase().includes(searchTerm) ||
        client.email.toLowerCase().includes(searchTerm) ||
        client.cin.toLowerCase().includes(searchTerm)
    );
    
    displayClients(filtered);
}

async function viewClientDetails(clientId) {
    try {
        const response = await fetch(`${API_URL}/clients/${clientId}`);
        const data = await response.json();
        
        if (data.success) {
            const client = data.client;
            const modal = document.getElementById('client-modal');
            const modalBody = document.getElementById('modal-body');
            
            let sigsHTML = '';
            if (client.signatures && client.signatures.length > 0) {
                sigsHTML = '<ul>';
                client.signatures.forEach((sig, idx) => {
                    sigsHTML += `<li>Signature ${idx + 1}: ${formatDate(sig.added_at)}</li>`;
                });
                sigsHTML += '</ul>';
            } else {
                sigsHTML = '<p style="color: #6c757d;">Aucune signature</p>';
            }
            
            modalBody.innerHTML = `
                <div class="client-detail-content">
                    <div class="detail-row">
                        <span class="detail-label">ID</span>
                        <span class="detail-value">${client.id}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Nom Complet</span>
                        <span class="detail-value">${client.first_name} ${client.last_name}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Email</span>
                        <span class="detail-value">${client.email}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">CIN</span>
                        <span class="detail-value">${client.cin}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Statut</span>
                        <span class="detail-value">${client.status}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Vérifications</span>
                        <span class="detail-value">${client.verifications_count}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Authentifiées</span>
                        <span class="detail-value">${client.authentications_count}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Rejetées</span>
                        <span class="detail-value">${client.rejections_count}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Signatures de Référence (${client.signatures_count})</span>
                        ${sigsHTML}
                    </div>
                </div>
            `;
            
            modal.classList.add('show');
        }
    } catch (error) {
        console.error('Erreur:', error);
        showNotification('Erreur chargement détails', 'error');
    }
}

function closeModal() {
    const modal = document.getElementById('client-modal');
    modal.classList.remove('show');
}

function deleteClientPrompt(clientId, clientName) {
    clientToDelete = { id: clientId, name: clientName };
    
    const deleteModal = document.getElementById('delete-modal');
    deleteModal.classList.add('show');
}

function closeDeleteModal() {
    const deleteModal = document.getElementById('delete-modal');
    deleteModal.classList.remove('show');
    clientToDelete = null;
}

async function confirmClientDelete() {
    if (!clientToDelete) return;
    
    showLoader('Suppression en cours...');
    closeDeleteModal();
    
    try {
        console.log(`[DELETE] Suppression du client: ${clientToDelete.id}`);
        const response = await fetch(`${API_URL}/clients/${clientToDelete.id}`, {
            method: 'DELETE'
        });
        
        console.log(`[DELETE] Response status: ${response.status}`);
        const data = await response.json();
        console.log(`[DELETE] Response data:`, data);
        
        hideLoader();
        
        if (data.success) {
            console.log('[DELETE] Suppression réussie');
            showNotification(data.message, 'success');
            setTimeout(() => loadClients(), 500);
        } else {
            console.error('[DELETE] Suppression échouée:', data.message);
            showNotification(data.message || 'Erreur lors de la suppression', 'error');
        }
    } catch (error) {
        hideLoader();
        console.error('[DELETE] Exception:', error);
        showNotification(`Erreur: ${error.message}`, 'error');
    }
}

// CSS
const style = document.createElement('style');
style.textContent = `
    .search-card {
        margin-bottom: 2rem;
    }
    
    .search-container {
        display: flex;
        gap: 1rem;
        padding: 1.5rem;
    }
    
    .search-input {
        flex: 1;
        padding: 0.75rem 1rem;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        font-size: 1rem;
    }
    
    .search-input:focus {
        outline: none;
        border-color: #0066cc;
        box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.1);
    }
    
    .btn-action {
        background: none;
        border: none;
        color: #0066cc;
        cursor: pointer;
        font-size: 1rem;
        padding: 0.5rem;
        transition: all 0.3s ease;
        margin: 0 0.25rem;
    }
    
    .btn-action:hover {
        color: #0052a3;
        transform: scale(1.1);
    }
    
    .btn-action.btn-danger {
        color: #dc3545;
    }
    
    .btn-action.btn-danger:hover {
        color: #c82333;
    }
    
    .empty-state {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 3rem;
        text-align: center;
    }
    
    .empty-state i {
        font-size: 3rem;
        color: #6c757d;
        margin-bottom: 1rem;
    }
    
    .empty-state h3 {
        color: #212529;
    }
    
    .empty-state p {
        color: #6c757d;
        margin-bottom: 1rem;
    }
    
    .modal {
        display: none;
    }
    
    .modal.show {
        display: flex !important;
    }
    
    .modal-danger {
        max-width: 400px;
    }
    
    .client-detail-content {
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }
    
    .detail-row {
        padding: 1rem;
        background: #f5f7fa;
        border-radius: 8px;
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
    }
    
    .detail-label {
        font-weight: 600;
        color: #6c757d;
    }
    
    .detail-value {
        color: #212529;
        font-weight: 500;
    }
    
    .detail-row ul {
        margin: 0;
        padding-left: 1.5rem;
    }
    
    .detail-row li {
        margin-bottom: 0.5rem;
    }
`;
document.head.appendChild(style);

console.log('✓ Clients.js chargé');
