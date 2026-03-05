import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
import mysql.connector
from mysql.connector import Error
import math
from flask import Flask, render_template, jsonify, request
import pickle
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

app = Flask(__name__)

# ==========================================
# 1. KONFIGURASI & LOAD MODEL AI
# ==========================================

# --- A. Konfigurasi Database ---
# Ubah host jika menggunakan 'localhost' jika jalan manual (tanpa Docker), gunakan 'db' jika pakai Docker
db_config = {
    'host': 'db', 
    'user': 'root',
    'password': '14smartfarming14',     # Kosongkan jika menggunakan XAMPP, Masukkan 14smartfarming14 jika menggunakan Docker
    'database': 'smart_farming_db'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"❌ Error Koneksi Database: {e}")
        return None

# --- B. Load Model AI (.pkl) ---
model = None
label_encoder = None
scaler = None

try:
    with open('svm_barley_model.pkl', 'rb') as f:
        artifact = pickle.load(f)
    
    if isinstance(artifact, dict):
        model = artifact.get('model')
        label_encoder = artifact.get('label_encoder')
        scaler = artifact.get('scaler')
    else:
        model = artifact
        
    print("✅ Model AI Berhasil Dimuat!")
except Exception as e:
    print(f"⚠️ Peringatan: Gagal memuat model AI. Pastikan file .pkl ada. Error: {e}")

# --- C. Variable Global (Live Buffer) ---
# Menyimpan data sensor terakhir di RAM untuk Real-time View
current_sensor_data = {} 


# ==========================================
# 2. LOGIKA INTELLIGENCE (FUNGSI BANTU)
# ==========================================
def analyze_sensor_condition(data):
    """
    Menganalisa data sensor menggunakan AI dan Rule-Based.
    Return: (status_code, status_display, message)
    """
    # 1. Cek Fisik (Baterai)
    bat_v = float(data.get('bat_v', 0))
    if bat_v <= 0:
        return 'dead', 'MATI', "Baterai Habis/Sensor Mati."

    # 2. Siapkan Data
    try:
        features = {
            'pH Air': [float(data.get('ph_water', 0) or data.get('ph', 0))],
            'Nitrogen': [float(data.get('nitrogen', 0) or data.get('n', 0))],
            'Phosphorus': [float(data.get('phosphorus', 0) or data.get('p', 0))],
            'Kalium': [float(data.get('potassium_mg', 0) or data.get('k', 0))],
            'Suhu Udara (°C)': [float(data.get('temp_water', 0) or data.get('temp', 0))],
            'Kelembapan (%)': [float(data.get('humidity', 0) or data.get('moist', 0))],
            'Conductivity': [float(data.get('conductivity', 0) or data.get('ec', 0))],
            'Salinity': [float(data.get('salinity', 0) or data.get('salinity', 0))]
        }
    except:
        return 'warning', 'Error Data', 'Format data sensor tidak valid.'

    # 3. Prediksi AI
    kondisi_ai = "Unknown"
    if model:
        try:
            # Pastikan urutan kolom sesuai training
            cols_order = ['pH Air', 'Nitrogen', 'Phosphorus', 'Kalium', 
                          'Suhu Udara (°C)', 'Kelembapan (%)', 'Conductivity', 'Salinity']
            input_df = pd.DataFrame(features, columns=cols_order)
            
            if scaler:
                input_final = scaler.transform(input_df)
            else:
                input_final = input_df
            
            pred_idx = model.predict(input_final)[0]
            
            if label_encoder:
                kondisi_ai = str(label_encoder.inverse_transform([pred_idx])[0])
            else:
                # Fallback map jika label encoder tidak ada
                label_map = {0: "Critical", 1: "Optimal", 2: "Warning"}
                kondisi_ai = label_map.get(pred_idx, str(pred_idx))
        except Exception as e:
            print(f"AI Error: {e}")
            kondisi_ai = "AI Error"

    # 4. Tentukan Status Akhir & Pesan
    positif_keywords = ["Optimal", "Baik", "Subur", "Sehat"]
    is_optimal = any(x.lower() in kondisi_ai.lower() for x in positif_keywords)

    if is_optimal:
        return 'active', kondisi_ai, "Kondisi Tanaman Optimal."
    else:
        # Generate diagnosa manual jika AI bilang tidak optimal
        masalah = []
        ph = features['pH Air'][0]
        n = features['Nitrogen'][0]
        
        if ph < 6.0: masalah.append("pH Asam")
        elif ph > 7.5: masalah.append("pH Basa")
        if n < 100: masalah.append("Kurang Nitrogen")
        
        pesan_final = ", ".join(masalah) if masalah else "Perlu Pengecekan Rutin."
        return 'warning', kondisi_ai, pesan_final


