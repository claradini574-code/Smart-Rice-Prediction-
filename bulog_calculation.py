import pandas as pd
from pathlib import Path

# =====================================================
# TAHAP 6 - ESTIMASI SURPLUS BERAS UNTUK BULOG
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "dataset"
OUTPUT_DIR = BASE_DIR / "output"

# Nama file prediksi yang diharapkan.
# Jika tidak ditemukan, program akan mencari CSV yang sesuai
# di seluruh subfolder dataset secara otomatis.
NAMA_FILE_PREDIKSI = "prediksi_uji_2023_revisi_terbaru.csv"

FILE_PENDUDUK = DATA_DIR / (
    "revisi_verifikasi_penduduk_konsumsi_konversi_sragen.xlsx"
)

FILE_KONSUMSI = DATA_DIR / (
    "konsumsi_beras_jawa_tengah_2018_2023_terverifikasi.xlsx"
)

TAHUN = 2023
JUMLAH_KECAMATAN = 20


# =====================================================
# 1. MENCARI FILE PREDIKSI
# =====================================================

def cari_file_prediksi(folder_dataset, nama_file, tahun):
    """
    Mencari file prediksi:
    1. Memeriksa nama file yang ditentukan pada folder dataset.
    2. Jika tidak ada, mencari CSV di seluruh subfolder dataset.
    3. Memilih file yang memiliki kolom Prediksi, Kecamatan, Tahun
       dan berisi tepat 20 kecamatan unik pada tahun pengujian.
    """
    lokasi_tepat = folder_dataset / nama_file

    if lokasi_tepat.exists():
        return lokasi_tepat

    kandidat_valid = []
    semua_csv = list(folder_dataset.rglob("*.csv"))

    for file_csv in semua_csv:
        try:
            data = pd.read_csv(file_csv)

            kolom_wajib = {"Prediksi", "Kecamatan", "Tahun"}
            if not kolom_wajib.issubset(data.columns):
                continue

            data["Tahun"] = pd.to_numeric(
                data["Tahun"], errors="coerce"
            )
            data_tahun = data[data["Tahun"] == tahun].copy()

            data_tahun["Kecamatan"] = (
                data_tahun["Kecamatan"].astype(str).str.strip()
            )

            if (
                len(data_tahun) == JUMLAH_KECAMATAN
                and data_tahun["Kecamatan"].nunique() == JUMLAH_KECAMATAN
            ):
                kandidat_valid.append(file_csv)

        except Exception:
            # Lewati CSV yang tidak dapat dibaca atau bukan dataset prediksi.
            continue

    if len(kandidat_valid) == 1:
        print(
            "[INFO] File prediksi ditemukan otomatis:",
            kandidat_valid[0]
        )
        return kandidat_valid[0]

    if len(kandidat_valid) > 1:
        daftar = "\n".join(str(f) for f in kandidat_valid)
        raise FileNotFoundError(
            "Ditemukan lebih dari satu CSV yang memenuhi kriteria "
            "prediksi 20 kecamatan tahun 2023. "
            "Sisakan satu file yang benar atau tetapkan nama file "
            "yang tepat pada NAMA_FILE_PREDIKSI.\n"
            f"Kandidat:\n{daftar}"
        )

    daftar_csv = "\n".join(str(f) for f in semua_csv)
    if not daftar_csv:
        daftar_csv = "(Tidak ada file CSV di folder dataset.)"

    raise FileNotFoundError(
        "File prediksi tidak ditemukan.\n"
        f"Nama yang diharapkan: {lokasi_tepat}\n"
        "Program juga sudah mencari CSV lain di seluruh subfolder dataset, "
        "tetapi tidak menemukan file dengan kolom Prediksi, Kecamatan, "
        f"Tahun dan 20 kecamatan untuk tahun {tahun}.\n"
        f"CSV yang ditemukan:\n{daftar_csv}"
    )


# =====================================================
# 2. MEMERIKSA FILE
# =====================================================

