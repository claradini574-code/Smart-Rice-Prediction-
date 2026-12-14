"""
Perbaikan data cuaca Jenar dan Sidoharjo pada workbook Smart Rice Prediction.

Jalankan dari ROOT folder project:
    python perbaiki_cuaca_sragen.py

Input:
    dataset/raw/Cuaca/cuaca_sragen_revisi_20_kecamatan_2018_2023.xlsx

Output:
    dataset/processed/cuaca_sragen_final_2018_2023.xlsx

Script ini:
- Mengunduh ulang data harian dari Open-Meteo Historical Weather API
  untuk koordinat Puskesmas yang diverifikasi dari Data Dasar Puskesmas
  Provinsi Jawa Tengah (2019).
- Mengganti hanya nilai suhu dan curah hujan untuk Jenar dan Sidoharjo.
- Mempertahankan 18 kecamatan lainnya dan semua baris asli.
- Menambahkan sheet audit agar perubahan dapat ditelusuri.
- Tidak menimpa file sumber.
"""

from pathlib import Path
from datetime import datetime, timezone
from io import StringIO
import requests
import pandas as pd

# File Excel dan script diletakkan bersama di dataset/raw/Cuaca.
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
possible_inputs = sorted(SCRIPT_DIR.glob("cuaca_sragen*.xlsx"))
if not possible_inputs:
    possible_inputs = sorted(SCRIPT_DIR.glob("*.xlsx"))
INPUT_FILE = possible_inputs[0] if possible_inputs else SCRIPT_DIR / "FILE_EXCEL_BELUM_DITEMUKAN.xlsx"
OUTPUT_FILE = PROJECT_ROOT / "dataset" / "processed" / "cuaca_sragen_final_2018_2023.xlsx"

START_DATE = "2018-01-01"
END_DATE = "2023-12-31"
TIMEZONE = "Asia/Jakarta"  # WIB

# Koordinat Puskesmas dari Buku Data Dasar Puskesmas dan RS Jawa Tengah 2019.
# Jenar:    latitude -7.3348, longitude 111.1181
# Sidoharjo: latitude -7.4347, longitude 110.9849
# Referensi: https://dinkesjatengprov.go.id/v2018/storage/2020/09/Buku-Data-Dasar-Puskesmas-dan-RS-2019.pdf
LOCATIONS = {
    "Jenar": {"latitude": -7.3348, "longitude": 111.1181},
    "Sidoharjo": {"latitude": -7.4347, "longitude": 110.9849},
}

SHEET_DATA = "Cuaca_Harian_20_Kecamatan"
SHEET_META = "Metadata_dan_Catatan"
DATE_COL = "Tanggal"
TEMP_COL = "Suhu_RataRata_C"
RAIN_COL = "Curah_Hujan_mm"
STATUS_COL = "Status_validasi"

