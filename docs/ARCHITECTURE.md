# Sensor Belakang Truk — System & Code Architecture

## Purpose

Alat pendeteksi kendaraan di belakang truk berbasis Arduino Uno dan sensor ultrasonic HC-SR04 yang dilengkapi dengan dashboard simulasi web berbasis Python (Flask). Alat ini memberikan peringatan berupa suara (buzzer) dan cahaya (LED) ketika ada mobil atau motor di belakang truk saat mundur. Pada sistem perangkat keras, data jarak diproses secara real-time oleh mikrokontroler dan tidak dikirim ke server manapun, sedangkan modul Python/Web digunakan untuk simulasi logika dinamis, logging, dan pengujian otomatis.

Tujuan utama: mengurangi risiko kecelakaan akibat blind spot pada truk container.

## Use This Stack

**Hardware (Embedded):**
* Mikrokontroler: Arduino Uno R3
* Sensor: Ultrasonic HC-SR04
* Output Suara: Buzzer aktif 5V
* Output Visual: LED Merah, Kuning, Hijau
* Resistor: 220Ω (3 buah)
* Media Rakit: Breadboard + kabel jumper

**Software & DevOps:**
* Bahasa Embedded: C++ (Arduino)
* Bahasa Backend & Testing: Python 3.11+ (Flask, Pytest, Bandit)
* IDE: Arduino IDE 2.x & Visual Studio Code
* Simulasi: Tinkercad Circuits & Web Dashboard Simulator
* Version Control & CI/CD: Git + GitHub + GitHub Actions
* Dokumentasi: Markdown

## Code Rules

**Embedded (`firmware/`):**
* Do not add comments unless truly necessary.
* Gunakan `PascalCase` untuk nama fungsi utama (contoh: `BacaJarakStabil`).
* Local variables gunakan `camelCase` (contoh: `jarakSekarang`).
* Nama konstanta gunakan `UPPER_SNAKE_CASE` (contoh: `BATAS_BAHAYA`).
* Keep code lines below 150 characters where practical.
* Satu file utama: `sensor-truck.ino`.
* Hindari `delay()` panjang yang memblokir pembacaan sensor.
* Gunakan filter median untuk stabilkan pembacaan sensor.

**Python Backend & Web (`src/`):**
* Ikuti standar PEP 8 (`snake_case` untuk fungsi/variabel, `PascalCase` untuk class, `UPPER_SNAKE_CASE` untuk konstanta).
* Pisahkan murni antara logika bisnis (`src/core/`) dan lapisan HTTP/UI (`src/web/`).
* Wajib melewati pemindaian keamanan statis (`bandit -r src/`) dan 211 skenario pengujian (`pytest`).

## Main Components

1. **Sensor**
   * Id
   * Nama
   * PinTrig
   * PinEcho
   * JarakMaksimal
   * Frekuensi
   * SudutDeteksi

2. **Aktuator**
   * Id
   * Nama
   * Pin
   * Tipe
   * StatusAktif

3. **Indikator**
   * Id
   * Warna
   * Pin
   * Resistor
   * KondisiNyala

4. **Pembacaan & Log Simulasi**
   * Id
   * Timestamp
   * JarakCm
   * KecepatanKmh (untuk kalkulasi ambang dinamis di modul Python)
   * StatusBahaya
   * NilaiMedian
   * JumlahSample

## Logic Rules

* Pembacaan sensor dilakukan minimal 5x berturut-turut sebelum diambil nilai median.
* Nilai `-1` berarti sensor tidak mendeteksi objek (dianggap aman).
* Jarak di atas 500 cm dianggap tidak ada objek.
* Nilai ambang batas dasar tidak boleh diubah secara sembarangan saat runtime (kecuali melalui rumus `calculate_dynamic_threshold` pada mode simulasi kecepatan).
* Status bahaya hanya boleh satu aktif pada satu waktu.
* Delay antar loop maksimal 150 ms agar responsif.
* Tidak ada penyimpanan data ke memori permanen (EEPROM/SD card) pada perangkat keras versi pertama.

## Main Features

