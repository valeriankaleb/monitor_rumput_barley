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
# import requests
# from flask_apscheduler import APScheduler
# import atexit

app = Flask(__name__)

# --- 0. LOAD MODEL AI (SVM) ---
try:
    with open('svm_barley_model.pkl', 'rb') as f:
        artifact = pickle.load(f)
    model = artifact['model']
    label_encoder = artifact['label_encoder']
    print("Model AI Berhasil Dimuat!")
except FileNotFoundError:
    model = None
    print("PERINGATAN: File 'svm_barley_model.pkl' tidak ditemukan. Fitur AI dimatikan.")
except Exception as e:
    model = None
    print(f"Error memuat model: {e}")

# --- 1. KONEKSI DATABASE ---
def get_db_connection():
    try:
        db = connector.connect(
            host='db',
            user='root',
            password='14smartfarming14',
            database='smart_farming_db'
        )
        return db
    except Error as e:
        print(f"Error menghubungkan ke database: {e}")
        return None

# --- FUNGSI MAPPING DATA (SESUAIKAN DENGAN JSON DARI API SENSOR) ---
# def map_api_to_db(json_data):
#     """
#     Fungsi ini menerjemahkan JSON dari API luar ke format Database kita.
#     Contoh JSON dari API: {'battery': 12, 'ph_val': 7.0, 'temperature': 25}
#     """
#     return {
#         'bat_v': json_data.get('battery', 0),       # Ambil 'battery', jika tidak ada default 0
#         'ph_water': json_data.get('ph_val', 0),
#         'ec_tds': json_data.get('ec', 0),
#         'temp_water': json_data.get('water_temp', 0),
#         'do': json_data.get('dissolved_oxygen', 0),
#         'temp_udara': json_data.get('air_temp', 0),
#         'humid': json_data.get('humidity', 0),
#         'light': json_data.get('lux', 0),
#         'co2_level': json_data.get('co2', 0)
#     }

# --- FUNGSI UTAMA PENGAMBILAN DATA (VERSI DATABASE) ---
# def fetch_external_sensor_data():
#     print("--- MULAI MENGAMBIL DATA DARI API SENSOR (VIA DB) ---")
#     db = get_db_connection()
#     if not db: return

#     try:
#         cur = db.cursor(dictionary=True) # Pakai dictionary cursor agar bisa panggil row['api_url']
        
#         # 1. Ambil semua sensor yang punya API URL
#         cur.execute("SELECT id, api_url FROM sensor WHERE api_url IS NOT NULL AND api_url != ''")
#         sensors = cur.fetchall()
        
#         for sensor in sensors:
#             sensor_id = sensor['id']
#             api_url = sensor['api_url']
            
#             try:
#                 # 2. Request ke API Sensor
#                 # response = requests.get(api_url, timeout=10) # Uncomment ini nanti
                
#                 # Simulasi jika request sukses (HAPUS BLOK IF INI SAAT SUDAH ADA SENSOR ASLI)
#                 # if True: 
#                 #     # Data palsu hanya contoh struktur
#                 #     raw_data = {'battery': 12.5, 'ph_val': 7.0, 'ec': 1200, 'water_temp': 25, 
#                 #                 'dissolved_oxygen': 6.5, 'air_temp': 28, 'humidity': 60, 
#                 #                 'lux': 1000, 'co2': 400} 
#                 #     status_code = 200
                
#                 # BLOK ASLI (Uncomment nanti):
#                 # if response.status_code == 200:
#                 #     raw_data = response.json()
#                 #     clean_data = map_api_to_db(raw_data) # Pastikan fungsi map_api_to_db sudah ada
                
#                 #     # 3. Masukkan ke Database (sensor_log)
#                 #     query = """
#                 #         INSERT INTO sensor_log 
#                 #         (sensor_id, bat_v, ph_water, ec_tds, temp_water, do, temp_udara, humid, light, co2_level, recorded_at)
#                 #         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
#                 #     """
#                 #     val = (
#                 #         sensor_id, 
#                 #         clean_data['bat_v'], clean_data['ph_water'], clean_data['ec_tds'], 
#                 #         clean_data['temp_water'], clean_data['do'], clean_data['temp_udara'], 
#                 #         clean_data['humid'], clean_data['light'], clean_data['co2_level']
#                 #     )
#                 #     cur.execute(query, val)
#                 #     
#                 #     # 4. Update Status Sensor jadi 'active' & update Last Active
#                 #     cur.execute("UPDATE sensor SET status='active', last_active=NOW() WHERE id=%s", (sensor_id,))
#                 #     print(f"Sukses ambil data Sensor ID {sensor_id}")
#                 #     db.commit() # Commit per sensor agar kalau satu gagal, yang lain tetap masuk
                
