/* invoice.js */

document.addEventListener('DOMContentLoaded', () => {
    // Print triggers
    const printBtn = document.getElementById('trigger-print');
    if (printBtn) {
        printBtn.addEventListener('click', () => {
            window.print();
        });
    }

    // Auto-trigger window.print if designated in query parameters or script variables
    if (window.autoPrintInvoice) {
        window.print();
    }
});