1. **Deteksi Jarak**
   * Baca jarak objek di belakang truk secara real-time.
   * Range deteksi hardware: 2 cm – 400 cm (simulasi web hingga 10.000 cm dengan batas kecepatan 120 km/h).

2. **Klasifikasi Bahaya**
   * Aman: jarak > 300 cm
   * Waspada: jarak 100–300 cm
   * Bahaya: jarak < 100 cm

3. **Output Suara**
   * Buzzer mati saat aman (`0 Hz`).
   * Buzzer pelan (`1000 Hz`) saat waspada.
   * Buzzer kencang (`2000 Hz`) saat bahaya.

4. **Output Visual**
   * LED Hijau menyala saat aman.
   * LED Kuning menyala saat waspada.
   * LED Merah menyala saat bahaya.

5. **Filter Data & Pelaporan**
   * Median dari 5 pembacaan terakhir pada hardware.
   * Abaikan pembacaan tidak valid (durasi 0, nilai negatif, `NaN`, atau `Infinity`).
   * Pencatatan log kejadian dan skor keselamatan berkendara (`AlertLogger` & `ReportGenerator`).

## Operating Modes

1. **Mode Normal**
   * Alat menyala, sensor membaca terus-menerus.
   * Output menyesuaikan jarak objek.

2. **Mode Idle**
   * Tidak ada objek terdeteksi.
   * LED Hijau menyala, buzzer mati.

3. **Mode Waspada**
   * Objek terdeteksi pada 100–300 cm.
   * LED Kuning menyala, buzzer pelan.

4. **Mode Bahaya**
   * Objek terdeteksi < 100 cm.
   * LED Merah menyala, buzzer kencang.

5. **Mode Error (Fail-Safe)**
   * Sensor tidak merespons (durasi = 0) atau input tidak valid.
   * LED Hijau menyala, buzzer mati (fail-safe pada hardware) atau mengembalikan HTTP `400 Bad Request` (pada simulasi web).

## Hardware Requirements

* Tegangan operasi sistem: 5V DC.
* Sumber daya: adaptor 5V atau step-down dari aki truk 12V → 5V.
* Konsumsi daya maksimal: 500 mA.
* Casing sensor: minimal IP54 (tahan debu & cipratan air).
* Kabel: jumper male-female 20 cm.
* Semua sambungan harus disolder atau dikunci dengan konektor, tidak boleh longgar.
* LED wajib dilindungi resistor 220Ω.
* Sensor dipasang di bumper belakang, menghadap ke bawah 10–15°.

## Required Pin Mapping

* HC-SR04 VCC → Arduino 5V
* HC-SR04 TRIG → Arduino Pin 9
* HC-SR04 ECHO → Arduino Pin 10
* HC-SR04 GND → Arduino GND
* Buzzer Positif → Arduino Pin 8
* Buzzer Negatif → Arduino GND
* LED Merah Anoda → Arduino Pin 7 (via resistor 220Ω)
* LED Merah Katoda → Arduino GND
* LED Kuning Anoda → Arduino Pin 6 (via resistor 220Ω)
* LED Kuning Katoda → Arduino GND
* LED Hijau Anoda → Arduino Pin 5 (via resistor 220Ω)
* LED Hijau Katoda → Arduino GND

## Deliverables

* Source code lengkap firmware (`firmware/sensor-truck.ino`).
* Source code modular Python (`src/core/` & `src/web/`).
* Suite pengujian otomatis (`tests/` berisi 211 unit & integration tests).
* Pipeline CI/CD otomatis (`.github/workflows/ci_cd.yml`).
* Flowchart logika sistem & diagram wiring.
* Dokumen arsitektur (file ini) & panduan instalasi (`docs/HowToRun.md`).
* Simulasi Tinkercad & Web Dashboard Simulator.
* README berisi cara install, arsitektur proyek, dan dokumentasi komponen.

## Project Structure & Architectural Rationale (P12 Refactor)

Pada Pertemuan 12 (P12), struktur proyek direfaktor dari struktur berbasis tugas pertemuan (`untuk_tugas_P5`, `untuk_tugas_P6`) menjadi **Modular Layered Architecture** dengan prinsip **Separation of Concerns (SoC)**:

