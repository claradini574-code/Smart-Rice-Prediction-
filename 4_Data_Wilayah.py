import streamlit as st
import pandas as pd
from src.common import regression_dataset, classification_dataset, bulog_data

st.set_page_config(page_title="Data Wilayah", page_icon="🗺️", layout="wide")
st.title("🗺️ Data Wilayah")
reg, cls, bulog = regression_dataset(), classification_dataset(), bulog_data()
source = st.radio("Pilih dataset",["Produksi padi","Kerentanan pangan","Estimasi surplus BULOG"],horizontal=True)
df = {"Produksi padi":reg,"Kerentanan pangan":cls,"Estimasi surplus BULOG":bulog}[source]
if df.empty:
    st.warning("Dataset yang dipilih belum tersedia.")
    st.stop()
if "Tahun" in df:
    years = sorted(pd.to_numeric(df["Tahun"],errors="coerce").dropna().astype(int).unique())
    selected_year = st.selectbox("Tahun",["Semua"]+years)
    if selected_year != "Semua":
        df = df[pd.to_numeric(df["Tahun"],errors="coerce")==selected_year]
if "Kecamatan" in df:
    kecs = sorted(df["Kecamatan"].dropna().astype(str).unique())
    selected_kec = st.selectbox("Kecamatan",["Semua"]+kecs)
    if selected_kec != "Semua":
        df = df[df["Kecamatan"].astype(str)==selected_kec]
st.write(f"Jumlah baris: **{len(df)}**")
st.dataframe(df,use_container_width=True,hide_index=True)
st.download_button("Unduh data yang ditampilkan",df.to_csv(index=False).encode("utf-8-sig"),
                   file_name="data_wilayah_smart_rice.csv",mime="text/csv")
