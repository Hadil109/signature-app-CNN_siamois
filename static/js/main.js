/* ============================================================
   UTILITAIRES GLOBAUX
   ============================================================ */

// API Base URL
window.API_URL = window.location.origin + '/api';
const API_URL = window.API_URL;

/**
 * Affiche une notification
 */
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.style.position = 'fixed';
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '3000';
    notification.style.maxWidth = '400px';
    notification.innerHTML = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

/**
 * Récupère les statistiques du système
 */
async function loadStatistics() {
    try {
        const response = await fetch(`${API_URL}/statistics`);
        const data = await response.json();
        
        if (data.success) {
            const stats = data.statistics;
            
            // Mettre à jour tous les éléments
            const statElements = {
                'stat-clients': stats.total_clients,
                'kpi-clients': stats.active_clients,
                'stat-signatures': stats.total_signatures,
                'kpi-signatures': stats.total_signatures,
                'stat-verifications': stats.total_verifications,
                'kpi-verifications': stats.total_verifications,
                'stat-status': stats.system_status === 'OPERATIONAL' ? '✓ En Ligne' : '✗ Hors Ligne',
                'kpi-status': stats.system_status === 'OPERATIONAL' ? 'En Ligne' : 'Hors Ligne'
            };
            
            for (const [id, value] of Object.entries(statElements)) {
                const element = document.getElementById(id);
                if (element) {
                    element.textContent = value;
                }
            }
        }
    } catch (error) {
        console.error('Erreur chargement stats:', error);
    }
}

/**
 * Charge les statistiques au chargement de la page
 */
document.addEventListener('DOMContentLoaded', () => {
    loadStatistics();
    
    // Actualiser chaque 10 secondes
    setInterval(loadStatistics, 10000);
});

/**
 * Formate une date
 */
function formatDate(dateString) {
    const options = {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(dateString).toLocaleDateString('fr-FR', options);
}

/**
 * Valide une adresse email
 */
function validateEmail(email) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return regex.test(email);
}

/**
 * Vérifie si un fichier est autorisé
 */
function isValidFile(file) {
    const validExtensions = ['png', 'jpg', 'jpeg', 'gif', 'bmp'];
    const maxSize = 5 * 1024 * 1024; // 5MB
    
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

/**
 * Configure le drag and drop
 */
function setupDragAndDrop(uploadAreaId, inputId = null) {
    const uploadArea = document.getElementById(uploadAreaId);
    const input = inputId ? document.getElementById(inputId) : null;
    
    if (!uploadArea) {
        console.error('setupDragAndDrop: uploadArea not found with id:', uploadAreaId);
        return;
    }
    
    if (!input) {
        console.error('setupDragAndDrop: input not found with id:', inputId);
        return;
    }
    
    // Make upload area clickable
    uploadArea.style.cursor = 'pointer';
    
    // 1. Click to open file picker - use addEventListener for reliability
    uploadArea.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopPropagation();
        input.click();
    });
    
    // 2. Drag and drop events
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.add('dragover');
        uploadArea.style.background = 'rgba(0, 102, 204, 0.15)';
    });
    
    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('dragover');
        uploadArea.style.background = '';
    });
    
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('dragover');
        uploadArea.style.background = '';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            input.files = files;
            input.dispatchEvent(new Event('change', { bubbles: true }));
        }
    });
}

/**
 * Affiche un loader
 */
function showLoader(message = 'Chargement...') {
    let loader = document.getElementById('loading-overlay');
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'loading-overlay';
        loader.className = 'loading-overlay';
        loader.innerHTML = '<div class="spinner"></div><p>' + message + '</p>';
        document.body.appendChild(loader);
    }
    loader.style.display = 'flex';
}

/**
 * Cache le loader
 */
function hideLoader() {
    const loader = document.getElementById('loading-overlay');
    if (loader) {
        loader.style.display = 'none';
    }
}

/**
 * Formate un score en pourcentage
 */
function formatScore(score) {
    return (score * 100).toFixed(1);
}

console.log('✓ Main.js chargé');
