import streamlit as st
import pandas as pd
import plotly.express as px
from src.common import bulog_data, format_number

st.set_page_config(page_title="Estimasi Surplus BULOG", page_icon="📦", layout="wide")
st.title("📦 Estimasi Surplus Beras untuk BULOG")
st.caption("Menampilkan hasil perhitungan produksi beras dikurangi kebutuhan konsumsi beras.")
df = bulog_data()
if df.empty:
    st.error("File output/estimasi_surplus_bulog_2023.csv tidak ditemukan. Pastikan output.zip sudah diekstrak ke folder output.")
    st.stop()

for col in ["Produksi_Beras_Ton","Kebutuhan_Beras_Ton","Estimasi_Surplus_Ton"]:
    if col in df:
        df[col] = pd.to_numeric(df[col],errors="coerce")
a,b,c = st.columns(3)
a.metric("Produksi beras",f"{format_number(df['Produksi_Beras_Ton'].sum())} ton")
b.metric("Kebutuhan beras",f"{format_number(df['Kebutuhan_Beras_Ton'].sum())} ton")
c.metric("Surplus/defisit bersih",f"{format_number(df['Estimasi_Surplus_Ton'].sum())} ton")

if {"Kecamatan","Estimasi_Surplus_Ton"}.issubset(df.columns):
    st.plotly_chart(px.bar(df.sort_values("Estimasi_Surplus_Ton"),x="Estimasi_Surplus_Ton",y="Kecamatan",
        orientation="h",color="Status" if "Status" in df else None,
        title="Estimasi surplus beras per kecamatan"),use_container_width=True)
st.subheader("Rincian per kecamatan")
st.dataframe(df,use_container_width=True,hide_index=True)
st.download_button("Unduh hasil CSV",df.to_csv(index=False).encode("utf-8-sig"),
                   file_name="estimasi_surplus_bulog_2023.csv",mime="text/csv")
st.caption("Angka ini merupakan estimasi berdasarkan file hasil Tahap 6, bukan data penyerapan atau realisasi pembelian BULOG.")
