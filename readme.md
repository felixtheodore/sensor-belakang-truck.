# Smart Rear-Truck Obstacle & Safety Monitoring System

Sistem pemantauan jarak dan keselamatan objek belakang truk dengan penyesuaian ambang batas bahaya secara dinamis berdasarkan kecepatan mundur kendaraan.

---

## 👤 Informasi Mahasiswa & Proyek
- **Nama:** Felix Theodore
- **NIM:** 2510101010
- **Mata Kuliah:** Rekayasa Perangkat Lunak (P1 – P12 Modular Architecture)
- **Repository:** `sensor-belakang-truck`

---

## 📌 1. Gambaran Umum Proyek (P1 - P12)

### Deskripsi Proyek
Truk kontainer memiliki area *blind spot* terbesar di bagian belakang. Sistem ini dirancang untuk membantu pengemudi truk mendeteksi keberadaan kendaraan/objek di belakang saat mundur menggunakan sensor ultrasonik serta memberikan peringatan dini berupa indikator LED dan Buzzer, dilengkapi dengan dashboard simulasi web berbasis Flask.

### Arsitektur Sistem (Hardware POC vs Modular Software Architecture P12)
1. **Modul Hardware POC (`firmware/sensor-truck.ino`)**: Kode C++ untuk mikrokontroler Arduino Uno R3 dengan pembacaan sensor ultrasonik HC-SR04 riil, filter median 5 sampel, dan proteksi *fail-safe*.
2. **Modul Core Business Logic (`src/core/`)**: Modul Python murni tanpa ketergantungan framework web yang menangani evaluasi jarak (`distance_checker.py`), penyesuaian ambang batas dinamis (`speed_adjuster.py`), kontrol buzzer (`buzzer_controller.py`), pencatatan log (`alert_logger.py`), dan pembuatan laporan (`report_generator.py`).
3. **Modul Web Presentation & REST API (`src/web/app.py`)**: Server Flask yang menyediakan antarmuka dashboard simulasi (`GET /`) serta endpoint API (`POST /api/simulate`, `POST /api/logs/clear`).
4. **Modul Automated Testing & CI/CD (`tests/` & `.github/workflows/ci_cd.yml`)**: Suite pengujian otomatis berisi **211 unit & integration tests** (Pytest) serta pemindaian keamanan statis (Bandit).

### Perangkat Hardware & Komponen
| Komponen | Jumlah | Fungsi / Deskripsi |
| :--- | :--- | :--- |
| Arduino Uno R3 | 1 | Mikrokontroler utama |
| Sensor Ultrasonic HC-SR04 | 1 | Mengukur jarak objek di belakang truk |
| Buzzer Aktif | 1 | Alarm peringatan suara (*beep*) |
| LED Merah, Kuning, Hijau | @1 | Indikator visual status keamanan |
| Resistor 220Ω & Jumper | Secukupnya | Rangkaian pendukung |

### Aturan Bisnis & Ambang Batas Dinamis
- **Jarak > 500 cm**: `OUT_OF_RANGE` (pada mode hardware)
- **Jarak >= 300 cm**: `AMAN` (LED Hijau / Buzzer Silent `0 Hz`)
- **Kecepatan <= 5 km/h**: Ambang batas bahaya standar = `100 cm`
- **Kecepatan > 5 km/h**: Ambang batas bahaya dinamis naik secara proporsional (`calculate_dynamic_threshold`)
- **Zona Peringatan**:
  - `Jarak < Dynamic Danger Threshold` $\rightarrow$ **BAHAYA** (LED Merah / Fast Beep `2000 Hz`)
  - `Dynamic Danger Threshold <= Jarak < 300 cm` $\rightarrow$ **WASPADA** (LED Kuning / Slow Beep `1000 Hz`)

---

## 🏗️ 2. Arsitektur Kode & Struktur Folder (P12 Refactor)

Pada Pertemuan 12, struktur proyek direfaktor dari direktori berbasis pertemuan (`untuk_tugas_P5`, `untuk_tugas_P6`) menjadi **Modular Layered Architecture** dengan prinsip **Separation of Concerns (SoC)**:

```text
sensor-belakang-truck/
├── .github/
│   └── workflows/
│       └── ci_cd.yml            # Pipeline CI/CD GitHub Actions (Pytest & Bandit)
├── docs/
│   ├── ARCHITECTURE.md          # Spesifikasi lengkap P3–P12 & evaluasi P11
│   └── HowToRun.md              # Panduan instalasi & menjalankan aplikasi
├── firmware/
│   └── sensor-truck.ino         # Kode sumber mikrokontroler Arduino Uno (C++)
├── src/
│   ├── __init__.py
│   ├── core/                    # Business logic murni (tanpa ketergantungan Flask)
│   │   ├── __init__.py
│   │   ├── alert_logger.py      # Pencatatan & persistensi riwayat simulasi
│   │   ├── buzzer_controller.py # Kontrol frekuensi bunyi buzzer peringatan
│   │   ├── distance_checker.py  # Klasifikasi status AMAN / WASPADA / BAHAYA
│   │   ├── report_generator.py  # Kalkulasi statistik laporan & skor pengemudi
│   │   └── speed_adjuster.py    # Penyesuaian ambang batas jarak dinamis sesuai kecepatan
│   └── web/                     # Web server Flask & antarmuka dashboard
│       ├── __init__.py
│       ├── app.py               # Routing web & REST API (/api/simulate)
│       └── templates/
│           └── index.html       # Tampilan UI dashboard simulasi
├── tests/                       # Seluruh 211 unit & integration tests (Pytest)
│   ├── test_alert_logger.py
│   ├── test_buzzer_controller.py
│   ├── test_distance_checker.py
│   ├── test_p11_200ut.py
│   ├── test_report_generator.py
│   └── test_speed_adjuster.py
├── .gitignore                   # Mengecualikan __pycache__, venv, dan alert_logs.json
├── README.md                    # Dokumentasi utama proyek
└── requirements.txt             # Daftar dependensi Python
```

