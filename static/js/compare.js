/* compare.js */

document.addEventListener('DOMContentLoaded', () => {
    // Highlight the lowest unit price in each row of the compare matrix
    const matrixRows = document.querySelectorAll('.compare-row');
    
    matrixRows.forEach(row => {
        const cells = row.querySelectorAll('.price-cell');
        let lowestPrice = Infinity;
        let lowestCell = null;

        cells.forEach(cell => {
            const price = parseFloat(cell.dataset.price);
            if (!isNaN(price) && price > 0 && price < lowestPrice) {
                lowestPrice = price;
                lowestCell = cell;
            }
        });

        if (lowestCell) {
            lowestCell.classList.add('badge--success');
            lowestCell.style.fontWeight = 'bold';
        }
    });
});
