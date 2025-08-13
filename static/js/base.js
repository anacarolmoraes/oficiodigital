/**
 * OficioDigital - Base JavaScript
 * 
 * This file contains base JavaScript functionality for the OficioDigital application.
 * It handles common interactions like auto-dismissing alerts and initializing Bootstrap components.
 */

// Wait for the DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function(alert) {
        // Create the timeout to dismiss the alert
        setTimeout(function() {
            // Get the Bootstrap alert instance and hide it
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000); // 5 seconds
    });

    // Initialize all tooltips
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
    
    // Initialize all popovers
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    const popoverList = [...popoverTriggerList].map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));
    
    // Handle confirmation dialogs for dangerous actions
    const confirmForms = document.querySelectorAll('form[data-confirm]');
    confirmForms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            const message = this.getAttribute('data-confirm') || 'Tem certeza que deseja realizar esta ação?';
            if (!confirm(message)) {
                event.preventDefault();
            }
        });
    });
    
    // Add 'active' class to parent list item of active links in sidebar
    const currentPath = window.location.pathname;
    const sidebarLinks = document.querySelectorAll('.sidebar .nav-link');
    sidebarLinks.forEach(function(link) {
        if (currentPath.startsWith(link.getAttribute('href'))) {
            link.classList.add('active');
            // If inside a collapse, expand it
            const collapseParent = link.closest('.collapse');
            if (collapseParent) {
                const collapseId = collapseParent.id;
                const triggerButton = document.querySelector(`[data-bs-target="#${collapseId}"]`);
                if (triggerButton) {
                    triggerButton.classList.remove('collapsed');
                    triggerButton.setAttribute('aria-expanded', 'true');
                    const bsCollapse = new bootstrap.Collapse(collapseParent, {
                        toggle: false
                    });
                    bsCollapse.show();
                }
            }
        }
    });
    
    // Handle file input customization
    const fileInputs = document.querySelectorAll('.custom-file-input');
    fileInputs.forEach(function(input) {
        input.addEventListener('change', function(e) {
            const fileName = this.files[0]?.name || 'Nenhum arquivo selecionado';
            const nextSibling = this.nextElementSibling;
            if (nextSibling && nextSibling.classList.contains('custom-file-label')) {
                nextSibling.textContent = fileName;
            }
        });
    });
});

/**
 * Utility function to format dates in Brazilian format
 * @param {Date|string} date - The date to format
 * @returns {string} Formatted date string (DD/MM/YYYY)
 */
function formatDateBR(date) {
    const d = new Date(date);
    return d.toLocaleDateString('pt-BR');
}

/**
 * Utility function to format currency in Brazilian Real
 * @param {number} value - The value to format
 * @returns {string} Formatted currency string
 */
function formatCurrencyBRL(value) {
    return new Intl.NumberFormat('pt-BR', { 
        style: 'currency', 
        currency: 'BRL' 
    }).format(value);
}
