import math
import os
import sys
from flask import Flask, render_template, request, jsonify

# Pastikan direktori root proyek terdaftar di sys.path agar modul src.core selalu ditemukan
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.core.speed_adjuster import calculate_dynamic_threshold
from src.core.distance_checker import evaluate_distance
from src.core.alert_logger import AlertLogger
from src.core.report_generator import generate_trip_report
from src.core.ttc_calculator import calculate_ttc

# Deteksi otomatis folder templates (cek src/web/templates dulu, lalu root/templates)
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
if not os.path.exists(TEMPLATE_DIR):
    TEMPLATE_DIR = os.path.join(ROOT_DIR, 'templates')

app = Flask(__name__, template_folder=TEMPLATE_DIR)

# Gunakan absolute path agar lokasi file log tidak bergantung pada working directory server
LOG_FILE_PATH = os.path.join(BASE_DIR, 'alert_logs.json')
logger = AlertLogger(log_file=LOG_FILE_PATH)

MAX_SPEED_KMH = 120.0
MAX_DISTANCE_CM = 10000.0


@app.route('/')
@app.route('/sensor-truck')
def index():
    logs = logger.get_logs()
    logs_text = "\n".join(l.get("formatted", str(l)) for l in logs) if logs else "Belum ada simulasi dijalankan..."
    return render_template('index.html', logs_text=logs_text)


@app.route('/api/simulate', methods=['POST'])
def simulate():
    data = request.get_json(silent=True) or {}
    try:
        raw_speed = data.get('speed')
        raw_distance = data.get('distance')

        # Fix Bug #1: Tolak tipe data boolean secara eksplisit sebelum konversi float()
        if isinstance(raw_speed, bool) or isinstance(raw_distance, bool):
            raise ValueError("Kecepatan dan jarak tidak boleh berupa tipe data boolean (true/false).")

        if raw_speed is None or raw_distance is None or str(raw_speed).strip() == "" or str(raw_distance).strip() == "":
            raise ValueError("Kecepatan dan jarak tidak boleh kosong.")

        speed = float(raw_speed)
        distance = float(raw_distance)

        # Tolak nilai khusus float (NaN / Infinity)
        if math.isnan(speed) or math.isinf(speed) or math.isnan(distance) or math.isinf(distance):
            raise ValueError("Input tidak boleh berupa NaN atau Infinity.")

        # Tolak nilai negatif
        if speed < 0 or distance < 0:
            raise ValueError("Kecepatan dan jarak tidak boleh bernilai negatif.")

        # Tolak nilai melebihi batas wajar maksimal
        if speed > MAX_SPEED_KMH or distance > MAX_DISTANCE_CM:
            raise ValueError(f"Kecepatan maksimal {int(MAX_SPEED_KMH)} km/h dan jarak maksimal {int(MAX_DISTANCE_CM)} cm.")

        # Hitung ambang batas dinamis & evaluasi status jarak
        threshold = calculate_dynamic_threshold(100.0, speed)
        status = evaluate_distance(distance, threshold)

        # Fitur Baru P13: Hitung estimasi Time-to-Collision (TTC)
        ttc_seconds = calculate_ttc(distance, speed)
        ttc_warning = ttc_seconds is not None and ttc_seconds <= 2.0

        # Catat log ke AlertLogger
        logger.log_alert(distance, status, speed)
        logs = logger.get_logs()

        # Hitung ringkasan laporan & skor driver
        report = generate_trip_report(logs)

        # Fix Bug #2: Tangani keempat status (BAHAYA, WASPADA, AMAN, OUT_OF_RANGE) secara eksplisit
        if status == "BAHAYA":
            buzzer_freq = "2000 Hz (FAST BEEP)"
        elif status == "WASPADA":
            buzzer_freq = "1000 Hz (SLOW BEEP)"
        elif status == "OUT_OF_RANGE":
            buzzer_freq = "0 Hz (OUT OF RANGE)"
        else:
            buzzer_freq = "0 Hz (SILENT)"

        return jsonify({
            "success": True,
            "status": status,
            "threshold": threshold,
            "buzzer": buzzer_freq,
            "ttc_seconds": ttc_seconds,
            "ttc_warning": ttc_warning,
            "logs": logs,
            "report": report
        })
    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": "Terjadi kesalahan pada server: " + str(e)}), 500


@app.route('/api/logs/clear', methods=['POST'])
def clear_logs():
    logger.clear_logs()
    return jsonify({"success": True, "logs": []})


if __name__ == '__main__':
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 5000))
    app.run(host=host, port=port)