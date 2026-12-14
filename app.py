import streamlit as st
import pandas as pd
import plotly.express as px
from src.common import regression_dataset, classification_dataset, bulog_data, format_number

st.set_page_config(page_title="Smart Rice Prediction", page_icon="🌾", layout="wide")

st.title("🌾 Smart Rice Prediction")
st.caption("Sistem prediksi produksi padi, klasifikasi kerentanan pangan, dan estimasi potensi surplus beras Kabupaten Sragen.")

reg = regression_dataset()
cls = classification_dataset()
bulog = bulog_data()

c1,c2,c3,c4 = st.columns(4)
c1.metric("Data produksi", f"{len(reg):,}" if not reg.empty else "Belum tersedia")
c2.metric("Data kerentanan", f"{len(cls):,}" if not cls.empty else "Belum tersedia")
c3.metric("Kecamatan", str(reg["Kecamatan"].nunique()) if "Kecamatan" in reg else "-")
c4.metric("Tahun data", f"{int(reg['Tahun'].min())}–{int(reg['Tahun'].max())}" if "Tahun" in reg and not reg.empty else "-")

st.subheader("Gambaran produksi padi")
if not reg.empty and {"Tahun","Produksi_padi_ton"}.issubset(reg.columns):
    yearly = reg.groupby("Tahun",as_index=False)["Produksi_padi_ton"].sum()
    st.plotly_chart(px.line(yearly,x="Tahun",y="Produksi_padi_ton",markers=True,
        labels={"Produksi_padi_ton":"Produksi padi (ton)","Tahun":"Tahun"},
        title="Total produksi padi berdasarkan tahun"), use_container_width=True)
else:
    st.info("Dataset regresi belum ditemukan atau kolom yang diperlukan tidak tersedia.")

st.subheader("Ringkasan estimasi surplus beras")
if not bulog.empty and "Estimasi_Surplus_Ton" in bulog:
    total = pd.to_numeric(bulog["Estimasi_Surplus_Ton"],errors="coerce").sum()
    surplus = (bulog["Status"]=="Surplus").sum() if "Status" in bulog else 0
    deficit = (bulog["Status"]=="Defisit").sum() if "Status" in bulog else 0
    a,b,c = st.columns(3)
    a.metric("Estimasi surplus bersih", f"{format_number(total)} ton")
    b.metric("Kecamatan surplus", str(surplus))
    c.metric("Kecamatan defisit", str(deficit))
else:
    st.warning("Hasil estimasi BULOG belum ditemukan di output/.")

st.divider()
st.markdown("Gunakan menu halaman di sebelah kiri untuk membuka prediksi produksi, klasifikasi kerentanan pangan, estimasi surplus BULOG, data wilayah, dan evaluasi model.")