print("\n========================================")
print("TAHAP 6 - ESTIMASI SURPLUS BULOG")
print("========================================")

if not DATA_DIR.exists():
    raise FileNotFoundError(
        f"Folder dataset tidak ditemukan: {DATA_DIR}"
    )

FILE_PREDIKSI = cari_file_prediksi(
    DATA_DIR,
    NAMA_FILE_PREDIKSI,
    TAHUN
)

for file in [FILE_PREDIKSI, FILE_PENDUDUK, FILE_KONSUMSI]:
    if not file.exists():
        raise FileNotFoundError(
            f"FILE TIDAK DITEMUKAN: {file}"
        )
    print("[OK]", file)


# =====================================================
# 3. MEMBACA DATA
# =====================================================

prediksi = pd.read_csv(FILE_PREDIKSI)

penduduk = pd.read_excel(
    FILE_PENDUDUK,
    sheet_name="Penduduk_Panjang"
)

konversi = pd.read_excel(
    FILE_PENDUDUK,
    sheet_name="Konversi_Gabah_Beras"
)

konsumsi = pd.read_excel(
    FILE_KONSUMSI,
    sheet_name="Konsumsi_Beras"
)


# =====================================================
# 4. VALIDASI KOLOM
# =====================================================

required_prediksi = [
    "Prediksi",
    "Kecamatan",
    "Tahun"
]

required_penduduk = [
    "Tahun",
    "Kecamatan",
    "Jumlah_Penduduk_Jiwa"
]

required_konsumsi = [
    "Tahun",
    "Provinsi",
    "Komoditas",
    "Konsumsi_kg_per_kapita_per_tahun"
]

for col in required_prediksi:
    if col not in prediksi.columns:
        raise ValueError(
            f"Kolom CSV tidak ditemukan: {col}. "
            f"Kolom tersedia: {prediksi.columns.tolist()}"
        )

for col in required_penduduk:
    if col not in penduduk.columns:
        raise ValueError(
            f"Kolom penduduk tidak ditemukan: {col}. "
            f"Kolom tersedia: {penduduk.columns.tolist()}"
        )

for col in required_konsumsi:
    if col not in konsumsi.columns:
        raise ValueError(
            f"Kolom konsumsi tidak ditemukan: {col}. "
            f"Kolom tersedia: {konsumsi.columns.tolist()}"
        )


# =====================================================
# 5. MEMBERSIHKAN DATA
# =====================================================

for data in [prediksi, penduduk]:
    data["Kecamatan"] = (
        data["Kecamatan"].astype(str).str.strip()
    )

prediksi["Tahun"] = pd.to_numeric(
    prediksi["Tahun"], errors="coerce"
)

penduduk["Tahun"] = pd.to_numeric(
    penduduk["Tahun"], errors="coerce"
)

konsumsi["Tahun"] = pd.to_numeric(
    konsumsi["Tahun"], errors="coerce"
)


# =====================================================
# 6. FILTER TAHUN 2023
# =====================================================

prediksi = prediksi[
    prediksi["Tahun"] == TAHUN
].copy()

penduduk = penduduk[
    penduduk["Tahun"] == TAHUN
].copy()

konsumsi_2023 = konsumsi[
    (konsumsi["Tahun"] == TAHUN)
    & (
        konsumsi["Provinsi"].astype(str).str.strip()
        == "Jawa Tengah"
    )
    & (
        konsumsi["Komoditas"].astype(str).str.strip()
        == "Beras"
    )
].copy()


# =====================================================
# 7. VERIFIKASI DATA
# =====================================================

print("\n========== VERIFIKASI DATA ==========")

print("File prediksi :", FILE_PREDIKSI.name)
print("Jumlah prediksi:", len(prediksi))
print("Jumlah penduduk:", len(penduduk))
print("Jumlah konsumsi:", len(konsumsi_2023))

