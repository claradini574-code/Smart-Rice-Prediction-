"""
Unduh ulang data cuaca Sidoharjo dan Jenar dari Open-Meteo Archive API.
Jalankan di komputer yang memiliki koneksi internet:
    pip install pandas openpyxl requests
    python refresh_weather_sidoharjo_jenar.py

Koordinat rujukan:
Sidoharjo: -7.4347, 110.9849
Jenar:     -7.3348, 111.1181

Skrip ini tidak mengubah data cuaca 18 kecamatan lainnya.
"""
import requests
import pandas as pd
from pathlib import Path

INPUT = Path("cuaca_sragen_revisi_20_kecamatan_2018_2023(1)(3).xlsx")
OUTPUT = Path("cuaca_sragen_FINAL_setelah_unduh_ulang.xlsx")

TARGETS = {
    "Sidoharjo": (-7.4347, 110.9849),
    "Jenar": (-7.3348, 111.1181),
}

START = "2018-01-01"
END = "2023-12-31"
URL = "https://archive-api.open-meteo.com/v1/archive"

def fetch_weather(name, lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": START,
        "end_date": END,
        "daily": "temperature_2m_mean,precipitation_sum",
        "timezone": "Asia/Jakarta",
    }
    response = requests.get(URL, params=params, timeout=120)
    response.raise_for_status()
    data = response.json()
    daily = data["daily"]
    return pd.DataFrame({
        "Tanggal": pd.to_datetime(daily["time"]),
        "Tahun": pd.to_datetime(daily["time"]).year,
        "Kecamatan": name,
        "Latitude_input": lat,
        "Longitude_input": lon,
        "Suhu_RataRata_C": daily["temperature_2m_mean"],
        "Curah_Hujan_mm": daily["precipitation_sum"],
        "Status_validasi": "Diunduh ulang Open-Meteo Archive; koordinat referensi Dinkes Jateng"
    })

def main():
    if not INPUT.exists():
        raise FileNotFoundError(
            f"Letakkan file sumber cuaca di folder yang sama: {INPUT}"
        )

    old = pd.read_excel(INPUT, sheet_name="Cuaca_Harian_20_Kecamatan")
    keep = old[~old["Kecamatan"].isin(TARGETS)].copy()

    refreshed = []
    for name, (lat, lon) in TARGETS.items():
        print(f"Mengunduh {name} ({lat}, {lon}) ...")
        refreshed.append(fetch_weather(name, lat, lon))

    combined = pd.concat([keep] + refreshed, ignore_index=True)
    combined["Tanggal"] = pd.to_datetime(combined["Tanggal"])
    combined = combined.sort_values(["Kecamatan", "Tanggal"])

    # Pemeriksaan wajib: 2.191 hari per kecamatan untuk 2018-2023
    counts = combined.groupby("Kecamatan")["Tanggal"].nunique()
    if len(counts) != 20 or not (counts == 2191).all():
        raise ValueError("Jumlah hari/wilayah tidak lengkap. Periksa hasil unduhan.")

    meta = pd.DataFrame([
        ["Sumber", "Open-Meteo Historical Weather API"],
        ["Periode", f"{START} sampai {END}"],
        ["Zona waktu", "Asia/Jakarta (WIB)"],
        ["Koordinat Sidoharjo", "-7.4347, 110.9849"],
        ["Koordinat Jenar", "-7.3348, 111.1181"],
        ["Catatan", "Data harian Sidoharjo dan Jenar diunduh ulang; 18 kecamatan lain dipertahankan dari file sumber."],
        ["Pemeriksaan", "20 kecamatan x 2.191 tanggal; cek jumlah missing pada kolom cuaca sebelum pemodelan."]
    ], columns=["Item", "Keterangan"])

    with pd.ExcelWriter(OUTPUT, engine="openpyxl") as writer:
        combined.to_excel(writer, sheet_name="Cuaca_Harian_20_Kecamatan", index=False)
        meta.to_excel(writer, sheet_name="Metadata_dan_Catatan", index=False)

    print(f"BERHASIL: {OUTPUT}")
    print("Jumlah baris:", len(combined))
    print("Jumlah kecamatan:", combined["Kecamatan"].nunique())
    print("Missing suhu:", combined["Suhu_RataRata_C"].isna().sum())
    print("Missing hujan:", combined["Curah_Hujan_mm"].isna().sum())

if __name__ == "__main__":
    main()