```text
sensor-belakang-truck/
├── .github/
│   └── workflows/
│       └── ci_cd.yml            # Otomasi Pytest (211 tests) & Bandit security scan
├── docs/
│   ├── ARCHITECTURE.md          # Dokumen arsitektur lengkap (file ini)
│   └── HowToRun.md              # Panduan instalasi & menjalankan sistem
├── firmware/
│   └── sensor-truck.ino         # Kode sumber mikrokontroler Arduino (C++)
├── src/
│   ├── __init__.py
│   ├── core/                    # Business logic murni (tanpa ketergantungan Flask)
│   │   ├── __init__.py
│   │   ├── alert_logger.py      # Pencatatan & persistensi log simulasi
│   │   ├── buzzer_controller.py # Penentuan frekuensi & pola bunyi buzzer
│   │   ├── distance_checker.py  # Evaluasi status bahaya berdasarkan ambang batas
│   │   ├── report_generator.py  # Pembuatan ringkasan laporan & skor pengemudi
│   │   └── speed_adjuster.py    # Kalkulasi ambang batas jarak dinamis sesuai kecepatan
│   └── web/                     # Lapisan presentasi & REST API (Flask)
│       ├── __init__.py
│       ├── app.py               # Routing web & endpoint /api/simulate
│       └── templates/
│           └── index.html       # Tampilan UI dashboard simulasi
├── tests/                       # Seluruh unit & integration tests (Pytest)
│   ├── test_alert_logger.py
│   ├── test_buzzer_controller.py
│   ├── test_distance_checker.py
│   ├── test_p11_200ut.py
│   ├── test_report_generator.py
│   └── test_speed_adjuster.py
├── .gitignore                   # Mengecualikan __pycache__, venv, dan alert_logs.json
├── README.md                    # Ringkasan proyek, arsitektur, dan panduan cepat
└── requirements.txt             # Daftar dependensi Python
```

### Alasan Pemilihan Arsitektur Folder Tersebut:
1. **Pemisahan Ekosistem Hardware & Software (`firmware/` vs `src/`):** Memisahkan kode C++ mikrokontroler Arduino dari aplikasi Python sehingga proses kompilasi perangkat keras tidak bercampur dengan server web.
2. **Isolasi Logika Bisnis dari Framework Web (`src/core/` vs `src/web/`):** Seluruh rumus perhitungan ambang batas jarak dan evaluasi bahaya disimpan di `src/core/` tanpa bergantung pada Flask. Dengan demikian, logika inti tetap *reusable* apabila antarmuka diubah (misalnya ke aplikasi mobile atau CLI) dan mudah diuji secara terisolasi.
3. **Sentralisasi Pengujian & Otomasi CI/CD (`tests/` & `.github/workflows/`):** Menggabungkan seluruh 211 unit test ke dalam satu direktori `tests/` mempermudah *test runner* (`pytest`) mengeksekusi seluruh skenario dalam satu perintah serta memfokuskan pemindaian keamanan (`bandit -r src/`) hanya pada kode produksi.
4. **Kebersihan Repository & Dokumentasi (`.gitignore` & `docs/`):** Memisahkan dokumentasi teknis ke folder `docs/` dan memblokir artefak runtime (`__pycache__`, `alert_logs.json`) melalui `.gitignore` menjaga root repository tetap bersih, standar, dan mudah dinavigasi oleh tim pengembang.

## Code Modules

### 1. Firmware Modules (`firmware/sensor-truck.ino`)
* `setup()`
  * Inisialisasi pin input/output.
  * Inisialisasi Serial Monitor (9600 baud).
  * Cetak pesan "Sensor Mundur Truk Siap".
* `loop()`
  * Baca sensor dengan filter median.
  * Klasifikasi status bahaya.
  * Aktifkan output (LED + buzzer).
  * Delay 150 ms.
* `BacaJarak()`
  * Trigger sensor HC-SR04.
  * Hitung durasi pantulan.
  * Konversi ke cm.
  * Return `-1` jika tidak ada pantulan.
