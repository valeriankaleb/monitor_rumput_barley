import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
from mysql import connector
from mysql.connector import Error
import math
from flask import Flask, render_template, jsonify, request
import pickle
import pandas as pd
import numpy as np

app = Flask(__name__)

# --- 1. LOAD MODEL AI (.pkl) ---
try:
    with open('svm_barley_model.pkl', 'rb') as f:
        artifact = pickle.load(f)
    
    # Menangani jika pickle menyimpan dict atau langsung model
    if isinstance(artifact, dict):
        model = artifact.get('model')
        label_encoder = artifact.get('label_encoder')
    else:
        model = artifact
        label_encoder = None
        
    print("✅ Model PKL Berhasil Dimuat!")
except Exception as e:
    model = None
    label_encoder = None
    print(f"❌ ERROR FATAL: Gagal memuat file .pkl: {e}")

# --- 2. KONEKSI DATABASE ---
def get_db_connection():
    try:
        db = connector.connect(
            host='db',          # Ganti 'localhost' jika tidak pakai Docker
            user='root',
            password='14smartfarming14', # Sesuaikan password database Anda
            database='smart_farming_db'
        )
        return db
    except Error as e:
        print(f"Error Database: {e}")
        return None

# --- 3. LOGIKA INTELLIGENCE (AI + RULES) ---
def analyze_sensor_condition(data):
    """
    Fungsi ini menggunakan Model PKL untuk prediksi, 
    dan Rule-Based untuk diagnosa pesan detail.
    """
    # A. Cek Baterai (Hard Rule)
    bat_v = float(data['bat_v']) if data['bat_v'] is not None else 0
    if bat_v <= 0:
        return 'dead', 'MATI', "Baterai Habis. Sensor Mati Total."

    # B. Persiapan Data
    ph = float(data['ph_water']) if data['ph_water'] else 0
    n = float(data['nitrogen']) if data['nitrogen'] else 0
    p = float(data['phosphorus']) if data['phosphorus'] else 0
    k = float(data['potassium_mg']) if data['potassium_mg'] else 0
    temp = float(data['temp_water']) if data['temp_water'] else 0
    humid = float(data['humidity']) if data['humidity'] else 0
    cond = float(data['conductivity']) if data['conductivity'] else 0
    fert = float(data['fertility_mg']) if data['fertility_mg'] else 0

    # C. Prediksi AI
    if model:
        try:
            # Pastikan urutan fitur SAMA PERSIS dengan saat training di Jupyter Notebook
            # Urutan di Notebook: pH, N, P, K, Temp, Humid, Cond, Fert
            feature_dict = {
                'pH Air': [ph],          # Pastikan nama ini sama dengan di notebook
                'Nitrogen': [n],
                'Phosphorus': [p],
                'Kalium': [k],
                'Suhu Udara (°C)': [temp],
                'Kelembapan (%)': [humid],
                'Conductivity': [cond],
                'Fertility': [fert]
            }
            
            # Jika menggunakan Pipeline (Scaler + Model) dari training yang baru:
            input_df = pd.DataFrame(feature_dict)
            pred_idx = model.predict(input_df)
            
            # Decode Label
            # Jika training baru sudah menyimpan label_encoder, pakai itu.
            # Jika belum/masih angka, kita mapping manual biar aman.
            raw_label = pred_idx[0]
            
            if label_encoder:
                kondisi_ai = str(label_encoder.inverse_transform([raw_label])[0])
            else:
                # Fallback manual jika label encoder tidak terbaca
                label_map = {0: "Critical", 1: "Optimal", 2: "Warning"}
                kondisi_ai = label_map.get(raw_label, str(raw_label))
                
        except Exception as e:
            print(f"AI Prediction Error: {e}")
            kondisi_ai = "Error AI"
    else:
        kondisi_ai = "Model Missing"

    # D. Logika Pesan Peringatan (Diagnosa Spesifik)
    # Kita cek berdasarkan Range Optimal dari Jupyter Notebook Anda
    
    positif_keywords = ["Optimal", "Baik", "Subur"]
    is_optimal = any(x in kondisi_ai for x in positif_keywords)

    if is_optimal:
        return 'active', kondisi_ai, "Tanaman Sehat. Nutrisi & Lingkungan Terjaga."
    
    else:
        # --- DIAGNOSA PENYEBAB MASALAH ---
        masalah = []

        # 1. Cek pH (Target: 6.0 - 7.0)
        if ph < 6.0: masalah.append("pH Asam")
        elif ph > 7.0: masalah.append("pH Basa")

        # 2. Cek Nitrogen (Target: 100 - 150)
        if n < 100: masalah.append("Kurang N")
        elif n > 150: masalah.append("N Tinggi")

        # 3. Cek Phosphorus (Target: 30 - 50)
        if p < 30: masalah.append("Kurang P")
        elif p > 50: masalah.append("P Tinggi")

        # 4. Cek Kalium (Target: 100 - 150)
        if k < 100: masalah.append("Kurang K")
        elif k > 150: masalah.append("K Tinggi")

        # 5. Cek Suhu (Target: 16 - 23)
        if temp < 16: masalah.append("Suhu Dingin")
        elif temp > 23: masalah.append("Suhu Panas")

        # 6. Cek Kelembapan (Target: 60 - 75)
        if humid < 60: masalah.append("Udara Kering")
        elif humid > 75: masalah.append("Terlalu Lembab")

        # Susun Pesan
        if not masalah:
            # Jika AI bilang jelek tapi parameter terlihat masuk range (kasus jarang)
            pesan_final = "Terdeteksi anomali pola data sensor."
        else:
            # Gabungkan list masalah, contoh: "Perbaiki: pH Asam, Kurang N, Suhu Panas"
            pesan_final = masalah

        return 'warning', kondisi_ai, pesan_final

