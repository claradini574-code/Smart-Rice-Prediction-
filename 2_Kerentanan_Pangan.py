import streamlit as st
import pandas as pd
from src.common import load_classifier, classification_dataset, classification_label

st.set_page_config(page_title="Kerentanan Pangan", page_icon="🛡️", layout="wide")
st.title("🛡️ Klasifikasi Kerentanan Pangan")
st.write("Klasifikasi menggunakan Random Forest Classifier dengan lima fitur historis (lag-1).")

FEATURES = ["Luas_Panen_ha_lag1","Produktivitas_ton_ha_lag1","Produksi_padi_ton_lag1",
            "Suhu_RataRata_Tahunan_C_lag1","Curah_Hujan_Tahunan_mm_lag1"]
try:
    model = load_classifier()
except Exception as e:
    st.error(f"Gagal memuat model: {e}")
    st.stop()

with st.form("form_klasifikasi"):
    a,b = st.columns(2)
    with a:
        luas = st.number_input("Luas panen tahun sebelumnya (ha)", min_value=0.0, value=1000.0)
        produktivitas = st.number_input("Produktivitas tahun sebelumnya (ton/ha)", min_value=0.0, value=5.5, step=0.1)
        produksi = st.number_input("Produksi padi tahun sebelumnya (ton)", min_value=0.0, value=5500.0)
    with b:
        suhu = st.number_input("Suhu rata-rata tahunan tahun sebelumnya (°C)", value=27.0, step=0.1)
        hujan = st.number_input("Curah hujan tahunan tahun sebelumnya (mm)", min_value=0.0, value=2000.0, step=10.0)
    submitted = st.form_submit_button("Klasifikasikan", type="primary")

if submitted:
    X = pd.DataFrame([[luas,produktivitas,produksi,suhu,hujan]],columns=FEATURES)
    try:
        result = model.predict(X)[0]
        st.success(f"Hasil klasifikasi: **{classification_label(result)}**")
        if hasattr(model,"predict_proba"):
            probs = model.predict_proba(X)[0]
            labels = [classification_label(x) for x in model.classes_]
            st.dataframe(pd.DataFrame({"Kategori":labels,"Probabilitas":probs}).assign(
                Probabilitas=lambda d:(d["Probabilitas"]*100).round(2).astype(str)+"%"),
                hide_index=True,use_container_width=True)
        st.caption("Klasifikasi mengikuti label Komposit 4, 5, dan 6 yang digunakan saat pelatihan.")
    except Exception as e:
        st.error(f"Klasifikasi gagal: {e}")

st.divider()
st.subheader("Distribusi label pada dataset")
df = classification_dataset()
if not df.empty and "Komposit" in df:
    st.bar_chart(df["Komposit"].value_counts().sort_index())
else:
    st.info("Dataset klasifikasi belum ditemukan.")