def download_daily_weather(kecamatan, latitude, longitude):
    """
    Mengambil respons JSON dari Open-Meteo agar metadata koordinat tidak
    terbaca keliru sebagai header tabel CSV.
    """
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": "temperature_2m_mean,precipitation_sum",
        "timezone": TIMEZONE,
        "temperature_unit": "celsius",
        "precipitation_unit": "mm",
    }

    response = requests.get(url, params=params, timeout=180)
    response.raise_for_status()
    payload = response.json()

    if "daily" not in payload:
        raise ValueError(
            f"Open-Meteo tidak mengembalikan data harian untuk {kecamatan}. "
            f"Respons: {payload}"
        )

    daily = payload["daily"]
    required_keys = {"time", "temperature_2m_mean", "precipitation_sum"}
    missing_keys = required_keys - set(daily)
    if missing_keys:
        raise ValueError(
            f"Kolom data harian untuk {kecamatan} tidak lengkap: {sorted(missing_keys)}. "
            f"Kunci yang diterima: {list(daily)}"
        )

    result = pd.DataFrame({
        DATE_COL: pd.to_datetime(daily["time"], errors="coerce"),
        TEMP_COL: pd.to_numeric(daily["temperature_2m_mean"], errors="coerce"),
        RAIN_COL: pd.to_numeric(daily["precipitation_sum"], errors="coerce"),
    })

    expected_dates = pd.date_range(START_DATE, END_DATE, freq="D")
    if len(result) != len(expected_dates):
        raise ValueError(
            f"{kecamatan}: API mengembalikan {len(result)} hari, "
            f"seharusnya {len(expected_dates)} hari."
        )
    if result[[DATE_COL, TEMP_COL, RAIN_COL]].isna().any().any():
        raise ValueError(f"{kecamatan}: respons API memiliki tanggal/nilai cuaca kosong.")
    if result[DATE_COL].duplicated().any():
        raise ValueError(f"{kecamatan}: ada tanggal duplikat pada respons API.")
    if not result[DATE_COL].reset_index(drop=True).equals(
        pd.Series(expected_dates, name=DATE_COL)
    ):
        raise ValueError(f"{kecamatan}: rentang tanggal respons API tidak lengkap.")

    # Metadata grid API disimpan untuk audit; koordinat grid boleh berbeda
    # dari koordinat permintaan karena API memakai grid cuaca.
    api_metadata = {
        "latitude_grid_api": payload.get("latitude"),
        "longitude_grid_api": payload.get("longitude"),
        "elevation_grid_api": payload.get("elevation"),
        "timezone_api": payload.get("timezone"),
    }
    return result, response.url, api_metadata

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"File Excel belum ditemukan di folder: {SCRIPT_DIR}\n"
            "Simpan file cuaca_sragen_revisi_20_kecamatan_2018_2023.xlsx "
            "di folder yang sama dengan script ini."
        )
    print(f"File sumber: {INPUT_FILE.name}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_excel(INPUT_FILE, sheet_name=SHEET_DATA)
    metadata = pd.read_excel(INPUT_FILE, sheet_name=SHEET_META)

    required = {
        DATE_COL, "Tahun", "Kecamatan", "Latitude_input",
        "Longitude_input", TEMP_COL, RAIN_COL, STATUS_COL
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan: {sorted(missing)}")

    df[DATE_COL] = pd.to_datetime(df[DATE_COL], errors="coerce")
    if df[DATE_COL].isna().any():
        raise ValueError("Ada tanggal kosong/tidak valid pada workbook sumber.")

    audit_rows = []
    for kecamatan, coords in LOCATIONS.items():
        mask = df["Kecamatan"].astype(str).str.strip().str.casefold() == kecamatan.casefold()
        row_count = int(mask.sum())
        if row_count != 2191:
            raise ValueError(
                f"{kecamatan}: ditemukan {row_count} baris, seharusnya 2191. "
                "Script dihentikan agar tidak mengubah data yang tidak sesuai."
            )

        # Pastikan koordinat yang tercatat di workbook sama dengan referensi.
        lats = df.loc[mask, "Latitude_input"].dropna().unique()
        lons = df.loc[mask, "Longitude_input"].dropna().unique()
        if len(lats) != 1 or len(lons) != 1:
            raise ValueError(f"{kecamatan}: koordinat dalam workbook tidak konsisten.")

        if abs(float(lats[0]) - coords["latitude"]) > 0.0002 or abs(float(lons[0]) - coords["longitude"]) > 0.0002:
            raise ValueError(
                f"{kecamatan}: koordinat workbook ({lats[0]}, {lons[0]}) "
                f"tidak cocok dengan koordinat acuan ({coords['latitude']}, {coords['longitude']})."
            )

        weather, request_url, api_metadata = download_daily_weather(
            kecamatan, coords["latitude"], coords["longitude"]
        )

        original_dates = df.loc[mask, [DATE_COL]].copy()
        replacement = original_dates.merge(weather, on=DATE_COL, how="left", validate="one_to_one")
        if replacement[[TEMP_COL, RAIN_COL]].isna().any().any():
            raise ValueError(f"{kecamatan}: hasil unduhan tidak mencakup semua tanggal.")

        # Menulis ulang hanya variabel cuaca untuk dua kecamatan yang diunduh ulang.
        df.loc[mask, TEMP_COL] = replacement[TEMP_COL].to_numpy()
        df.loc[mask, RAIN_COL] = replacement[RAIN_COL].to_numpy()
        df.loc[mask, STATUS_COL] = (
            "Diunduh ulang dari Open-Meteo Historical Weather API; "
            "koordinat diverifikasi dari Data Dasar Puskesmas Jateng 2019"
        )

        audit_rows.append({
            "Kecamatan": kecamatan,
            "Jumlah_baris_diperbarui": row_count,
            "Latitude": coords["latitude"],
            "Longitude": coords["longitude"],
            "Latitude_grid_API": api_metadata["latitude_grid_api"],
            "Longitude_grid_API": api_metadata["longitude_grid_api"],
            "Elevasi_grid_API_m": api_metadata["elevation_grid_api"],
            "Zona_waktu_API": api_metadata["timezone_api"],
            "Tanggal_awal": START_DATE,
            "Tanggal_akhir": END_DATE,
            "Variabel": "temperature_2m_mean; precipitation_sum",
            "Zona_waktu": TIMEZONE,
            "Model_API": "default Open-Meteo archive selection",
            "Waktu_pengunduhan_UTC": datetime.now(timezone.utc).isoformat(),
            "URL_request": request_url,
            "Referensi_koordinat": (
                "Dinas Kesehatan Provinsi Jawa Tengah, Buku Data Dasar "
                "Puskesmas dan RS 2019"
            ),
        })
        print(f"[OK] {kecamatan}: {row_count} baris berhasil diperbarui.")

    # Pastikan jumlah baris keseluruhan tetap sama.
    if len(df) != 43820:
        raise ValueError(f"Jumlah baris berubah: {len(df)} (seharusnya 43820).")

    # Audit ringkas seluruh workbook.
    audit = pd.DataFrame(audit_rows)

    # Perbarui catatan lama agar tidak lagi menyatakan dua kecamatan masih proxy.
    catatan_baru = (
        "Data harian Jenar dan Sidoharjo telah diunduh ulang dari Open-Meteo "
        "Historical Weather API menggunakan koordinat Puskesmas yang diverifikasi "
        "dari Data Dasar Puskesmas dan RS Jawa Tengah 2019. Koordinat input "
        "dipertahankan; perubahan hanya pada suhu dan curah hujan harian. "
        "Lihat sheet Audit_Pengunduhan untuk rincian permintaan."
    )
    catatan_mask = metadata["Item"].astype(str).str.strip().str.casefold() == "catatan"
    if catatan_mask.any():
        metadata.loc[catatan_mask, "Keterangan"] = catatan_baru
    else:
        metadata.loc[len(metadata)] = {"Item": "Catatan", "Keterangan": catatan_baru}

    ringkasan = pd.DataFrame([
        {"Pemeriksaan": "Jumlah baris akhir", "Hasil": len(df)},
        {"Pemeriksaan": "Jumlah kecamatan", "Hasil": df["Kecamatan"].nunique()},
        {"Pemeriksaan": "Jumlah tanggal unik", "Hasil": df[DATE_COL].nunique()},
        {"Pemeriksaan": "Jumlah missing suhu", "Hasil": int(df[TEMP_COL].isna().sum())},
        {"Pemeriksaan": "Jumlah missing curah hujan", "Hasil": int(df[RAIN_COL].isna().sum())},
        {"Pemeriksaan": "Duplikasi tanggal-kecamatan", "Hasil": int(df.duplicated([DATE_COL, "Kecamatan"]).sum())},
        {"Pemeriksaan": "Status PROXY tersisa", "Hasil": int(df[STATUS_COL].astype(str).str.startswith("PROXY").sum())},
    ])

    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=SHEET_DATA, index=False)
        metadata.to_excel(writer, sheet_name=SHEET_META, index=False)
        audit.to_excel(writer, sheet_name="Audit_Pengunduhan", index=False)
        ringkasan.to_excel(writer, sheet_name="Pemeriksaan_Akhir", index=False)

    print("\n=== SELESAI ===")
    print(f"File hasil: {OUTPUT_FILE}")
    print(ringkasan.to_string(index=False))

if __name__ == "__main__":
    main()
