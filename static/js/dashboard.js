/* ============================================================
   PAGE DASHBOARD
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
    loadDashboardData();
    
    const refreshBtn = document.getElementById('refresh-btn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadDashboardData);
    }
});

async function loadDashboardData() {
    try {
        const response = await fetch(`${API_URL}/statistics`);
        const data = await response.json();
        
        if (!data.success) {
            console.error('Erreur chargement données');
            return;
        }
        
        const stats = data.statistics;
        
        // Mettre à jour les KPIs
        updateKPI('kpi-clients', stats.active_clients);
        updateKPI('kpi-signatures', stats.total_signatures);
        updateKPI('kpi-verifications', stats.total_verifications);
        updateKPI('kpi-status', stats.system_status === 'OPERATIONAL' ? 'Online' : 'Offline');
        
        // Mettre à jour le résumé
        const clientsWithSigs = stats.active_clients > 0 ? 
            Math.ceil(stats.total_signatures / (stats.total_signatures / stats.active_clients)) : 0;
        
        document.getElementById('summary-complete').textContent = clientsWithSigs;
        document.getElementById('summary-pending').textContent = 
            Math.max(0, stats.active_clients - clientsWithSigs);
        
    } catch (error) {
        console.error('Erreur:', error);
    }
}

function updateKPI(elementId, value) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = value;
    }
}

console.log('✓ Dashboard.js chargé');
