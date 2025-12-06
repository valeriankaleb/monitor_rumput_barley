document.addEventListener("DOMContentLoaded", function () {

    const ctx = document.getElementById('sensorChart');
    let chartData = window.myChartData || {};
    let myChart = null;

    if (ctx) {
        myChart = new Chart(ctx.getContext('2d'), {
            type: 'line',
            data: {
                labels: chartData.labels || [],
                datasets: [
                    // --- KELOMPOK 1: NILAI KECIL (0 - 20) | Posisi: KIRI ---
                    {
                        label: 'pH Air',
                        data: chartData.ph || [],
                        borderColor: '#0dcaf0', backgroundColor: '#0dcaf0',
                        yAxisID: 'y-axis-low', // Sumbu Kiri
                        borderWidth: 2, tension: 0.3,
                        unit: ' pH'
                    },
                    {
                        label: 'Conductivity (EC)',
                        data: chartData.conductivity || [],
                        borderColor: '#6610f2', backgroundColor: '#6610f2',
                        yAxisID: 'y-axis-low', // Sumbu Kiri
                        borderWidth: 2, borderDash: [5, 5], tension: 0.3,
                        unit: ' mS/cm'
                    },

                    // --- KELOMPOK 2: NILAI MENENGAH (0 - 100) | Posisi: KANAN DALAM ---
                    {
                        label: 'Suhu Air',
                        data: chartData.temp_water || [],
                        borderColor: '#dc3545', backgroundColor: '#dc3545',
                        yAxisID: 'y-axis-mid', // Sumbu Kanan 1
                        borderWidth: 2, tension: 0.3,
                        unit: ' °C'
                    },
                    {
                        label: 'Kelembapan (Hum)',
                        data: chartData.humidity || [],
                        borderColor: '#20c997', backgroundColor: '#20c997',
                        yAxisID: 'y-axis-mid', // Sumbu Kanan 1
                        borderWidth: 2, tension: 0.3,
                        unit: ' %'
                    },
                    {
                        label: 'Phosphorus (P)',
                        data: chartData.phosphorus || [],
                        borderColor: '#ffc107', backgroundColor: '#ffc107',
                        yAxisID: 'y-axis-mid', // Sumbu Kanan 1
                        borderWidth: 1.5, tension: 0.3,
                        unit: ' mg/L'
                    },

                    // --- KELOMPOK 3: NILAI BESAR (100 - 250+) | Posisi: KANAN LUAR ---
                    {
                        label: 'Nitrogen (N)',
                        data: chartData.nitrogen || [],
                        borderColor: '#198754', backgroundColor: '#198754',
                        yAxisID: 'y-axis-high', // Sumbu Kanan 2
                        borderWidth: 1.5, pointRadius: 1, tension: 0.3,
                        unit: ' mg/L'
                    },
                    {
                        label: 'Potassium (K)',
                        data: chartData.potassium || [],
                        borderColor: '#0d6efd', backgroundColor: '#0d6efd',
                        yAxisID: 'y-axis-high', // Sumbu Kanan 2
                        borderWidth: 1.5, pointRadius: 1, tension: 0.3,
                        unit: ' mg/L'
                    },
                    {
                        label: 'Fertility',
                        data: chartData.fertility || [],
                        borderColor: '#fd7e14', backgroundColor: '#fd7e14',
                        yAxisID: 'y-axis-high', // Sumbu Kanan 2
                        borderWidth: 1.5, pointRadius: 1, tension: 0.3,
                        unit: ' mg/L'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { position: 'top', labels: { usePointStyle: true, boxWidth: 8, font: {size: 11} } },
                    title: {
                        display: true,
                        text: 'Grafik Monitoring Real-time',
                        font: { size: 16 }
                    },
                    subtitle: {
                        display: true,
                        text: 'Hover garis untuk melihat nilai detail dan satuannya',
                        color: '#666',
                        font: { size: 12, style: 'italic' },
                        padding: { bottom: 10 }
                    },
                    // FITUR BARU: Menambahkan satuan (mg/L, °C, dll) saat di-hover
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                if (context.parsed.y !== null) {
                                    label += context.parsed.y;
                                    // Mengambil satuan dari properti 'unit' di dataset
                                    label += context.dataset.unit || '';
                                }
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { maxRotation: 45, minRotation: 45, autoSkip: false, maxTicksLimit: 12, font: { size: 11 } },
                        grid: { display: false }
                    },
                    
                    // SUMBU 1: KIRI (Skala Kecil 0-20) - pH, EC
                    'y-axis-low': {
                        type: 'linear', display: true, position: 'left',
                        suggestedMin: 0, suggestedMax: 15,
                        title: { display: true, text: 'pH / EC', color: '#6610f2', font: {weight: 'bold', size: 10} },
                        grid: { color: '#e9ecef' } // Grid utama terlihat
                    },

                    // SUMBU 2: KANAN (Skala Menengah 0-100) - Suhu, Hum, P
                    'y-axis-mid': {
                        type: 'linear', display: true, position: 'right',
                        suggestedMin: 20, suggestedMax: 100,
                        grid: { drawOnChartArea: false }, // Hilangkan grid agar tidak pusing
                        title: { display: true, text: 'Suhu / Hum / P', color: '#dc3545', font: {weight: 'bold', size: 10} }
                    },

                    // SUMBU 3: KANAN LUAR (Skala Besar 100-250) - N, K, Fertility
                    'y-axis-high': {
                        type: 'linear', display: true, position: 'right',
                        suggestedMin: 50, suggestedMax: 200,
                        grid: { drawOnChartArea: false },
                        title: { display: true, text: 'Nutrisi (mg/L)', color: '#198754', font: {weight: 'bold', size: 10} }
                    }
                }
            }
        });
    }

    function fetchRealtimeData() {
        fetch('/api/data')
            .then(res => res.json())
            .then(data => {
                if (myChart && data.chart_data) {
                    const d = data.chart_data;
                    myChart.data.labels = d.labels;

                    // Update Data sesuai urutan datasets
                    myChart.data.datasets[0].data = d.ph;            // pH
                    myChart.data.datasets[1].data = d.conductivity;  // EC
                    myChart.data.datasets[2].data = d.bat_v;         // Baterai
                    
                    myChart.data.datasets[3].data = d.temp_water;    // Suhu
                    myChart.data.datasets[4].data = d.humidity;      // Hum
                    myChart.data.datasets[5].data = d.phosphorus;    // P
                    
                    myChart.data.datasets[6].data = d.nitrogen;      // N
                    myChart.data.datasets[7].data = d.potassium;     // K
                    myChart.data.datasets[8].data = d.fertility;     // Fert

                    myChart.update();
                }
                
                // ... (Kode update tabel dan log tetap sama, tidak perlu diubah) ...
                if (data.logs) {
                    const tbody = document.getElementById('log-table-body');
                    if (tbody) {
                        tbody.innerHTML = '';
                        data.logs.forEach(log => {
                            const row = `
                                <tr>
                                    <td>${log.dev_eui}</td>
                                    <td>${log.bat_v}</td>
                                    <td>${log.ph_water}</td>
                                    <td>${log.nitrogen}</td>
                                    <td>${log.phosphorus}</td>
                                    <td>${log.potassium_mg}</td>
                                    <td>${log.temp_water}</td>
                                    <td>${log.humidity}</td>
                                    <td>${log.conductivity}</td>
                                    <td>${log.fertility_mg}</td>
                                    <td>${log.recorded_at}</td>
                                </tr>`;
                            tbody.innerHTML += row;
                        });
                    }
                }

                // Update Status Node
                if (data.nodes) {
                   // ... (Logika status node tetap sama) ...
                   data.nodes.forEach(node => {
                        const statusContainer = document.getElementById(`status-container-${node.id}`);
                        const headerEl = document.getElementById(`header-node-${node.id}`);

                        if (headerEl) {
                            headerEl.className = `card-header text-white fw-bold d-flex justify-content-between ${node.status == 'active' ? 'bg-success' : (node.status == 'warning' ? 'bg-warning text-dark' : 'bg-danger')}`;
                        }

                        if (statusContainer) {
                            let opActive = node.status === 'active' ? '1' : '0.1';
                            let opWarn = node.status === 'warning' ? '1' : '0.1';
                            let opDead = node.status === 'dead' ? '1' : '0.1';
                            let blink = node.status === 'dead' ? 'blink-red' : '';

                            statusContainer.innerHTML = `
                                <div class="text-center mx-2" style="opacity: ${opActive};">
                                    <span class="d-block rounded-circle bg-success mx-auto shadow-sm" style="width: 25px; height: 25px;"></span>
                                    <small class="fw-bold text-success" style="font-size: 10px;">OPTIMAL</small>
                                </div>
                                <div class="text-center mx-2" style="opacity: ${opWarn};">
                                    <span class="d-block rounded-circle bg-warning mx-auto shadow-sm" style="width: 25px; height: 25px;"></span>
                                    <small class="fw-bold text-warning" style="font-size: 10px;">WASPADA</small>
                                </div>
                                <div class="text-center mx-2" style="opacity: ${opDead};">
                                    <span class="d-block rounded-circle bg-danger mx-auto shadow-sm ${blink}" style="width: 25px; height: 25px;"></span>
                                    <small class="fw-bold text-danger" style="font-size: 10px;">DEAD</small>
                                </div>
                            `;
                        }
                    });
                }
            })
            .catch(err => console.error(err));
    }

    setInterval(fetchRealtimeData, 2000);
});