if len(prediksi) != JUMLAH_KECAMATAN:
    raise ValueError(
        f"CSV prediksi berisi {len(prediksi)} baris, "
        f"seharusnya {JUMLAH_KECAMATAN}. Periksa file CSV."
    )

if len(penduduk) != JUMLAH_KECAMATAN:
    raise ValueError(
        f"Data penduduk berisi {len(penduduk)} baris, "
        f"seharusnya {JUMLAH_KECAMATAN}."
    )

if prediksi["Kecamatan"].nunique() != JUMLAH_KECAMATAN:
    raise ValueError(
        "Nama kecamatan pada prediksi duplikat atau tidak lengkap."
    )

if penduduk["Kecamatan"].nunique() != JUMLAH_KECAMATAN:
    raise ValueError(
        "Nama kecamatan pada penduduk duplikat atau tidak lengkap."
    )

if len(konsumsi_2023) != 1:
    raise ValueError(
        "Data konsumsi tahun 2023 untuk Jawa Tengah dan komoditas Beras "
        f"harus tepat 1 baris, tetapi ditemukan {len(konsumsi_2023)} baris."
    )

nilai_konsumsi = pd.to_numeric(
    konsumsi_2023[
        "Konsumsi_kg_per_kapita_per_tahun"
    ].iloc[0],
    errors="coerce"
)

if pd.isna(nilai_konsumsi) or nilai_konsumsi <= 0:
    raise ValueError(
        "Nilai konsumsi tahun 2023 kosong atau tidak valid."
    )

print("[OK] Data 20 kecamatan tersedia.")
print("[OK] Konsumsi:", nilai_konsumsi, "kg/kapita/tahun")


# =====================================================
# 8. MENGAMBIL FAKTOR KONVERSI
# =====================================================

kolom_konversi = ["Tahap_konversi", "Faktor_desimal"]

for col in kolom_konversi:
    if col not in konversi.columns:
        raise ValueError(
            f"Kolom konversi tidak ditemukan: {col}. "
            f"Kolom tersedia: {konversi.columns.tolist()}"
        )

konversi["Tahap_konversi"] = (
    konversi["Tahap_konversi"].astype(str).str.strip()
)

data_faktor = konversi[
    konversi["Tahap_konversi"] == "GKG menjadi beras"
]

if len(data_faktor) != 1:
    raise ValueError(
        "Faktor GKG menjadi beras tidak ditemukan secara unik."
    )

faktor = pd.to_numeric(
    data_faktor["Faktor_desimal"].iloc[0],
    errors="coerce"
)

if pd.isna(faktor) or faktor <= 0:
    raise ValueError("Faktor konversi tidak valid.")

print("[OK] Faktor konversi GKG menjadi beras:", faktor)


# =====================================================
# 9. VALIDASI KECOCOKAN NAMA KECAMATAN
# =====================================================

daftar_prediksi = set(prediksi["Kecamatan"])
daftar_penduduk = set(penduduk["Kecamatan"])

kecamatan_hilang = daftar_prediksi - daftar_penduduk
kecamatan_tambahan = daftar_penduduk - daftar_prediksi

if kecamatan_hilang or kecamatan_tambahan:
    raise ValueError(
        "Nama kecamatan tidak cocok. "
        f"Tidak ditemukan pada penduduk: {kecamatan_hilang}; "
        f"Tambahan pada penduduk: {kecamatan_tambahan}"
    )


# =====================================================
# 10. MENGGABUNGKAN DATA
# =====================================================

df = pd.merge(
    prediksi,
    penduduk[
        ["Kecamatan", "Jumlah_Penduduk_Jiwa"]
    ],
    on="Kecamatan",
    how="inner",
    validate="one_to_one"
)

df["Prediksi"] = pd.to_numeric(
    df["Prediksi"], errors="coerce"
)

df["Jumlah_Penduduk_Jiwa"] = pd.to_numeric(
    df["Jumlah_Penduduk_Jiwa"], errors="coerce"
)