# ==========================================
# 3. API INPUT (CORE SYSTEM)
# ==========================================
@app.route('/api/sensor/input', methods=['POST'])
def receive_sensor_data():
    global current_sensor_data
    
    try:
        raw_data = request.json
        dev_eui = raw_data.get('dev_eui')
        
        # --- A. Update Live Data (RAM) ---
        # Normalisasi nama field agar seragam antara Arduino JSON dan Database
        processed_data = {
            "dev_eui": dev_eui,
            "bat_v": raw_data.get('bat_v'),
            "ph_water": raw_data.get('ph'),
            "nitrogen": raw_data.get('n'),
            "phosphorus": raw_data.get('p'),
            "potassium_mg": raw_data.get('k'),
            "temp_water": raw_data.get('temp'),
            "humidity": raw_data.get('moist'),
            "conductivity": raw_data.get('ec'),
            "salinity": raw_data.get('salinity'), # Mapping salinity ke Salinity
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }
        
        # Simpan ke RAM Global
        current_sensor_data[dev_eui] = processed_data

        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "DB Connection Failed"}), 500
        cursor = conn.cursor()

        # --- B. Cek & Update Status Sensor ---
        cursor.execute("SELECT id FROM sensor WHERE dev_eui = %s", (dev_eui,))
        sensor_row = cursor.fetchone()

        if sensor_row:
            sensor_id = sensor_row[0]
            
            # 1. Jalankan Diagnosa AI Langsung
            status_code, status_msg, _ = analyze_sensor_condition(processed_data)
            
            # 2. Update Status 'active'/'warning' dan Last Active ke Database
            cursor.execute("""
                UPDATE sensor 
                SET last_active = NOW(), status = %s 
                WHERE id = %s
            """, (status_code, sensor_id))
            conn.commit()

            # --- C. Logic Filter Waktu (Simpan History) ---
            # Cek kapan terakhir kali disimpan ke log
            cursor.execute("""
                SELECT recorded_at FROM sensor_log 
                WHERE sensor_id = %s 
                ORDER BY recorded_at DESC LIMIT 1
            """, (sensor_id,))
            last_log = cursor.fetchone()

            should_save = False
            if last_log is None:
                should_save = True # Data pertama kali
            else:
                last_time = last_log[0]
                time_diff = datetime.now() - last_time
                # Interval simpan: 3 Jam = 10800 detik
                if time_diff.total_seconds() >= 10800: 
                    should_save = True
                    print(f"✅ [LOG] Data {dev_eui} disimpan (Interval > 3 Jam)")
                else:
                    print(f"⏳ [SKIP] Data {dev_eui} diterima (Hanya Live View)")

            if should_save:
                sql = """INSERT INTO sensor_log 
                         (sensor_id, bat_v, ph_water, nitrogen, phosphorus, potassium_mg, 
                          temp_water, humidity, conductivity, salinity, recorded_at) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())"""
                val = (sensor_id, processed_data['bat_v'], processed_data['ph_water'], 
                       processed_data['nitrogen'], processed_data['phosphorus'], 
                       processed_data['potassium_mg'], processed_data['temp_water'], 
                       processed_data['humidity'], processed_data['conductivity'], 
                       processed_data['salinity'])
                cursor.execute(sql, val)
                conn.commit()

            response = {"status": "success", "ai_status": status_msg, "saved_to_history": should_save}
        else:
            response = {"status": "error", "message": "Sensor belum terdaftar di DB"}

        cursor.close()
        conn.close()
        return jsonify(response), 200

    except Exception as e:
        print(f"❌ Error Processing Data: {e}")
        return jsonify({"error": str(e)}), 500


