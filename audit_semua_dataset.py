
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw"
PROCESSED = ROOT / "dataset" / "processed"

files = []

# Cari seluruh file dataset
for folder in [RAW, PROCESSED]:
    if folder.exists():
        for ext in ["*.xlsx", "*.xls", "*.csv"]:
            files.extend(folder.rglob(ext))

files = [
    f for f in files
    if not f.name.startswith("~$")
]

print("\n========== AUDIT SEMUA DATASET ==========")
print("Jumlah file ditemukan:", len(files))

reports = []

for file in files:
    print("\n" + "=" * 55)
    print("FILE:", file.name)

    try:
        if file.suffix.lower() == ".csv":
            sheets = {"CSV": pd.read_csv(file)}
        else:
            excel = pd.ExcelFile(file)
            sheets = {
                name: pd.read_excel(file, sheet_name=name)
                for name in excel.sheet_names
            }

        for sheet_name, df in sheets.items():
            print(f"\nSHEET: {sheet_name}")
            print("Ukuran:", df.shape)
            print("Kolom:", df.columns.tolist())
            print("Data kosong:", int(df.isnull().sum().sum()))
            print("Baris duplikat:", int(df.duplicated().sum()))

            reports.append({
                "File": file.name,
                "Sheet": sheet_name,
                "Baris": len(df),
                "Jumlah_Kolom": len(df.columns),
                "Data_Kosong": int(df.isnull().sum().sum()),
                "Duplikat": int(df.duplicated().sum()),
                "Nama_Kolom": ", ".join(map(str, df.columns))
            })

    except Exception as e:
        print("ERROR:", str(e))

if reports:
    report = pd.DataFrame(reports)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    output = PROCESSED / "laporan_audit_semua_dataset.xlsx"
    report.to_excel(output, index=False)

    print("\n========== AUDIT SELESAI ==========")
    print(report.to_string(index=False))
    print("\nLaporan tersimpan:", output)
else:
    print("\nTidak ada dataset yang berhasil dibaca.")