# --- 4. BACKGROUND TASK: UPDATE STATUS ---
def update_semua_status_sensor():
    db = get_db_connection()
    if not db: return

    try:
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT id FROM sensor")
        sensors = cur.fetchall()

        for sensor in sensors:
            # Ambil data terakhir (sesuai struktur tabel SQL baru)
            cur.execute("""
                SELECT * FROM sensor_log 
                WHERE sensor_id = %s 
                ORDER BY recorded_at DESC LIMIT 1
            """, (sensor['id'],))
            last_log = cur.fetchone()

            if last_log:
                # Panggil fungsi analisis AI
                status_baru, _, _ = analyze_sensor_condition(last_log)
                timestamp_terbaru = last_log['recorded_at']
                
                # Update status sensor di tabel master
                cur.execute("UPDATE sensor SET status = %s, last_active = %s WHERE id = %s", 
                           (status_baru, timestamp_terbaru, sensor['id']))
        
        db.commit()
        cur.close()
        db.close()
    except Exception as e:
        print(f"Gagal update otomatis: {e}")

# --- 5. ROUTES ---

@app.route('/')
def index():
    update_semua_status_sensor() # Paksa update status via AI sebelum render
    db = get_db_connection()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT * FROM sensor")
    nodes = cur.fetchall()

    # Pagination
    per_page = 14 
    page = request.args.get('page', 1, type=int)
    offset = (page - 1) * per_page

    cur.execute("SELECT COUNT(*) as total FROM sensor_log")
    total_data = cur.fetchone()['total']
    total_pages = math.ceil(total_data / per_page)

    # Ambil Log Data (SQL Baru)
    cur.execute("""
        SELECT sensor.dev_eui, sensor_log.*
        FROM sensor_log 
        JOIN sensor ON sensor_log.sensor_id = sensor.id 
        ORDER BY sensor_log.recorded_at DESC LIMIT %s OFFSET %s
    """, (per_page, offset))
    logs = cur.fetchall()

    # Data Grafik
    cur.execute("""
        SELECT recorded_at, bat_v, ph_water, nitrogen, phosphorus, 
               potassium_mg, temp_water, humidity, conductivity, fertility_mg
        FROM sensor_log ORDER BY recorded_at DESC LIMIT 14
    """)
    chart_raw = cur.fetchall()[::-1]

    chart_data = {
        'labels': [row['recorded_at'].strftime('%Y-%m-%d %H:%M:%S WIB') for row in chart_raw],
        'bat_v': [row['bat_v'] for row in chart_raw],
        'ph': [row['ph_water'] for row in chart_raw],
        'nitrogen': [row['nitrogen'] for row in chart_raw],
        'phosphorus': [row['phosphorus'] for row in chart_raw],
        'potassium': [row['potassium_mg'] for row in chart_raw],
        'temp_water': [row['temp_water'] for row in chart_raw],
        'humidity': [row['humidity'] for row in chart_raw],
        'conductivity': [row['conductivity'] for row in chart_raw],
        'fertility': [row['fertility_mg'] for row in chart_raw]
    }

    cur.close()
    db.close()

    return render_template('dashboard.html', 
                           nodes=nodes, logs=logs, chart_data=chart_data,
                           current_page=page, total_pages=total_pages)

