import streamlit as st
from src.common import load_regression_bundle, regression_dataset, make_regression_input, format_number

st.set_page_config(page_title="Prediksi Produksi Padi", page_icon="🌾", layout="wide")
st.title("🌾 Prediksi Produksi Padi")
st.write("Masukkan kondisi historis (lag-1) untuk memperkirakan produksi padi pada tahun yang dipilih.")

try:
    bundle = load_regression_bundle()
    model, features = bundle["model"], bundle["features"]
except Exception as e:
    st.error(f"Gagal memuat model: {e}")
    st.stop()

data = regression_dataset()
kecamatan_list = sorted(data["Kecamatan"].dropna().astype(str).unique()) if "Kecamatan" in data else []
if not kecamatan_list:
    kecamatan_list = [f.replace("Kecamatan_","") for f in features if f.startswith("Kecamatan_")]

with st.form("form_prediksi"):
    a,b = st.columns(2)
    with a:
        kec = st.selectbox("Kecamatan", kecamatan_list)
        tahun = st.number_input("Tahun yang diprediksi", min_value=2024, max_value=2040, value=2024, step=1)
        luas = st.number_input("Luas panen tahun sebelumnya (ha)", min_value=0.0, value=1000.0, step=10.0)
    with b:
        produktivitas = st.number_input("Produktivitas tahun sebelumnya (ton/ha)", min_value=0.0, value=5.5, step=0.1)
        produksi = st.number_input("Produksi padi tahun sebelumnya (ton)", min_value=0.0, value=5500.0, step=100.0)
    submitted = st.form_submit_button("Hitung prediksi", type="primary")

if submitted:
    X = make_regression_input(features, tahun, kec, luas, produktivitas, produksi)
    try:
        prediction = float(model.predict(X)[0])
        st.success("Prediksi berhasil dihitung.")
        st.metric("Estimasi produksi padi", f"{format_number(prediction)} ton")
        st.caption("Hasil merupakan estimasi model berdasarkan fitur yang dimasukkan, bukan angka produksi aktual.")
    except Exception as e:
        st.error(f"Prediksi gagal: {e}")
