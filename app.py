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
# Variabel global untuk model
model = None
label_encoder = None
scaler = None  # Jaga-jaga jika scaler terpisah

try:
    with open('svm_barley_model.pkl', 'rb') as f:
        artifact = pickle.load(f)
    
    # Cek struktur pickle (apakah Dictionary atau Model langsung)
    if isinstance(artifact, dict):
        model = artifact.get('model')
        label_encoder = artifact.get('label_encoder')
        scaler = artifact.get('scaler') # Cek jika ada scaler terpisah
    else:
        model = artifact
        
    print("✅ Model PKL Berhasil Dimuat!")
    
    # [DIAGNOSIS] Print tipe model untuk memastikan apakah ini Pipeline atau Base Estimator
    print(f"ℹ️ Tipe Model: {type(model)}")

except Exception as e:
    print(f"❌ ERROR FATAL: Gagal memuat file .pkl: {e}")

# --- 2. KONEKSI DATABASE ---
def get_db_connection():
    try:
        db = connector.connect(
            host='db',          # Sesuai service name di docker-compose
            user='root',
            password='14smartfarming14', 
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
    # A. Cek Baterai (Hard Rule) - Safety First
    bat_v = float(data['bat_v']) if data.get('bat_v') is not None else 0
    if bat_v <= 0:
        return 'dead', 'MATI', "Baterai Habis. Sensor Mati Total."

    # B. Persiapan Data (Handling None Value dengan default 0)
    ph = float(data['ph_water']) if data.get('ph_water') is not None else 0
    n = float(data['nitrogen']) if data.get('nitrogen') is not None else 0
    p = float(data['phosphorus']) if data.get('phosphorus') is not None else 0
    k = float(data['potassium_mg']) if data.get('potassium_mg') is not None else 0
    temp = float(data['temp_water']) if data.get('temp_water') is not None else 0
    humid = float(data['humidity']) if data.get('humidity') is not None else 0
    cond = float(data['conductivity']) if data.get('conductivity') is not None else 0
    fert = float(data['fertility_mg']) if data.get('fertility_mg') is not None else 0

    # C. Prediksi AI
    kondisi_ai = "Model Missing"
    
    if model:
        try:
            # [PENTING] Urutan kolom HARUS SAMA PERSIS dengan saat training (X_train)
            feature_data = {
                'pH Air': [ph],          
                'Nitrogen': [n],
                'Phosphorus': [p],
                'Kalium': [k],
                'Suhu Udara (°C)': [temp],
                'Kelembapan (%)': [humid],
                'Conductivity': [cond],
                'Fertility': [fert]
            }
            
            # Memaksa urutan kolom agar tidak acak
            cols_order = ['pH Air', 'Nitrogen', 'Phosphorus', 'Kalium', 
                          'Suhu Udara (°C)', 'Kelembapan (%)', 'Conductivity', 'Fertility']
            
            input_df = pd.DataFrame(feature_data, columns=cols_order)
            
            # Handle Scaling jika Scaler terpisah (Jika pipeline, ini tidak perlu)
            if scaler:
                input_final = scaler.transform(input_df)
            else:
                input_final = input_df
            
            # Lakukan Prediksi
            pred_idx = model.predict(input_final)
            
            # Ambil hasil pertama (karena input cuma 1 baris)
            raw_label = pred_idx[0]
            
            # Decode Label
            if label_encoder:
                try:
                    kondisi_ai = str(label_encoder.inverse_transform([raw_label])[0])
                except:
                    kondisi_ai = str(raw_label) # Fallback jika error decode
            else:
                # Mapping Manual (Sesuaikan dengan label training kamu: 0, 1, 2)
                # Contoh: 0=Critical, 1=Optimal, 2=Warning (Sesuaikan sendiri!)
                label_map = {0: "Critical", 1: "Optimal", 2: "Warning"}
                # Menggunakan get untuk menghindari error key not found
                kondisi_ai = label_map.get(raw_label, str(raw_label))
                
        except Exception as e:
            print(f"AI Prediction Error: {e}")
            kondisi_ai = "Error AI"

    # D. Logika Pesan Peringatan (Diagnosa Spesifik)
    positif_keywords = ["Optimal", "Baik", "Subur"]
    is_optimal = any(x.lower() in kondisi_ai.lower() for x in positif_keywords)

    if is_optimal:
        return 'active', kondisi_ai, "Tanaman Sehat. Nutrisi & Lingkungan Terjaga."
    
    else:
        # --- DIAGNOSA PENYEBAB MASALAH ---
        masalah = []

        # Logic Rule Base (Thresholds)
        if ph < 6.0: masalah.append("pH Asam")
        elif ph > 7.0: masalah.append("pH Basa")

        if n < 100: masalah.append("Kurang N")
        elif n > 150: masalah.append("N Tinggi")

        if p < 30: masalah.append("Kurang P")
        elif p > 50: masalah.append("P Tinggi")

        if k < 100: masalah.append("Kurang K")
        elif k > 150: masalah.append("K Tinggi")

        if temp < 16: masalah.append("Suhu Dingin")
        elif temp > 23: masalah.append("Suhu Panas")

        if humid < 60: masalah.append("Udara Kering")
        elif humid > 75: masalah.append("Terlalu Lembab")

        # Susun Pesan
        if not masalah:
            pesan_final = "Terdeteksi anomali pola data (Cek Sensor)."
        else:
            pesan_final = ", ".join(masalah) # Menggabungkan list jadi string rapi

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
            cur.execute("""
                SELECT * FROM sensor_log 
                WHERE sensor_id = %s 
                ORDER BY recorded_at DESC LIMIT 1
            """, (sensor['id'],))
            last_log = cur.fetchone()

            if last_log:
                status_baru, _, _ = analyze_sensor_condition(last_log)
                timestamp_terbaru = last_log['recorded_at']
                
                cur.execute("UPDATE sensor SET status = %s, last_active = %s WHERE id = %s", 
                           (status_baru, timestamp_terbaru, sensor['id']))
        
        db.commit()
    except Exception as e:
        print(f"Gagal update otomatis: {e}")
    finally:
        # Selalu tutup koneksi di block finally
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()

# --- 5. ROUTES ---

@app.route('/')
def index():
    update_semua_status_sensor() 
    db = get_db_connection()
    if not db: return "Database Error", 500

    try:
        cur = db.cursor(dictionary=True)

        # Ambil Data Nodes
        cur.execute("SELECT * FROM sensor")
        nodes = cur.fetchall()

        # Pagination Logic
        per_page = 14 
        page = request.args.get('page', 1, type=int)
        offset = (page - 1) * per_page

        cur.execute("SELECT COUNT(*) as total FROM sensor_log")
        res_total = cur.fetchone()
        total_data = res_total['total'] if res_total else 0
        total_pages = math.ceil(total_data / per_page)

        # Ambil Log Data untuk Tabel
        cur.execute("""
            SELECT sensor.dev_eui, sensor_log.*
            FROM sensor_log 
            JOIN sensor ON sensor_log.sensor_id = sensor.id 
            ORDER BY sensor_log.recorded_at DESC LIMIT %s OFFSET %s
        """, (per_page, offset))
        logs = cur.fetchall()

        # Ambil Data Grafik (14 data terakhir global atau per sensor - di sini global)
        cur.execute("""
            SELECT recorded_at, bat_v, ph_water, nitrogen, phosphorus, 
                potassium_mg, temp_water, humidity, conductivity, fertility_mg
            FROM sensor_log ORDER BY recorded_at DESC LIMIT 14
        """)
        chart_raw = cur.fetchall()[::-1] # Reverse biar urut waktu

        chart_data = {
            'labels': [row['recorded_at'].strftime('%Y-%m-%d %H:%M:%S') for row in chart_raw],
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

        return render_template('dashboard.html', 
                            nodes=nodes, logs=logs, chart_data=chart_data,
                            current_page=page, total_pages=total_pages)
    except Exception as e:
        print(f"Error Index: {e}")
        return f"Error loading dashboard: {e}", 500
    finally:
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()

@app.route('/detail/<int:sensor_id>')
def detail(sensor_id):
    db = get_db_connection()
    if not db: return "DB Error", 500
    
    try:
        cur = db.cursor(dictionary=True)
        cur.execute("""
            SELECT sensor.name, sensor.status, sensor.last_active, sensor_log.* FROM sensor 
            LEFT JOIN sensor_log ON sensor.id = sensor_log.sensor_id 
            WHERE sensor.id = %s 
            ORDER BY sensor_log.recorded_at DESC LIMIT 1
        """, (sensor_id,))
        data = cur.fetchone()
        
        if not data: return "Data tidak ditemukan", 404

        # AI Analysis Result
        ai_result = None
        if data['ph_water'] is not None:
            status_db, status_display, message = analyze_sensor_condition(data)
            
            # Mapping UI Class
            alert_class = "alert-success"
            icon = "bi-check-circle-fill"
            
            if status_db == 'warning':
                alert_class = "alert-warning"
                icon = "bi-exclamation-triangle-fill"
            elif status_db == 'dead':
                alert_class = "alert-danger blink-bg"
                icon = "bi-x-octagon-fill"

            ai_result = {
                'kondisi': status_display, 
                'kontrol': {
                    'action': "MODE SLEEP" if status_db == 'active' else "MODE AKTIF",
                    'message': message,
                    'class': alert_class,
                    'icon': icon
                }
            }

        return render_template('detail.html', data=data, ai=ai_result)
    finally:
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()

@app.route('/api/data')
def get_data():
    update_semua_status_sensor()
    db = get_db_connection()
    if not db: return jsonify({'error': 'db error'}), 500

    try:
        cur = db.cursor(dictionary=True)
        
        cur.execute("SELECT id, name, status, dev_eui, last_active FROM sensor")
        nodes = cur.fetchall()
        
        # Format last_active ke string
        for n in nodes:
            if n['last_active']:
                n['last_active'] = n['last_active'].strftime('%Y-%m-%d %H:%M:%S')
        
        cur.execute("""SELECT recorded_at, bat_v, ph_water, nitrogen, phosphorus, 
                    potassium_mg, temp_water, humidity, conductivity, fertility_mg
                    FROM sensor_log ORDER BY recorded_at DESC LIMIT 14""")
        chart_raw = cur.fetchall()[::-1]
        
        chart_data = {
            'labels': [r['recorded_at'].strftime('%H:%M:%S') for r in chart_raw],
            'bat_v': [r['bat_v'] for r in chart_raw],
            'ph': [r['ph_water'] for r in chart_raw],
            # ... (lanjutkan sisa field sama seperti sebelumnya) ...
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

        return jsonify({'nodes': nodes, 'chart_data': chart_data, 'logs': logs})
    finally:
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()

@app.route('/api/detail/<int:sensor_id>')
def get_detail_json(sensor_id):
    db = get_db_connection()
    if not db: return jsonify({'error': 'db error'}), 500
    
    try:
        cur = db.cursor(dictionary=True)
        cur.execute("""
            SELECT sensor.name, sensor.status, sensor.last_active, sensor_log.* FROM sensor 
            LEFT JOIN sensor_log ON sensor.id = sensor_log.sensor_id 
            WHERE sensor.id = %s 
            ORDER BY sensor_log.recorded_at DESC LIMIT 1
        """, (sensor_id,))
        data = cur.fetchone()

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
    finally:
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()

if __name__ == '__main__':
    # Gunakan host 0.0.0.0 agar bisa diakses dari luar container Docker
    app.run(host='0.0.0.0', port=5000, debug=True)