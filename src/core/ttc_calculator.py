import math


def calculate_ttc(distance_cm, speed_kmh):
    """
    Menghitung estimasi waktu benturan (Time-to-Collision / TTC) dalam detik.
    Mengembalikan None jika kendaraan diam (speed_kmh == 0) atau objek di luar jangkauan (> 500 cm).
    """
    if isinstance(distance_cm, bool) or not isinstance(distance_cm, (int, float)):
        raise ValueError("Jarak harus berupa angka numerik.")
    if isinstance(speed_kmh, bool) or not isinstance(speed_kmh, (int, float)):
        raise ValueError("Kecepatan harus berupa angka numerik.")
    if math.isnan(distance_cm) or math.isinf(distance_cm) or math.isnan(speed_kmh) or math.isinf(speed_kmh):
        raise ValueError("Input tidak boleh NaN atau Infinity.")
    if distance_cm < 0 or speed_kmh < 0:
        raise ValueError("Jarak dan kecepatan tidak boleh negatif.")

    if speed_kmh == 0 or distance_cm > 500:
        return None

    distance_meters = distance_cm / 100.0
    speed_mps = speed_kmh / 3.6
    ttc_seconds = round(distance_meters / speed_mps, 2)
    return ttc_seconds