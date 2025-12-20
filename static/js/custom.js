document.addEventListener("DOMContentLoaded", function () {

    // --- 1. JAM DIGITAL ---
    function updateClock() {
        const clockEl = document.getElementById('clock');
        if (!clockEl) return;
        const now = new Date();
        const optionsDate = { weekday: 'long', day: 'numeric', month: 'short', year: 'numeric' };
        const dateStr = now.toLocaleDateString('id-ID', optionsDate);
        const timeStr = now.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false });
        clockEl.innerText = `${dateStr} | ${timeStr} WIB`;
    }
    setInterval(updateClock, 1000);
    updateClock();

    // --- 2. UPDATE DATA REAL-TIME ---
    function fetchDetailData() {
        // AMBIL DEV EUI DARI INPUT HIDDEN DI HTML
        const devEui = document.getElementById('currentDevEUI').value;

        // Panggil rute API Backend DENGAN DevEUI
        fetch(`/api/sensor/latest/${devEui}`) // <--- PERBAIKAN DISINI (tambahkan /${devEui})
            .then(response => {
                if (!response.ok) throw new Error("Gagal mengambil data API");
                return response.json();
            })
            .then(d => {
                if (d.error) return;

                // --- MAPPING DATA KE ID HTML BARU ---

                // 1. pH (ID HTML: val-ph)
                updateVal('val-ph', d.ph);

                // 2. Nitrogen (ID HTML: val-nitrogen)
                updateVal('val-nitrogen', d.n);

                // 3. Phosphorus (ID HTML: val-phosphorus)
                updateVal('val-phosphorus', d.p);

                // 4. Potassium (ID HTML: val-potassium)
                updateVal('val-potassium', d.k);

                // 5. Suhu Tanah (ID HTML: val-temp-water) -> Numpang di kotak Suhu Air
                updateVal('val-temp-water', d.temp_water);

                // 6. Kelembapan (ID HTML: val-humidity)
                updateVal('val-humidity', d.humidity);

                // 7. EC (ID HTML: val-conductivity)
                updateVal('val-conductivity', d.ec);

                // 8. Salinitas (ID HTML: val-fertility) -> Numpang di kotak Salinitas
                updateVal('val-salinity', d.salinity);


                // --- UPDATE PANEL AI ---
                let kondisi = "Normal";
                let pesan = "Kondisi tanah optimal.";
                let kelasAlert = "alert-success";
                let icon = "bi-check-circle";
                let action = "Monitoring";

                // Logika AI Sederhana
                if (d.ph < 5.0) {
                    kondisi = "Kritis (Asam)";
                    pesan = "Tanah terlalu asam! Perlu tindakan segera.";
                    action = "Beri Kapur";
                    kelasAlert = "alert-danger";
                    icon = "bi-exclamation-triangle";
                } else if (d.moist < 30) {
                    kondisi = "Kering";
                    pesan = "Tanah kekurangan air. Segera lakukan penyiraman.";
                    action = "Siram Air";
                    kelasAlert = "alert-warning";
                    icon = "bi-droplet-half";
                }

                // Update Tampilan AI
                updateText('ai-kondisi', kondisi);
                updateText('ai-message', pesan);
                updateText('ai-action', action);

                const alertBox = document.getElementById('ai-alert-box');
                if (alertBox) {
                    alertBox.className = `alert ${kelasAlert} mb-0 d-flex align-items-center`;
                }

                const iconEl = document.getElementById('ai-icon');
                if (iconEl) iconEl.className = `bi ${icon} display-4 me-3`;

            })
            .catch(err => console.error("Gagal update detail:", err));
    }

    // Fungsi Helper Update Angka
    function updateVal(id, newVal) {
        const el = document.getElementById(id);
        if (el) el.innerText = newVal !== undefined ? Number(newVal).toFixed(1) : '--';
    }

    // Fungsi Helper Update Teks
    function updateText(id, text) {
        const el = document.getElementById(id);
        if (el) el.innerText = text;
    }

    // Jalankan loop
    fetchDetailData();
    setInterval(fetchDetailData, 2000);
});