#                 # else:
#                 #     print(f"Gagal Sensor ID {sensor_id}: Status {response.status_code}")

#             except Exception as e:
#                 print(f"Error koneksi ke Sensor ID {sensor_id} ({api_url}): {e}")
#                 # Opsional: Tandai sensor dead jika gagal connect
#                 # cur.execute("UPDATE sensor SET status='dead' WHERE id=%s", (sensor_id,))
#                 # db.commit()
        
#         cur.close()
#         db.close()
#         print("--- SELESAI PENGAMBILAN DATA ---")

#     except Exception as e:
#         print(f"Database Error di Scheduler: {e}")

# --- SETUP SCHEDULER (UNCOMMENT UNTUK MENGAKTIFKAN PEREKAMAN OTOMATIS) ---
# scheduler = APScheduler()
# scheduler.init_app(app)
# scheduler.start()

# # Atur jadwal: Jalan setiap hari jam 06:00 pagi
# @scheduler.task('cron', id='do_daily_fetch', hour=6, minute=0)
# def scheduled_task():
#     with app.app_context():
#         fetch_external_sensor_data()

# # Opsi Lain: Jalan setiap 1 jam
# # @scheduler.task('interval', id='do_hourly_fetch', hours=1)
# # def interval_task():
# #     with app.app_context():
# #         fetch_external_sensor_data()

# --- 2. FITUR OTOMATISASI STATUS ---
def update_semua_status_sensor():
    db = get_db_connection()
    if not db: return

    try:
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT id FROM sensor")
        sensors = cur.fetchall()

        for sensor in sensors:
            cur.execute("SELECT * FROM sensor_log WHERE sensor_id = %s ORDER BY recorded_at DESC LIMIT 1", (sensor['id'],))
            last_log = cur.fetchone()

            if last_log:
                status_baru = 'active'
                
                # --- LOGIKA BATERAI HABIS (PRIORITAS UTAMA) ---
                bat_v = float(last_log['bat_v']) if last_log['bat_v'] is not None else 0
                
                if bat_v <= 0:
                    # Jika baterai 0, sensor dianggap MATI total
                    status_baru = 'dead'
                else:
                    # --- LOGIKA AI (JIKA BATERAI ADA) ---
                    if model:
                        try:
                            ec_val = float(last_log['ec_tds']) if last_log['ec_tds'] else 0
                            features = pd.DataFrame([{
                                'pH Air': float(last_log['ph_water']),
                                'EC (mS/cm)': ec_val,
                                'TDS (ppm)': ec_val * 500,
                                'Suhu Air (°C)': float(last_log['temp_water']),
                                'DO (mg/L)': float(last_log['do']),
                                'Suhu Udara (°C)': float(last_log['temp_udara']),
                                'Kelembapan (%)': float(last_log['humid']),
                                'Intensitas Cahaya (Lux)': float(last_log['light']),
                                'CO2 (ppm)': float(last_log['co2_level'])
                            }])
                            pred_idx = model.predict(features)
                            kondisi_teks = str(label_encoder.inverse_transform(pred_idx)[0])

                            if "Optimal" in kondisi_teks or "Baik" in kondisi_teks:
                                status_baru = 'active'
                            elif "Kritis" in kondisi_teks or "Ekstrem" in kondisi_teks:
                                status_baru = 'dead'
                            else:
                                status_baru = 'warning'
                        except:
                            pass 

                # UPDATE DATABASE
                timestamp_terbaru = last_log['recorded_at']
                query_update = "UPDATE sensor SET status = %s, last_active = %s WHERE id = %s"
                cur.execute(query_update, (status_baru, timestamp_terbaru, sensor['id']))
        
        db.commit()
        cur.close()
        db.close()
        
    except Exception as e:
        print(f"Gagal update otomatis: {e}")

# --- HELPER: FORMAT OUTPUT DETAIL ---
def tentukan_aksi_detail(kondisi_prediksi):
    # (Sama seperti sebelumnya, hanya untuk tampilan detail page)
    kondisi_str = str(kondisi_prediksi)
    if "Optimal" in kondisi_str or "Baik" in kondisi_str:
        return {"status_code": "AMAN", "action": "SISTEM MENYALA", "class": "alert-success", "icon": "bi-check-circle-fill", "message": "Kondisi Stabil."}
    elif "Kritis" in kondisi_str or "Ekstrem" in kondisi_str:
        return {"status_code": "BAHAYA", "action": "MATIKAN SISTEM", "class": "alert-danger blink-bg", "icon": "bi-x-octagon-fill", "message": "Bahaya terdeteksi!"}
    else:
        return {"status_code": "WARNING", "action": "WASPADA", "class": "alert-warning", "icon": "bi-exclamation-triangle-fill", "message": "Periksa parameter."}


