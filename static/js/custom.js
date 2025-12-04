/* FILE: static/js/custom.js 
   Versi Bersih: Hanya UI Utilitas & Logika Halaman Detail 
*/

document.addEventListener("DOMContentLoaded", function() {

    // --- 1. FITUR TEKS WARNING BERJALAN (UI Header) ---
    // Bagian ini bagus untuk UX, memberitahu user sistem sedang bekerja.
    const warnings = [
        "Sistem sedang menunggu data sensor...",
        "Tidak ada peringatan aktif.",
        "Monitoring berjalan normal.",
        "Menunggu sinkronisasi perangkat...",
        "Semua parameter akan ditampilkan segera."
    ];

    let index = 0;
    const box = document.getElementById("warningText");

    if (box) {
        function updateWarning() {
            box.style.opacity = 0; // fade out
            setTimeout(() => {
                box.textContent = warnings[index];
                box.style.opacity = 1; // fade in
            }, 300);
        }
        // Jalankan pertama kali
        updateWarning();
        // Ganti teks setiap 4 detik
        setInterval(() => {
            index = (index + 1) % warnings.length;
            updateWarning();
        }, 4000);
    }

    // --- 2. FITUR JAM DIGITAL LENGKAP (UI Navbar) ---
    // Fungsi ini lebih bagus daripada yang ada di inline script dashboard.html
    function updateClock() {
        const clockEl = document.getElementById('clock');
        if (!clockEl) return;

        const now = new Date();
        // Format Tanggal: Kamis, 4 Des 2025
        const optionsDate = { weekday: 'long', day: 'numeric', month: 'short', year: 'numeric' };
        const dateStr = now.toLocaleDateString('id-ID', optionsDate);
        // Format Jam: 14:05:30
        const optionsTime = { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false };
        const timeStr = now.toLocaleTimeString('id-ID', optionsTime);

        clockEl.innerText = `${dateStr} | ${timeStr} WIB`;
    }
    
    // Update setiap detik
    setInterval(updateClock, 1000);
    updateClock(); // Panggil langsung agar tidak delay

    // --- 3. LOGIKA HALAMAN DETAIL (Hanya jalan jika ada variabel global SENSOR_ID) ---
    // Ini akan mengambil data real dari API Detail yang sudah Anda buat di app.py
    
    // Kita cek apakah variabel global 'CURRENT_SENSOR_ID' sudah didefinisikan di HTML
    // (Lihat instruksi di bawah kode ini untuk cara pasangnya di HTML)
    if (typeof CURRENT_SENSOR_ID !== 'undefined' && CURRENT_SENSOR_ID !== null) {
        
        console.log("Memulai Live Update untuk Sensor ID:", CURRENT_SENSOR_ID);

        function fetchDetailData() {
            fetch(`/api/detail/${CURRENT_SENSOR_ID}`)
                .then(response => {
                    if (!response.ok) throw new Error("Gagal mengambil data API");
                    return response.json();
                })
                .then(res => {
                    const d = res.data;
                    const ai = res.ai;

                    // A. Update Teks Last Seen
                    if (d.last_active) {
                        const lastActiveEl = document.getElementById('last-active-text');
                        if (lastActiveEl) lastActiveEl.innerText = `Last Active: ${d.last_active}`;
                    }

                    // B. Update Nilai Parameter (Hanya update jika elemen ada)
                    // Pastikan ID element di detail.html sesuai dengan 'updateVal' ini
                    updateVal('val-ph', d.ph_water);
                    updateVal('val-ec', d.ec_tds);
                    updateVal('val-temp-water', d.temp_water);
                    updateVal('val-do', d.do);
                    updateVal('val-temp-air', d.temp_udara);
                    updateVal('val-humid', d.humid);
                    updateVal('val-light', d.light);
                    updateVal('val-co2', d.co2_level);

                    // C. Update Panel AI (Jika fitur AI aktif)
                    if (ai) {
                        const aiKondisi = document.getElementById('ai-kondisi');
                        if (aiKondisi) aiKondisi.innerText = ai.kondisi;

                        const aiAction = document.getElementById('ai-action');
                        if (aiAction) aiAction.innerText = ai.kontrol.action;

                        const aiMessage = document.getElementById('ai-message');
                        if (aiMessage) aiMessage.innerText = ai.kontrol.message;

                        // Update Alert Class & Icon
                        const alertBox = document.getElementById('ai-alert-box');
                        if (alertBox) {
                            // Hapus class alert lama agar tidak menumpuk
                            alertBox.className = `alert ${ai.kontrol.class} mb-0 d-flex align-items-center`;
                        }

                        const iconEl = document.getElementById('ai-icon');
                        if (iconEl) {
                            // Hapus class icon lama
                            iconEl.className = `bi ${ai.kontrol.icon} display-4 me-3`;
                        }
                    }
                })
                .catch(err => console.error("Gagal update detail:", err));
        }

        // Helper function
        function updateVal(id, newVal) {
            const el = document.getElementById(id);
            if (el) el.innerText = newVal !== null ? newVal : '--';
        }

        // Jalankan fetch pertama kali & set interval
        fetchDetailData();
        setInterval(fetchDetailData, 2000); // Update setiap 2 detik
    }
});