if df[["Prediksi", "Jumlah_Penduduk_Jiwa"]].isna().any().any():
    raise ValueError(
        "Ada nilai produksi prediksi atau jumlah penduduk yang kosong "
        "atau bukan angka."
    )

if (df["Prediksi"] < 0).any():
    raise ValueError("Produksi prediksi tidak boleh negatif.")

if (df["Jumlah_Penduduk_Jiwa"] <= 0).any():
    raise ValueError("Jumlah penduduk tidak valid.")

print("[OK] Penggabungan 20 kecamatan berhasil.")


# =====================================================
# 11. MENGHITUNG PRODUKSI BERAS
# =====================================================

# Asumsi: kolom Prediksi adalah produksi GKG dalam satuan ton.
# Pastikan satuan ini sesuai dengan dataset regresi yang digunakan.
df["Produksi_Beras_Ton"] = (
    df["Prediksi"] * faktor
)


# =====================================================
# 12. MENGHITUNG KEBUTUHAN BERAS
# =====================================================

df["Konsumsi_Kg_Kapita_Tahun"] = nilai_konsumsi

df["Kebutuhan_Beras_Ton"] = (
    df["Jumlah_Penduduk_Jiwa"]
    * nilai_konsumsi
    / 1000
)


# =====================================================
# 13. MENGHITUNG ESTIMASI SURPLUS
# =====================================================

df["Estimasi_Surplus_Ton"] = (
    df["Produksi_Beras_Ton"]
    - df["Kebutuhan_Beras_Ton"]
)


# =====================================================
# 14. MENENTUKAN STATUS
# =====================================================

def tentukan_status(nilai):
    if nilai > 0:
        return "Surplus"
    elif nilai < 0:
        return "Defisit"
    else:
        return "Seimbang"


df["Status"] = df["Estimasi_Surplus_Ton"].apply(
    tentukan_status
)


# =====================================================
# 15. REKAPITULASI
# =====================================================

total_produksi = df["Produksi_Beras_Ton"].sum()
total_kebutuhan = df["Kebutuhan_Beras_Ton"].sum()
total_surplus = total_produksi - total_kebutuhan

jumlah_surplus = (df["Status"] == "Surplus").sum()
jumlah_defisit = (df["Status"] == "Defisit").sum()
jumlah_seimbang = (df["Status"] == "Seimbang").sum()


# =====================================================
# 16. MENYIMPAN HASIL
# =====================================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

file_output = (
    OUTPUT_DIR / "estimasi_surplus_bulog_2023.csv"
)

df.to_csv(
    file_output,
    index=False,
    encoding="utf-8-sig"
)


# =====================================================
# 17. MENAMPILKAN HASIL
# =====================================================

print("\n")
print("=" * 85)
print("HASIL ESTIMASI SURPLUS BULOG TAHUN 2023")
print("=" * 85)

kolom_hasil = [
    "Kecamatan",
    "Prediksi",
    "Produksi_Beras_Ton",
    "Jumlah_Penduduk_Jiwa",
    "Kebutuhan_Beras_Ton",
    "Estimasi_Surplus_Ton",
    "Status"
]

print(
    df[kolom_hasil].round(2).to_string(index=False)
)

print("\n" + "=" * 85)
print("REKAPITULASI KABUPATEN SRAGEN")
print("=" * 85)

print(f"Total produksi beras : {total_produksi:,.2f} ton")
print(f"Total kebutuhan      : {total_kebutuhan:,.2f} ton")
print(f"Estimasi surplus     : {total_surplus:,.2f} ton")

print("Jumlah kecamatan surplus :", jumlah_surplus)
print("Jumlah kecamatan defisit :", jumlah_defisit)
print("Jumlah kecamatan seimbang:", jumlah_seimbang)

print("\nFile berhasil disimpan:")
print(file_output)

print("\nTAHAP 6 SELESAI - PERHITUNGAN BERHASIL")