# --- 3. ROUTE DASHBOARD ---
@app.route('/')
def index():
    # 1. JALANKAN UPDATE OTOMATIS SEBELUM LOAD HALAMAN
    update_semua_status_sensor()

    # 2. Ambil Data (Sekarang statusnya sudah terupdate AI)
    db = get_db_connection()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT * FROM sensor")
    nodes = cur.fetchall()

    # Pagination Logic
    per_page = 14 
    page = request.args.get('page', 1, type=int)
    offset = (page - 1) * per_page

    cur.execute("SELECT COUNT(*) as total FROM sensor_log")
    total_data = cur.fetchone()['total']
    total_pages = math.ceil(total_data / per_page)

    query_logs = """
        SELECT sensor.dev_eui, sensor_log.* FROM sensor_log 
        JOIN sensor ON sensor_log.sensor_id = sensor.id 
        ORDER BY sensor_log.recorded_at DESC 
        LIMIT %s OFFSET %s
    """
    cur.execute(query_logs, (per_page, offset))
    logs = cur.fetchall()

    # Chart Data
    query_chart = "SELECT * FROM sensor_log ORDER BY recorded_at DESC LIMIT 14"
    cur.execute(query_chart)
    chart_raw = cur.fetchall()
    chart_raw = chart_raw[::-1]

    chart_data = {
        'labels': [row['recorded_at'].strftime('%Y-%m-%d %H:%M:%S WIB') for row in chart_raw],
        'bat_v': [row['bat_v'] for row in chart_raw],
        'ph': [row['ph_water'] for row in chart_raw],
        'do': [row['do'] for row in chart_raw],
        'temp_water': [row['temp_water'] for row in chart_raw],
        'temp_udara': [row['temp_udara'] for row in chart_raw],
        'humid': [row['humid'] for row in chart_raw],
        'ec': [row['ec_tds'] for row in chart_raw],
        'light': [row['light'] for row in chart_raw],
        'co2': [row['co2_level'] for row in chart_raw]
    }

    cur.close()
    db.close()

    return render_template('dashboard.html', 
                           nodes=nodes, 
                           logs=logs, 
                           chart_data=chart_data,
                           current_page=page,
                           total_pages=total_pages)

@app.route('/detail/<int:sensor_id>')
def detail(sensor_id):
    db = get_db_connection()
    cur = db.cursor(dictionary=True)

    query = """
        SELECT sensor.name, sensor.status, sensor.last_active, sensor_log.* FROM sensor 
        LEFT JOIN sensor_log ON sensor.id = sensor_log.sensor_id 
        WHERE sensor.id = %s 
        ORDER BY sensor_log.recorded_at DESC LIMIT 1
    """
    cur.execute(query, (sensor_id,))
    data = cur.fetchone()
    cur.close()
    db.close()

    if not data:
        return "Data sensor tidak ditemukan", 404

    # AI Prediction untuk Detail Page (Menampilkan teks lengkap)
    ai_result = None
    if model and data['ph_water'] is not None:
        try:
            ec_val = float(data['ec_tds']) if data['ec_tds'] else 0
            tds_est = ec_val * 500
            
            features = pd.DataFrame([{
                'pH Air': float(data['ph_water']),
                'EC (mS/cm)': ec_val,
                'TDS (ppm)': tds_est,
                'Suhu Air (°C)': float(data['temp_water']),
                'DO (mg/L)': float(data['do']),
                'Suhu Udara (°C)': float(data['temp_udara']),
                'Kelembapan (%)': float(data['humid']),
                'Intensitas Cahaya (Lux)': float(data['light']),
                'CO2 (ppm)': float(data['co2_level'])
            }])

            pred_idx = model.predict(features)
            kondisi_teks = label_encoder.inverse_transform(pred_idx)[0]
            kontrol = tentukan_aksi_detail(kondisi_teks)
            
            ai_result = {'kondisi': kondisi_teks, 'kontrol': kontrol}
        except Exception:
            ai_result = {'kondisi': "Error", 'kontrol': tentukan_aksi_detail("Error")}

    return render_template('detail.html', data=data, ai=ai_result)

