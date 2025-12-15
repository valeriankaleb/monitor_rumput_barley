// --- custom.js (VERSI LIVE DATA) ---

const warnings = [
    "Sistem sedang memuat data real-time...",
    "Koneksi ke sensor stabil.",
    "Monitoring aktif."
];
let index = 0;
const box = document.getElementById("warningText");

// Fungsi animasi teks warning
function updateWarning() {
    box.style.opacity = 0;
    setTimeout(() => {
        box.textContent = warnings[index];
        box.style.opacity = 1;
    }, 300);
}
setInterval(() => {
    index = (index + 1) % warnings.length;
    updateWarning();
}, 4000);

// --- BAGIAN INTI: AMBIL DATA DARI SERVER ---
function fetchRealData() {
    const devEUI = document.getElementById("currentDevEUI").value;
    
    // 1. Request ke endpoint Live (RAM)
    fetch('/api/sensor/latest/${devEUI}')
        .then(response => response.json())
        .then(data => {
            // Cek jika data kosong atau server restart
            if (!data || data.dev_eui === "--") {
                console.log("Menunggu data live...");
                return;
            }

            console.log("Live Data:", data);

            // 2. Mapping Data ke ID HTML (Sesuaikan dengan app.py)
            updateText('ph-value', data.ph, 1);
            updateText('ec-value', data.ec, 0);
            
            // Perhatikan mapping ini: 
            // Server kirim 'temp' (tanah), tapi HTML ID-nya 'temp-air-value'
            updateText('temp-air-value', data.temp, 1);   
            updateText('humidity-value', data.moist, 1);

            // Server kirim NPK, HTML ID-nya masih pakai nama lama (do, light, co2)
            // Sesuaikan ID ini dengan detail.html kamu
            updateText('do-value', data.n, 0);            // Nitrogen
            updateText('light-value', data.p, 0);         // Phosphorus
            updateText('CO2-value', data.k, 0);           // Kalium
            updateText('temp-udara-value', data.salinity, 0); // Salinitas
            
            // Update Warning Box (Opsional)
            const warningBox = document.getElementById("warningText");
            if(warningBox) {
                warningBox.innerText = `Data Live Terakhir: ${data.timestamp}`;
            }
        })
        .catch(error => console.error('Error fetching live data:', error));
}

// Fungsi Helper Aman
function updateText(id, value, fixed) {
    const el = document.getElementById(id);
    if (el) {
        if (value === undefined || value === null) {
            el.innerText = "--";
        } else {
            el.innerText = Number(value).toFixed(fixed);
        }
    }
}

// Fungsi helper biar gak error kalau datanya null
function updateValue(elementId, value, decimal) {
    const el = document.getElementById(elementId);
    if (el) {
        if (value === undefined || value === null) {
            el.innerText = "--";
        } else {
            el.innerText = Number(value).toFixed(decimal);
        }
    }
}

// --- SETUP CHART.JS (GRAFIK) ---
const ctx = document.getElementById('sensorChart').getContext('2d');
const myChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [
            { label: 'Suhu Tanah (°C)', data: [], borderColor: '#dc3545', tension: 0.3 },
            { label: 'Kelembaban (%)', data: [], borderColor: '#0d6efd', tension: 0.3 },
            { label: 'EC (µS/cm)', data: [], borderColor: '#198754', tension: 0.3, hidden: true } // Disembunyikan biar grafik gak gepeng
        ]
    },
    options: { responsive: true, maintainAspectRatio: false }
});

function updateChart(temp, moist, ec) {
    const now = new Date();
    const timeLabel = now.getHours() + ':' + now.getMinutes() + ':' + now.getSeconds();

    if(myChart.data.labels.length > 20) {
        myChart.data.labels.shift();
        myChart.data.datasets.forEach(ds => ds.data.shift());
    }

    myChart.data.labels.push(timeLabel);
    myChart.data.datasets[0].data.push(temp);
    myChart.data.datasets[1].data.push(moist);
    myChart.data.datasets[2].data.push(ec);
    myChart.update();
}

// Jalankan fetch setiap 2 detik
setInterval(fetchRealData, 2000);
fetchRealData(); // Jalankan sekali di awal