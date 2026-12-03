# Panduan Menjalankan Aplikasi & Pengujian (P6 - P12)

Dokumen ini berisi panduan teknis langkah demi langkah untuk pengujian fresh clone, eksekusi 211 unit test, audit keamanan, dan menjalankan simulasi aplikasi web (Flask) sesuai arsitektur modular P12.

---

## 🛠️ Prasyarat Sistem
- **Python**: Versi 3.10 atau yang lebih baru.
- **Git**: Untuk proses cloning repositori.
- **Library Python**: `flask`, `pytest`, `bandit` (tersedia di `requirements.txt`).

---

## 🚀 Langkah Eksekusi

### 1. Clone Repositori
```bash
git clone [https://github.com/felixtheodore/sensor-belakang-truck.git](https://github.com/felixtheodore/sensor-belakang-truck.git)
cd sensor-belakang-truck
```

### 2. Instalasi Dependensi Pengujian & Aplikasi
```bash
py -m pip install -r requirements.txt
py -m pip install pytest bandit
```

### 3. Jalankan Automated Unit Testing (211 Passed)
```bash
py -m pytest tests/ -v
```

### 4. Jalankan Security Audit
```bash
py -m bandit -r src/ -ll
```

### 5. Jalankan Aplikasi Utama (Web Dashboard Simulasi)
```bash
py -m src.web.app
```
Buka browser dan akses: `http://127.0.0.1:5000`

---

## 📹 Tautan Video Demo & Live Deployment
- **Google Drive Video Demo**: [Tonton Video Demo MVP](https://drive.google.com/file/d/1McnlSCyoNakEchc0a6Rgw_n8VTADnFGz/view?usp=sharing)
- **Live Web PythonAnywhere**: [Buka Web Simulasi](https://felixtheodore.pythonanywhere.com)