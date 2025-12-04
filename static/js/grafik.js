document.addEventListener("DOMContentLoaded", function () {

    // --- 1. INISIALISASI CHART ---
    const ctx = document.getElementById('sensorChart');

    // SAFEGUARD: Data awal
    let chartData = window.myChartData || {};
    let myChart = null;

    if (ctx) {
        myChart = new Chart(ctx.getContext('2d'), {
            type: 'line',
            data: {
                labels: chartData.labels || [],
                datasets: [
                    // === KELOMPOK 1: SUMBU KIRI (Nilai Kecil/Rendah) ===
                    {
                        label: 'Baterai (V)',
                        data: chartData.bat_v || [],
                        borderColor: '#6f42c1', backgroundColor: '#6f42c1',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'pH Air',
                        data: chartData.ph || [],
                        borderColor: '#0dcaf0', backgroundColor: '#0dcaf0',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'Suhu Air (°C)',
                        data: chartData.temp_water || [],
                        borderColor: '#dc3545', backgroundColor: '#dc3545',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'DO (mg/L)',
                        data: chartData.do || [],
                        borderColor: '#0d6efd', backgroundColor: '#0d6efd',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'Suhu Udara (°C)',
                        data: chartData.temp_udara || [],
                        borderColor: '#fd7e14', backgroundColor: '#fd7e14',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'Kelembapan (%)',
                        data: chartData.humid || [],
                        borderColor: '#20c997', backgroundColor: '#20c997',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'CO2 (ppm)',
                        data: chartData.co2 || [],
                        borderColor: '#6c757d', backgroundColor: '#6c757d',
                        yAxisID: 'y-axis-1', borderWidth: 2, pointRadius: 2, tension: 0.3
                    },

                    // === KELOMPOK 2: SUMBU KANAN (Nilai Besar/Ribuan) ===
                    {
                        label: 'Nutrisi EC (µS/cm)',
                        data: chartData.ec || [],
                        borderColor: '#198754', backgroundColor: '#198754',
                        yAxisID: 'y-axis-2', borderWidth: 2, borderDash: [5, 5], pointRadius: 2, tension: 0.3
                    },
                    {
                        label: 'Cahaya (Lux)',
                        data: chartData.light || [],
                        borderColor: '#ffc107', backgroundColor: '#ffc107',
                        yAxisID: 'y-axis-2', borderWidth: 2, pointRadius: 2, tension: 0.3
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { position: 'top', labels: { usePointStyle: true, boxWidth: 8 } },
                    // PENJELASAN TAMBAHAN (SUBTITLE)
                    title: {
                        display: true,
                        text: 'Grafik Monitoring Real-time',
                        font: { size: 16 }
                    },
                    subtitle: {
                        display: true,
                        text: 'KIRI: Parameter Satuan Kecil (Suhu, pH, dll) | KANAN: Parameter Satuan Besar (EC, Lux)',
                        color: '#666',
                        font: { size: 12, style: 'italic' },
                        padding: { bottom: 10 }
                    }
                },
                scales: {
                    x: {
                        ticks: { maxRotation: 45, minRotation: 45, autoSkip: false, maxTicksLimit: 12, font: { size: 11 } },
                        grid: { display: false }
                    },
                    'y-axis-1': {
                        type: 'linear', display: true, position: 'left',
                        suggestedMin: 0,
                        title: {
                            display: true,
                            // PENJELASAN SUMBU KIRI
                            text: 'Skala Kecil: Suhu, pH, DO, Kelembapan, CO2, Volt',
                            color: '#0d6efd',
                            font: { weight: 'bold' }
                        }
                    },
                    'y-axis-2': {
                        type: 'linear', display: true, position: 'right',
                        min: 0, suggestedMin: 0,
                        grid: { drawOnChartArea: false },
                        title: {
                            display: true,
                            // PENJELASAN SUMBU KANAN
                            text: 'Skala Besar: Nutrisi (EC) & Cahaya (Lux)',
                            color: '#198754',
                            font: { weight: 'bold' }
                        }
                    }
                }
            }
        });
    }

    // --- 2. FUNGSI UPDATE REALTIME ---
    function fetchRealtimeData() {
        fetch('/api/data')
            .then(response => {
                if (!response.ok) throw new Error("Gagal mengambil data API");
                return response.json();
            })
            .then(data => {

                // A. UPDATE GRAFIK
                if (myChart && data.chart_data) {
                    const newData = data.chart_data;

                    myChart.data.labels = newData.labels || [];

                    if (myChart.data.datasets[0]) myChart.data.datasets[0].data = newData.bat_v || [];
                    if (myChart.data.datasets[1]) myChart.data.datasets[1].data = newData.ph || [];
                    if (myChart.data.datasets[2]) myChart.data.datasets[2].data = newData.temp_water || [];
                    if (myChart.data.datasets[3]) myChart.data.datasets[3].data = newData.do || [];
                    if (myChart.data.datasets[4]) myChart.data.datasets[4].data = newData.temp_udara || [];
                    if (myChart.data.datasets[5]) myChart.data.datasets[5].data = newData.humid || [];
                    if (myChart.data.datasets[6]) myChart.data.datasets[6].data = newData.co2 || [];
                    if (myChart.data.datasets[7]) myChart.data.datasets[7].data = newData.ec || [];
                    if (myChart.data.datasets[8]) myChart.data.datasets[8].data = newData.light || [];

                    myChart.update();
                }

                // B. UPDATE STATUS NODE
                if (data.nodes) {
                    data.nodes.forEach(node => {
                        const headerEl = document.getElementById(`header-node-${node.id}`);
                        if (headerEl) {
                            headerEl.classList.remove('bg-success', 'bg-warning', 'bg-danger', 'text-dark');
                            if (node.status === 'active') headerEl.classList.add('bg-success');
                            else if (node.status === 'warning') headerEl.classList.add('bg-warning', 'text-dark');
                            else headerEl.classList.add('bg-danger');
                        }

                        const statusContainer = document.getElementById(`status-container-${node.id}`);
                        if (statusContainer) {
                            let opacityActive = node.status === 'active' ? '1' : '0.1';
                            let opacityWarning = node.status === 'warning' ? '1' : '0.1';
                            let opacityDead = node.status === 'dead' ? '1' : '0.1';
                            let blinkClass = node.status === 'dead' ? 'blink-red' : '';

                            statusContainer.innerHTML = `
                                <div class="text-center mx-2" style="opacity: ${opacityActive};">
                                    <span class="d-block rounded-circle bg-success mx-auto shadow-sm" style="width: 25px; height: 25px;"></span>
                                    <small class="fw-bold text-success" style="font-size: 10px;">NYALA</small>
                                </div>
                                <div class="text-center mx-2" style="opacity: ${opacityWarning};">
                                    <span class="d-block rounded-circle bg-warning mx-auto shadow-sm" style="width: 25px; height: 25px;"></span>
                                    <small class="fw-bold text-warning" style="font-size: 10px;">WASPADA</small>
                                </div>
                                <div class="text-center mx-2" style="opacity: ${opacityDead};">
                                    <span class="d-block rounded-circle bg-danger mx-auto shadow-sm ${blinkClass}" style="width: 25px; height: 25px;"></span>
                                    <small class="fw-bold text-danger" style="font-size: 10px;">MATI</small>
                                </div>
                            `;
                        }
                    });
                }

                // C. UPDATE TABEL LOG
                if (data.logs) {
                    const tableBody = document.getElementById('log-table-body');
                    if (tableBody) {
                        tableBody.innerHTML = '';
                        data.logs.forEach(log => {
                            const row = `
                                <tr>
                                    <td>${log.dev_eui}</td>
                                    <td>${ log.bat_v }</td>
                                    <td>${log.ph_water}</td>
                                    <td>${log.ec_tds}</td>
                                    <td>${log.temp_water}</td>
                                    <td>${log.do}</td>
                                    <td>${log.temp_udara}</td>
                                    <td>${log.humid}</td>
                                    <td>${ log.light }</td>
                                    <td>${ log.co2_level }</td>
                                    <td class="small">${log.recorded_at} WIB</td>
                                </tr>
                            `;
                            tableBody.innerHTML += row;
                        });
                    }
                }

            })
            .catch(error => console.error('Error fetching data:', error));
    }

    // Jalankan update setiap 2 detik
    setInterval(fetchRealtimeData, 2000);

});