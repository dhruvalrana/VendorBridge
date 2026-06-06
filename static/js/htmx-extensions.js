/* htmx-extensions.js */

document.addEventListener('DOMContentLoaded', () => {
    // Add Django's CSRF token to all HTMX requests
    document.body.addEventListener('htmx:configRequest', (event) => {
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrfToken) {
            event.detail.headers['X-CSRFToken'] = csrfToken.value;
        }
    });

    // Handle toast messages dispatched via HTMX custom events
    document.body.addEventListener('showMessage', (event) => {
        const messageText = event.detail.value;
        const toastType = event.detail.type || 'info';
        
        const container = document.querySelector('.toast-container');
        if (container) {
            const toast = document.createElement('div');
            toast.className = `toast toast--${toastType}`;
            toast.innerHTML = `
                <div>${messageText}</div>
                <button class="toast-close">&times;</button>
            `;
            container.appendChild(toast);

            // Auto-dismiss
            setTimeout(() => {
                toast.style.opacity = '0';
                toast.style.transition = 'opacity 0.5s ease';
                setTimeout(() => toast.remove(), 500);
            }, 4000);

            toast.querySelector('.toast-close').addEventListener('click', () => {
                toast.remove();
            });
        }
    });
});