# ==========================================
# 4. ROUTE HALAMAN WEB
# ==========================================

@app.route('/')
def index():
    # Menggunakan logika app.py (Lengkap dengan pagination & Log)
    db = get_db_connection()
    if not db: return "Database Error", 500

    try:
        cur = db.cursor(dictionary=True)

        # Ambil Nodes untuk Status Cards (Warna-warni)
        cur.execute("SELECT * FROM sensor")
        nodes = cur.fetchall()

        # Pagination Dashboard
        per_page = 14 
        page = request.args.get('page', 1, type=int)
        offset = (page - 1) * per_page

        cur.execute("SELECT COUNT(*) as total FROM sensor_log")
        total_data = cur.fetchone()['total']
        total_pages = math.ceil(total_data / per_page)

        # Data Log Tabel
        cur.execute("""
            SELECT sensor.dev_eui, sensor_log.*
            FROM sensor_log 
            JOIN sensor ON sensor_log.sensor_id = sensor.id 
            ORDER BY sensor_log.recorded_at DESC LIMIT %s OFFSET %s
        """, (per_page, offset))
        logs = cur.fetchall()

        # Data Grafik (Ambil 20 data terakhir global)
        cur.execute("""
            SELECT recorded_at, bat_v, ph_water, nitrogen, phosphorus, 
                potassium_mg, temp_water, humidity, conductivity, salinity
            FROM sensor_log ORDER BY recorded_at DESC LIMIT 20
        """)
        chart_raw = cur.fetchall()[::-1] # Balik urutan

        chart_data = {
            'labels': [row['recorded_at'].strftime('%Y-%m-%d %H:%M') for row in chart_raw],
            'ph': [row['ph_water'] for row in chart_raw],
            'conductivity': [row['conductivity'] for row in chart_raw],
            'temp_water': [row['temp_water'] for row in chart_raw],
            # ... tambahkan field lain jika diperlukan di grafik.js
        }

        return render_template('dashboard.html', 
                            nodes=nodes, logs=logs, chart_data=chart_data,
                            current_page=page, total_pages=total_pages)
    finally:
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()


@app.route('/detail/<int:sensor_id>')
def detail(sensor_id):
    db = get_db_connection()
    if not db: return "DB Error", 500
    
    try:
        cur = db.cursor(dictionary=True)
        # Ambil info sensor (terutama DevEUI untuk JS)
        cur.execute("SELECT dev_eui, name FROM sensor WHERE id = %s", (sensor_id,))
        sensor = cur.fetchone()
        
        if not sensor: return "Sensor tidak ditemukan", 404

        # Ambil data history terakhir dari DB untuk tampilan awal
        cur.execute("""
            SELECT * FROM sensor_log 
            WHERE sensor_id = %s 
            ORDER BY recorded_at DESC LIMIT 1
        """, (sensor_id,))
        last_log = cur.fetchone()

        # Hitung Analisis AI untuk data terakhir DB
        ai_result = None
        if last_log:
            status_db, status_display, message = analyze_sensor_condition(last_log)
            
            # Styling UI berdasarkan hasil diagnosa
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
                    'message': message,
                    'class': alert_class,
                    'icon': icon
                }
            }

        # Render template, kirim dev_eui agar custom.js bisa fetch live data
        return render_template('detail.html', 
                               data=last_log, 
                               ai=ai_result, 
                               dev_eui_dari_flask=sensor['dev_eui'], # PENTING UNTUK JS
                               name=sensor['name'])
    finally:
        if 'cur' in locals() and cur: cur.close()
        if 'db' in locals() and db: db.close()


