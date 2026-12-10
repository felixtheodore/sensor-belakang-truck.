# Project Review Report — Pertemuan 13 (P13)

Dokumen ini merangkum hasil evaluasi menyeluruh (*Project Review*) terhadap sistem **Smart Rear-Truck Obstacle & Safety Monitoring System**, meliputi temuan bug (*Finding Bug*), perbaikan kode (*Fixing Bug*), serta penambahan fitur kecil bernilai tinggi (*Add Small Feature*) menjelang presentasi akhir.

---

## 1. Finding Bug (Temuan Bug Hasil Code & API Review)

| ID | Lokasi Modul | Deskripsi Bug | Dampak terhadap Sistem |
| :--- | :--- | :--- | :--- |
| **BUG-01** | `src/web/app.py` (`POST /api/simulate`) | **Boolean Type Bypass pada Validasi Input JSON:** Di Python, `bool` adalah turunan `int`, sehingga `float(True)` menghasilkan `1.0` dan `float(False)` menghasilkan `0.0`. Endpoint API menerima payload seperti `{"speed": true, "distance": false}` tanpa menolaknya. | Inkonsistensi validasi antara lapisan web (`app.py`) dan lapisan inti (`distance_checker.py`), serta berpotensi memproses data simulasi palsu. |
| **BUG-02** | `src/web/app.py` (`POST /api/simulate`) | **Inkonsistensi Label Buzzer pada Status `OUT_OF_RANGE`:** Ketika jarak objek melebihi `500 cm`, `evaluate_distance()` mengembalikan status `OUT_OF_RANGE`, namun pemetaan buzzer pada API menyamakannya dengan status `AMAN` (`0 Hz (SILENT)`). | Pengguna tidak dapat membedakan apakah sensor mendeteksi kondisi aman atau objek berada di luar jangkauan maksimal sensor ultrasonik. |

---

## 2. Fixing Bug (Implementasi Perbaikan)

1. **Perbaikan BUG-01 (`src/web/app.py`):**
   * Menambahkan pemeriksaan tipe eksplisit `if isinstance(raw_speed, bool) or isinstance(raw_distance, bool): raise ValueError(...)` sebelum proses konversi `float()`.
   * Setiap payload JSON yang mengirimkan nilai boolean kini ditolak dengan status **HTTP 400 Bad Request**.
2. **Perbaikan BUG-02 (`src/web/app.py`):**
   * Menambahkan percabangan kondisi eksplisit untuk status `OUT_OF_RANGE` sehingga mengembalikan label `"0 Hz (OUT OF RANGE)"` secara konsisten pada respons API maupun tampilan dashboard.

---

## 3. Add Small Feature: Estimasi Waktu Benturan (*Time-to-Collision / TTC*)

### Latar Belakang Fitur
Dalam skenario truk mundur, jarak statis saja belum cukup menggambarkan tingkat urgensi bahaya—jarak `200 cm` pada kecepatan `2 km/h` jauh berbeda risikonya dibandingkan jarak `200 cm` pada kecepatan `15 km/h`.

### Spesifikasi Teknis
* **Modul Baru:** `src/core/ttc_calculator.py` (`calculate_ttc(distance_cm, speed_kmh)`)
* **Formula Kalkulasi:**
  $$\text{TTC (detik)} = \frac{\text{Jarak (meter)}}{\text{Kecepatan (m/s)}} = \frac{\text{distance\_cm} / 100}{\text{speed\_kmh} / 3.6}$$
* **Aturan Bisnis:**
  * Mengembalikan `None` apabila truk dalam keadaan diam (`speed_kmh == 0`) atau objek di luar jangkauan (`distance_cm > 500`).
  * Mengaktifkan indikator peringatan kritis (`ttc_warning = True`) apabila $\text{TTC} \le 2.0\text{ detik}$.
* **Integrasi UI & API:**
  * Endpoint `POST /api/simulate` menyertakan field baru `ttc_seconds` dan `ttc_warning`.
  * Dashboard `index.html` menampilkan kartu metrik **Estimasi Benturan (TTC)** secara real-time dengan penanda merah `(KRITIS!)` saat $\text{TTC} \le 2.0\text{ detik}$.

---

## 4. Verifikasi Pengujian Otomatis (`tests/test_p13_review.py`)

Seluruh perbaikan bug dan fitur baru telah diverifikasi menggunakan unit & integration test baru di `tests/test_p13_review.py`:
* `test_bugfix_boolean_rejected_in_api`: Memastikan payload boolean ditolak dengan HTTP 400.
* `test_bugfix_out_of_range_buzzer_label`: Memastikan jarak > 500 cm menghasilkan label `"0 Hz (OUT OF RANGE)"`.
* `test_feature_ttc_calculation_and_warning`: Memastikan akurasi perhitungan detik TTC dan pemicuan `ttc_warning`.
* **Total Test Suite:** **214 Passed** (211 test sebelumnya + 3 test P13) dengan **0 temuan keamanan Bandit**.