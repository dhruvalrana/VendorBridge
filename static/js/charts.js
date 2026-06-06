/* charts.js */

window.initDashboardCharts = function(spendMonths, spendValues, categoryNames, categoryCounts) {
    // 1. Spend Chart (Bar)
    const spendCanvas = document.getElementById('dashboardSpendChart');
    if (spendCanvas) {
        const ctx = spendCanvas.getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: spendMonths,
                datasets: [{
                    label: 'Procurement Spend ($)',
                    data: spendValues,
                    backgroundColor: '#0F7173',
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    }

    // 2. Status/Category Chart (Doughnut)
    const categoryCanvas = document.getElementById('dashboardCategoryChart');
    if (categoryCanvas) {
        const ctx = categoryCanvas.getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: categoryNames,
                datasets: [{
                    data: categoryCounts,
                    backgroundColor: ['#0F7173', '#F4A261', '#2D9E6B', '#D64045', '#4B5468']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }
};

window.initReportsCharts = function(monthlySpendLabels, monthlySpendValues, vendorLabels, vendorValues) {
    // Reports monthly spend
    const spendCanvas = document.getElementById('reportsSpendChart');
    if (spendCanvas) {
        const ctx = spendCanvas.getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: monthlySpendLabels,
                datasets: [{
                    label: 'Monthly Invoiced Amount',
                    data: monthlySpendValues,
                    borderColor: '#0F7173',
                    backgroundColor: 'rgba(15, 113, 115, 0.1)',
                    fill: true,
                    tension: 0.3
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    }

    // Reports Top Vendors (Horizontal Bar)
    const vendorCanvas = document.getElementById('reportsVendorChart');
    if (vendorCanvas) {
        const ctx = vendorCanvas.getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            indexAxis: 'y',
            data: {
                labels: vendorLabels,
                datasets: [{
                    label: 'Total PO Value ($)',
                    data: vendorValues,
                    backgroundColor: '#F4A261',
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
};
