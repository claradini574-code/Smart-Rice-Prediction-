
import pandas as pd
import numpy as np

# Membaca dataset cuaca Sragen
file_path = "dataset/raw/Cuaca/cuaca_sragen_revisi_20_kecamatan_2018_2023.xlsx"

df = pd.read_excel(file_path)

print("===== DATA AWAL =====")
print(df.head())

print("\n===== INFORMASI DATA =====")
df.info()

print("\n===== DATA KOSONG =====")
print(df.isnull().sum())

print("\n===== DATA DUPLIKAT =====")
print(df.duplicated().sum())

print("\n===== UKURAN DATA =====")
print(df.shape)

print("\n===== NAMA KOLOM =====")
print(df.columns.tolist())

print("\n===== PEMERIKSAAN LANJUTAN =====")

# Jumlah kecamatan
print("\nJumlah kecamatan:")
print(df["Kecamatan"].nunique())

print("\nDaftar kecamatan:")
print(sorted(df["Kecamatan"].unique()))

# Jumlah data setiap tahun
print("\nJumlah data per tahun:")
print(df.groupby("Tahun").size())

# Jumlah data setiap kecamatan
print("\nJumlah data per kecamatan:")
print(df.groupby("Kecamatan").size())

# Duplikasi berdasarkan tanggal dan kecamatan
print("\nDuplikasi tanggal dan kecamatan:")
print(df.duplicated(
    subset=["Tanggal", "Kecamatan"]
).sum())

# Pemeriksaan status validasi
print("\nStatus validasi:")
print(df["Status_validasi"].value_counts(dropna=False))

# Statistik suhu dan curah hujan
print("\nStatistik suhu:")
print(df["Suhu_RataRata_C"].describe())

print("\nStatistik curah hujan:")
print(df["Curah_Hujan_mm"].describe())


print("\n===== IDENTIFIKASI DATA PROXY =====")

# Mengambil data dengan status selain Valid
data_proxy = df[
    df["Status_validasi"] !=
    "Valid: koordinat sesuai urutan input"
]

# Melihat kecamatan yang terdampak
print("\nKecamatan yang memiliki status PROXY:")
print(data_proxy.groupby("Kecamatan").size())

# Melihat koordinat yang digunakan
print("\nDetail koordinat data PROXY:")
print(
    data_proxy.groupby("Kecamatan")[
        ["Latitude_input", "Longitude_input"]
    ].first()
)

# Melihat contoh data
print("\nContoh data PROXY:")
print(
    data_proxy[
        ["Tanggal", "Tahun", "Kecamatan",
         "Latitude_input", "Longitude_input",
         "Status_validasi"]
    ].head(10)
)