@app.route('/api/detail/<int:sensor_id>')
def get_detail_json(sensor_id):
    db = get_db_connection()
    cur = db.cursor(dictionary=True)

    query = """
        SELECT sensor.name, sensor.status, sensor.last_active, sensor_log.* FROM sensor 
        LEFT JOIN sensor_log ON sensor.id = sensor_log.sensor_id 
        WHERE sensor.id = %s 
        ORDER BY sensor_log.recorded_at DESC LIMIT 1
    """
    cur.execute(query, (sensor_id,))
    data = cur.fetchone()
    cur.close()
    db.close()

    if not data:
        return jsonify({'error': 'Not found'}), 404
    
    # Format Tanggal agar bisa dibaca JS
    if data['recorded_at']:
        data['recorded_at'] = data['recorded_at'].strftime('%Y-%m-%d %H:%M:%S WIB')
    if data['last_active']:
        data['last_active'] = data['last_active'].strftime('%Y-%m-%d %H:%M:%S WIB')

    # AI Analysis Realtime
    ai_result = None
    if model and data['ph_water'] is not None:
        try:
            ec_val = float(data['ec_tds']) if data['ec_tds'] else 0
            tds_est = ec_val * 500
            features = pd.DataFrame([{
                'pH Air': float(data['ph_water']),
                'EC (mS/cm)': ec_val,
                'TDS (ppm)': tds_est,
                'Suhu Air (°C)': float(data['temp_water']),
                'DO (mg/L)': float(data['do']),
                'Suhu Udara (°C)': float(data['temp_udara']),
                'Kelembapan (%)': float(data['humid']),
                'Intensitas Cahaya (Lux)': float(data['light']),
                'CO2 (ppm)': float(data['co2_level'])
            }])
            pred_idx = model.predict(features)
            kondisi_teks = str(label_encoder.inverse_transform(pred_idx)[0])
            kontrol = tentukan_aksi_detail(kondisi_teks)
            ai_result = {'kondisi': kondisi_teks, 'kontrol': kontrol}
        except Exception:
             ai_result = {'kondisi': "Error", 'kontrol': tentukan_aksi_detail("Error")}

    return jsonify({'data': data, 'ai': ai_result})

@app.route('/api/data')
def get_realtime_data():
    # 1. Jalankan Logika AI Update Status
    update_semua_status_sensor()

    db = get_db_connection()
    cur = db.cursor(dictionary=True)

    # 2. Ambil Data Node Terbaru (Untuk Status Warna)
    cur.execute("SELECT * FROM sensor")
    nodes = cur.fetchall()

    # 3. Ambil Data Grafik Terbaru
    query_chart = "SELECT * FROM sensor_log ORDER BY recorded_at DESC LIMIT 15"
    cur.execute(query_chart)
    chart_raw = cur.fetchall()
    chart_raw = chart_raw[::-1] 

    # Format Data Grafik
    chart_data = {
        'labels': [row['recorded_at'].strftime('%Y-%m-%d %H:%M:%S WIB') for row in chart_raw],
        'bat_v': [row['bat_v'] for row in chart_raw],
        'ph': [row['ph_water'] for row in chart_raw],
        'do': [row['do'] for row in chart_raw],
        'temp_water': [row['temp_water'] for row in chart_raw],
        'temp_udara': [row['temp_udara'] for row in chart_raw],
        'humid': [row['humid'] for row in chart_raw],
        'ec': [row['ec_tds'] for row in chart_raw],
        'light': [row['light'] for row in chart_raw],
        'co2': [row['co2_level'] for row in chart_raw]
    }

    # 4. AMBIL DATA LOG TABEL (BARU)
    # Kita ambil 14 data terbaru agar tabel selalu fresh
    query_logs = """
        SELECT sensor.dev_eui, sensor_log.* FROM sensor_log 
        JOIN sensor ON sensor_log.sensor_id = sensor.id 
        ORDER BY sensor_log.recorded_at DESC 
        LIMIT 14
    """
    cur.execute(query_logs)
    logs_raw = cur.fetchall()
    
    # Format tanggal log menjadi string agar tidak error saat di-JSON-kan
    logs_data = []
    for log in logs_raw:
        # Copy dictionary agar tidak mengubah data asli cursor
        log_item = log.copy()
        if log_item['recorded_at']:
            log_item['recorded_at'] = log_item['recorded_at'].strftime('%Y-%m-%d %H:%M:%S')
        logs_data.append(log_item)

    cur.close()
    db.close()

    # Kirim Semua sebagai JSON
    return jsonify({
        'nodes': nodes,
        'chart_data': chart_data,
        'logs': logs_data  # Data tabel dikirim disini
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)