@app.route('/detail/<int:sensor_id>')
def detail(sensor_id):
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    
    cur.execute("""
        SELECT sensor.name, sensor.status, sensor.last_active, sensor_log.* FROM sensor 
        LEFT JOIN sensor_log ON sensor.id = sensor_log.sensor_id 
        WHERE sensor.id = %s 
        ORDER BY sensor_log.recorded_at DESC LIMIT 1
    """, (sensor_id,))
    data = cur.fetchone()
    cur.close()
    db.close()

    if not data: return "Data tidak ditemukan", 404

    # AI Analysis Result
    ai_result = None
    if data['ph_water'] is not None:
        status_db, status_display, message = analyze_sensor_condition(data)
        
        # Tentukan Warna Alert UI
        alert_class = "alert-success"
        icon = "bi-check-circle-fill"
        
        if status_db == 'warning':
            alert_class = "alert-warning"
            icon = "bi-exclamation-triangle-fill"
        elif status_db == 'dead':
            alert_class = "alert-danger blink-bg"
            icon = "bi-x-octagon-fill"

        ai_result = {
            'kondisi': status_display, # Hasil Prediksi PKL (Misal: "Subur", "Kritis")
            'kontrol': {
                'action': "MODE SLEEP" if status_db == 'active' else "MODE AKTIF",
                'message': message,
                'class': alert_class,
                'icon': icon
            }
        }

    return render_template('detail.html', data=data, ai=ai_result)

@app.route('/api/data')
def get_data():
    update_semua_status_sensor() # Update via PKL setiap request API
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    
    cur.execute("SELECT id, name, status, dev_eui, last_active FROM sensor")
    nodes = cur.fetchall()
    
    cur.execute("""SELECT recorded_at, bat_v, ph_water, nitrogen, phosphorus, 
                   potassium_mg, temp_water, humidity, conductivity, fertility_mg
                   FROM sensor_log ORDER BY recorded_at DESC LIMIT 14""")
    chart_raw = cur.fetchall()[::-1]
    
    chart_data = {
        'labels': [r['recorded_at'].strftime('%H:%M:%S') for r in chart_raw],
        'bat_v': [r['bat_v'] for r in chart_raw],
        'ph': [r['ph_water'] for r in chart_raw],
        'nitrogen': [r['nitrogen'] for r in chart_raw],
        'phosphorus': [r['phosphorus'] for r in chart_raw],
        'potassium': [r['potassium_mg'] for r in chart_raw],
        'temp_water': [r['temp_water'] for r in chart_raw],
        'humidity': [r['humidity'] for r in chart_raw],
        'conductivity': [r['conductivity'] for r in chart_raw],
        'fertility': [r['fertility_mg'] for r in chart_raw]
    }
    
    cur.execute("""SELECT sensor.dev_eui, sensor_log.* FROM sensor_log 
                   JOIN sensor ON sensor_log.sensor_id = sensor.id 
                   ORDER BY sensor_log.recorded_at DESC LIMIT 14""")
    logs = cur.fetchall()
    for l in logs:
        l['recorded_at'] = l['recorded_at'].strftime('%H:%M:%S')

    cur.close()
    db.close()
    return jsonify({'nodes': nodes, 'chart_data': chart_data, 'logs': logs})

@app.route('/api/detail/<int:sensor_id>')
def get_detail_json(sensor_id):
    # Route ini sama dengan detail, tapi return JSON untuk AJAX
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT sensor.name, sensor.status, sensor.last_active, sensor_log.* FROM sensor 
        LEFT JOIN sensor_log ON sensor.id = sensor_log.sensor_id 
        WHERE sensor.id = %s 
        ORDER BY sensor_log.recorded_at DESC LIMIT 1
    """, (sensor_id,))
    data = cur.fetchone()
    cur.close()
    db.close()

    if not data: return jsonify({'error': 'Not found'}), 404
    
    if data['recorded_at']: data['recorded_at'] = data['recorded_at'].strftime('%Y-%m-%d %H:%M:%S WIB')
    if data['last_active']: data['last_active'] = data['last_active'].strftime('%Y-%m-%d %H:%M:%S WIB')

    ai_result = None
    if data['ph_water'] is not None:
        status_db, status_display, message = analyze_sensor_condition(data)
        
        alert_class = "alert-success"
        if status_db == 'warning': alert_class = "alert-warning"
        elif status_db == 'dead': alert_class = "alert-danger blink-bg"
        icon = "bi-check-circle-fill" if status_db == 'active' else "bi-exclamation-triangle-fill"

        ai_result = {
            'kondisi': status_display,
            'kontrol': {
                'action': "MODE SLEEP" if status_db == 'active' else "MODE AKTIF",
                'message': message,
                'class': alert_class,
                'icon': icon
            }
        }

    return jsonify({'data': data, 'ai': ai_result})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)