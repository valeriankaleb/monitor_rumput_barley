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

    // --- 2. UPDATE HALAMAN DETAIL (Jika ada sensor ID) ---
    if (typeof CURRENT_SENSOR_ID !== 'undefined' && CURRENT_SENSOR_ID !== null) {

        function fetchDetailData() {
            fetch(`/api/detail/${CURRENT_SENSOR_ID}`)
                .then(response => {
                    if (!response.ok) throw new Error("Gagal mengambil data API");
                    return response.json();
                })
                .then(res => {
                    const d = res.data;
                    const ai = res.ai;

                    // Update Last Active
                    const lastActiveEl = document.getElementById('last-active-text');
                    if (lastActiveEl && d.last_active) lastActiveEl.innerText = `Last Active: ${d.last_active}`;

                    // Update Nilai Parameter (Sesuai ID di detail.html)
                    updateVal('val-ph', d.ph_water);
                    updateVal('val-nitrogen', d.nitrogen);
                    updateVal('val-phosphorus', d.phosphorus);
                    updateVal('val-potassium', d.potassium_mg); // SQL: potassium_mg
                    updateVal('val-temp-water', d.temp_water);  // SQL: temp_water
                    updateVal('val-humidity', d.humidity);      // SQL: humidity
                    updateVal('val-conductivity', d.conductivity); // SQL: conductivity
                    updateVal('val-fertility', d.fertility_mg);    // SQL: fertility_mg

                    // Update Panel AI
                    if (ai) {
                        const aiKondisi = document.getElementById('ai-kondisi');
                        if (aiKondisi) aiKondisi.innerText = ai.kondisi;

                        const aiAction = document.getElementById('ai-action');
                        if (aiAction) aiAction.innerText = ai.kontrol.action;

                        const aiMessage = document.getElementById('ai-message');
                        if (aiMessage) aiMessage.innerText = ai.kontrol.message;

                        const alertBox = document.getElementById('ai-alert-box');
                        if (alertBox) {
                            alertBox.className = `alert ${ai.kontrol.class} mb-0 d-flex align-items-center`;
                        }

                        const iconEl = document.getElementById('ai-icon');
                        if (iconEl) {
                            iconEl.className = `bi ${ai.kontrol.icon} display-4 me-3`;
                        }
                    }
                })
                .catch(err => console.error("Gagal update detail:", err));
        }

        function updateVal(id, newVal) {
            const el = document.getElementById(id);
            if (el) el.innerText = newVal !== null ? newVal : '--';
        }

        fetchDetailData();
        setInterval(fetchDetailData, 2000);
    }
});