* `BacaJarakStabil()`
  * Panggil `BacaJarak()` 5 kali.
  * Buang nilai tidak valid.
  * Urutkan dan ambil median.
  * Return nilai median.
* `MatikanSemuaLed()`
  * Reset semua LED ke kondisi LOW.
  * Digunakan sebelum menyalakan LED baru.

### 2. Python Core & Web Modules (`src/`)
* `src/core/speed_adjuster.py` (`calculate_dynamic_threshold`): Menghitung penambahan ambang batas jarak aman berdasarkan kecepatan kendaraan.
* `src/core/distance_checker.py` (`evaluate_distance`): Menentukan status `AMAN`, `WASPADA`, atau `BAHAYA` berdasarkan jarak aktual dan ambang batas.
* `src/core/buzzer_controller.py`: Memetakan status bahaya ke frekuensi audio peringatan.
* `src/core/alert_logger.py` (`AlertLogger`): Menyimpan, membaca, dan membersihkan riwayat simulasi dalam format JSON menggunakan *absolute path*.
* `src/core/report_generator.py` (`generate_trip_report`): Menghitung statistik perjalanan dan skor keselamatan pengemudi.
* `src/web/app.py`: Menyediakan endpoint web (`GET /`) serta REST API (`POST /api/simulate`, `POST /api/logs/clear`) lengkap dengan validasi input ketat.

## Model Rules

* Semua pin pada firmware didefinisikan sebagai `const int` di awal file.
* Nilai ambang batas pada firmware didefinisikan sebagai `const long`.
* Tidak boleh ada magic number di dalam `loop()` atau fungsi lain.
* Tidak boleh ada duplikasi logika pembacaan sensor.
* Fungsi harus punya satu tanggung jawab (*single responsibility*).
* Nama variabel dan fungsi harus deskriptif (bukan `x`, `y`, `temp`).
* Kode firmware harus bisa dikompilasi tanpa warning di Arduino IDE, dan kode Python harus lulus `pytest` serta `bandit -r src/` tanpa temuan keamanan.

## Dokumentasi Efek Failed Test & Perbaikan dari Evaluasi P11

Pada tahap pengujian skala besar di Pertemuan 11 (211 Unit & Integration Tests), ditemukan beberapa skenario *edge-case* yang awalnya menyebabkan kegagalan (*failed*), yang kemudian diperbaiki dan diintegrasikan ke dalam arsitektur P12:

1. **Input Khusus Float (`NaN` & `Infinity`):**
   * *Masalah:* Input string `"nan"` atau `"inf"` lolos dari konversi `float()` standar dan merusak kalkulasi ambang batas jarak.
   * *Perbaikan:* Ditambahkan validasi eksplisit `math.isnan()` dan `math.isinf()` di modul `src/core/` maupun `src/web/app.py` untuk menolak input dan mengembalikan `ValueError` / HTTP `400 Bad Request`.
2. **Batasan Nilai Ekstrem (Out-of-Range Inputs):**
   * *Masalah:* Nilai negatif atau angka tidak wajar (kecepatan > `120 km/h`, jarak > `10000 cm`) sempat diproses sebagai data valid.
   * *Perbaikan:* Diterapkan *boundary guard* ketat pada lapisan validasi input sebelum perhitungan dijalankan.
3. **Isolasi State Log Antar-Pengujian:**
   * *Masalah:* Pengujian API yang berjalan berurutan sempat saling menimpa file `alert_logs.json` karena ketergantungan pada *relative working directory*.
   * *Perbaikan:* Penggunaan *absolute path* berbasis `BASE_DIR` pada `AlertLogger`, pembersihan state melalui endpoint `/api/logs/clear`, serta penambahan `alert_logs.json` ke `.gitignore` agar artefak pengujian tidak mencemari repository.
4. **Keamanan Network Binding (`Bandit B104`):**
   * *Masalah:* Penggunaan `app.run(host='0.0.0.0')` secara *hardcoded* memicu peringatan keamanan tingkat *Medium* (*Hardcoded Bind All Interfaces*) pada pipeline CI/CD.
   * *Perbaikan:* Diubah menggunakan konfigurasi variabel lingkungan `os.environ.get("HOST", "