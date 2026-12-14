from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "dataset"
PROCESSED_DIR = DATA_DIR / "processed"
MODEL_DIR = BASE_DIR / "models"
OUTPUT_DIR = BASE_DIR / "output"

@st.cache_data
def read_csv_safe(path):
    path = Path(path)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

@st.cache_resource
def load_regression_bundle():
    path = MODEL_DIR / "model_produksi_padi_revisi.pkl"
    if not path.exists():
        raise FileNotFoundError(f"Model regresi tidak ditemukan: {path}")
    obj = joblib.load(path)
    if not isinstance(obj, dict) or "model" not in obj or "features" not in obj:
        raise ValueError("Format model regresi tidak sesuai. Harus berupa dictionary berisi model dan features.")
    return obj

@st.cache_resource
def load_classifier():
    path = MODEL_DIR / "model_kerentanan_pangan.pkl"
    if not path.exists():
        raise FileNotFoundError(f"Model klasifikasi tidak ditemukan: {path}")
    return joblib.load(path)

def regression_dataset():
    return read_csv_safe(PROCESSED_DIR / "dataset_regression_revisi.csv")

def classification_dataset():
    return read_csv_safe(PROCESSED_DIR / "kerentanan pangan" / "dataset_klasifikasi_kerentanan.csv")

def bulog_data():
    return read_csv_safe(OUTPUT_DIR / "estimasi_surplus_bulog_2023.csv")

def format_number(value, decimals=2):
    try:
        return f"{float(value):,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "-"

def make_regression_input(features, year, kecamatan, luas, produktivitas, produksi):
    row = {col: 0 for col in features}
    values = {
        "Tahun": year,
        "Luas_Panen_ha_lag1": luas,
        "Produktivitas_ton_ha_lag1": produktivitas,
        "Produksi_padi_ton_lag1": produksi,
    }
    for key, value in values.items():
        if key in row:
            row[key] = value
    dummy = f"Kecamatan_{kecamatan}"
    if dummy in row:
        row[dummy] = 1
    return pd.DataFrame([row], columns=features)

def classification_label(code):
    labels = {
        4: "Prioritas 4 — Agak Tahan",
        5: "Prioritas 5 — Tahan",
        6: "Prioritas 6 — Sangat Tahan",
    }
    try:
        return labels.get(int(code), f"Kelas {code}")
    except (TypeError, ValueError):
        return str(code)