# ==========================================
# 5. API OUTPUT (UNTUK FRONTEND JS)
# ==========================================

@app.route('/api/sensor/latest/<string:dev_eui>', methods=['GET'])
def get_latest_sensor_data(dev_eui):
    """
    API ini dipanggil oleh custom.js di halaman Detail.
    Mengambil data dari RAM (Live Buffer).
    """
    # 1. Cek Data di RAM (Paling Fresh)
    data = current_sensor_data.get(dev_eui)
    
    if not data:
        # Jika RAM kosong (misal setelah restart server), ambil dari DB
        db = get_db_connection()
        cur = db.cursor(dictionary=True)
        cur.execute("""
            SELECT ph_water as ph, conductivity as ec, temp_water as temp_water, 
                   humidity as humidity, nitrogen as n, phosphorus as p, 
                   potassium_mg as k, salinity 
            FROM sensor_log 
            JOIN sensor ON sensor_log.sensor_id = sensor.id
            WHERE sensor.dev_eui = %s 
            ORDER BY recorded_at DESC LIMIT 1
        """, (dev_eui,))
        data = cur.fetchone()
        cur.close()
        db.close()
    
    return jsonify(data) if data else (jsonify({"error": "No data"}), 404)

@app.route('/api/data')
def get_dashboard_data():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = """
            SELECT 
                sensor.dev_eui, 
                sensor_log.bat_v, 
                sensor_log.ph_water,      
                sensor_log.nitrogen,      
                sensor_log.phosphorus,    
                sensor_log.potassium_mg,  
                sensor_log.temp_water,    
                sensor_log.humidity,      
                sensor_log.conductivity,  
                sensor_log.salinity,
                DATE_FORMAT(sensor_log.recorded_at, '%H:%i:%s') as time_str
            FROM sensor_log 
            JOIN sensor ON sensor_log.sensor_id = sensor.id 
            ORDER BY sensor_log.recorded_at DESC LIMIT 14
        """
        cursor.execute(query)
        logs = cursor.fetchall()
        
        # 2. Ambil Status Node (Untuk Kotak Warna-warni)
        cursor.execute("SELECT id, name, status, dev_eui, last_active FROM sensor")
        nodes = cursor.fetchall()
        
        cursor.close()
        conn.close()

        # 3. Format Data untuk Grafik (Balik urutan agar time berjalan ke kanan)
        logs_reversed = logs[::-1] 
        
        chart_data = {
            "labels": [row['time_str'] for row in logs_reversed],
            "bat_v": [row['bat_v'] for row in logs_reversed],
            "ph": [row['ph_water'] for row in logs_reversed],
            "nitrogen": [row['nitrogen'] for row in logs_reversed],      
            "phosphorus": [row['phosphorus'] for row in logs_reversed],  
            "potassium": [row['potassium_mg'] for row in logs_reversed], 
            "temp_water": [row['temp_water'] for row in logs_reversed],
            "humidity": [row['humidity'] for row in logs_reversed],
            "conductivity": [row['conductivity'] for row in logs_reversed],
            "salinity": [row['salinity'] for row in logs_reversed]  
        }

        # Format Nodes untuk JSON
        nodes_response = []
        for n in nodes:
            nodes_response.append({
                "id": n['id'],
                "status": n['status']
            })

        return jsonify({
            "chart_data": chart_data,
            "nodes": nodes_response
        })

    except Exception as e:
        print("Error Dashboard API:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Menjalankan di host 0.0.0.0 agar bisa diakses LAN/WiFi
    app.run(host='0.0.0.0', port=5000, debug=True)