### Alasan Pemilihan Arsitektur Folder Tersebut
1. **Pemisahan Ekosistem Hardware & Software (`firmware/` vs `src/`):** Memisahkan kode C++ mikrokontroler Arduino dari kode Python sehingga kompilasi perangkat keras tidak bercampur dengan server web.
2. **Isolasi Business Logic dari Framework Web (`src/core/` vs `src/web/`):** Seluruh rumus perhitungan jarak dan evaluasi bahaya disimpan di `src/core/` tanpa bergantung pada Flask, sehingga logika inti tetap *reusable* dan dapat diuji secara terisolasi.
3. **Sentralisasi Pengujian & CI/CD (`tests/` & `.github/workflows/`):** Mengumpulkan seluruh **211 unit & integration test** ke satu folder `tests/` mempermudah `pytest` menjalankan seluruh skenario sekaligus dan memfokuskan pemindaian `bandit -r src/` pada kode produksi.
4. **Kebersihan Repository (`.gitignore` & `docs/`):** Memblokir file sementara (`__pycache__`, `alert_logs.json`) lewat `.gitignore` dan merapikan seluruh dokumentasi teknis ke dalam `docs/`.

---

## 🔐 3. Hasil Uji Security & Evaluasi Pengujian (P8 – P12)

### Laporan Security Audit (Bandit Static Analyzer)
Pengujian keamanan berbasis *Static Application Security Testing* (SAST) dijalankan menggunakan **Bandit** pada kode produksi Python (`src/`):
- **Perintah Audit:** `py -m bandit -r src/ -ll`
- **High Severity:** 0
- **Medium Severity:** 0 (binding host dikonfigurasi melalui `os.environ.get("HOST", "127.0.0.1")` sehingga bebas dari temuan `B104`)
- **Low Severity:** 0 pada direktori produksi `src/`

### Dokumentasi Efek Failed Test & Perbaikan dari Evaluasi P11
Pada pengujian skala besar P11 (211 Unit & Integration Tests), ditemukan beberapa skenario *edge-case* yang awalnya gagal (*failed*) dan telah diperbaiki pada arsitektur P12:
1. **Input Khusus Float (`NaN` & `Infinity`):** Input string `"nan"` atau `"inf"` lolos konversi `float()` standar. Diperbaiki dengan validasi eksplisit `math.isnan()` dan `math.isinf()` yang mengembalikan `ValueError` / HTTP `400 Bad Request`.
2. **Batasan Nilai Ekstrem (Out-of-Range):** Nilai negatif atau angka tidak wajar (`speed > 120 km/h`, `distance > 10000 cm`) ditolak secara ketat pada lapisan validasi sebelum perhitungan berjalan.
3. **Isolasi State Log Antar-Pengujian:** Lokasi `alert_logs.json` diatur menggunakan *absolute path* berbasis `BASE_DIR` serta dibersihkan antar-pengujian agar tidak saling menimpa dan tidak masuk ke tracking Git (`.gitignore`).

### Catatan Keamanan Kode & Proteksi Edge-Case:
1. **Strict Type & Range Validation**: Fungsi `evaluate_distance()` dan endpoint `/api/simulate` menolak string non-numerik, nilai negatif, tipe data boolean, serta nilai `NaN` / `Infinity` via `ValueError` / HTTP `400`.
2. **Sanitasi Log**: Modul `alert_logger.py` hanya mencatat data numerik jarak/kecepatan dan timestamp tanpa menyimpan *file path* internal atau data sensitif.
3. **No Hardcoded Secrets**: Bebas dari penulisan *API Key*, token, atau *credential* di dalam berkas kode.

---

## 🚀 4. Panduan Fresh Clone, Build, & Execution (P12)

Panduan pengujian dari nol (*fresh clone*) untuk penguji / asisten laboratorium:

### Langkah 1: Clone Repositori
```bash
git clone https://github.com/felixtheodore/sensor-belakang-truck..git
cd sensor-belakang-truck.
```

### Langkah 2: Instalasi Dependensi Aplikasi & Pengujian
Dibutuhkan Python 3.10 atau versi yang lebih baru:
```bash
py -m pip install -r requirements.txt
py -m pip install pytest bandit
```

### Langkah 3: Jalankan Automated Unit & Integration Testing (211 Passed 100%)
```bash
py -m pytest tests/ -v
```

### Langkah 4: Jalankan Security Audit
```bash
py -m bandit -r src/ -ll
```

### Langkah 5: Jalankan Aplikasi Utama (Web Dashboard Simulation)
```bash
py -m src.web.app
```
Buka browser dan akses alamat lokal: `[http://127.0.0.1:5000](http://127.0.0.1:5000)`

---

## 📹 5. Tautan Video Demo & Dokumentasi Pendukung

- 📹 **Link Video Demo Google Drive**: [Tonton Video Demo MVP (