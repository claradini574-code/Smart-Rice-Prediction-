import streamlit as st
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from src.common import load_regression_bundle, load_classifier, regression_dataset, classification_dataset, make_regression_input

st.set_page_config(page_title="Evaluasi Model", page_icon="📊", layout="wide")
st.title("📊 Evaluasi Model Machine Learning")
st.caption("Evaluasi dihitung ulang pada data uji tahun 2023 menggunakan model tersimpan dan pembagian waktu yang sama seperti skrip training.")

# Regression evaluation
st.subheader("1. Random Forest Regression")
try:
    bundle=load_regression_bundle()
    df=regression_dataset()
    if df.empty: raise ValueError("Dataset regresi tidak ditemukan.")
    test=df[df["Tahun"]==2023].copy()
    features=bundle["features"]
    X=pd.get_dummies(df[["Tahun","Kecamatan","Luas_Panen_ha_lag1","Produktivitas_ton_ha_lag1","Produksi_padi_ton_lag1"]],columns=["Kecamatan"],dtype=int)
    X=X.reindex(columns=features,fill_value=0)
    y=test["Produksi_padi_ton"]
    pred=bundle["model"].predict(X.loc[test.index])
    if len(test)==0: raise ValueError("Tidak ada data uji tahun 2023.")
    a,b,c=st.columns(3)
    a.metric("MAE (ton)",f"{mean_absolute_error(y,pred):,.3f}")
    b.metric("RMSE (ton)",f"{np.sqrt(mean_squared_error(y,pred)):,.3f}")
    c.metric("R²",f"{r2_score(y,pred):.4f}")
    st.dataframe(pd.DataFrame({"Kecamatan":test["Kecamatan"].values,"Aktual":y.values,"Prediksi":pred,
                               "Error":y.values-pred}),use_container_width=True,hide_index=True)
except Exception as e:
    st.error(f"Evaluasi regresi tidak dapat dihitung: {e}")

st.divider()
st.subheader("2. Random Forest Classification")
try:
    clf=load_classifier()
    dfc=classification_dataset()
    testc=dfc[dfc["Tahun"]==2023].copy()
    features=["Luas_Panen_ha_lag1","Produktivitas_ton_ha_lag1","Produksi_padi_ton_lag1",
              "Suhu_RataRata_Tahunan_C_lag1","Curah_Hujan_Tahunan_mm_lag1"]
    if testc.empty: raise ValueError("Tidak ada data uji klasifikasi tahun 2023.")
    Xc=testc[features]
    yc=testc["Komposit"]
    pc=clf.predict(Xc)
    a,b,c,d=st.columns(4)
    a.metric("Accuracy",f"{accuracy_score(yc,pc):.3f}")
    b.metric("Precision macro",f"{precision_score(yc,pc,average='macro',zero_division=0):.3f}")
    c.metric("Recall macro",f"{recall_score(yc,pc,average='macro',zero_division=0):.3f}")
    d.metric("F1-score macro",f"{f1_score(yc,pc,average='macro',zero_division=0):.3f}")
    st.text("Classification report")
    st.code(classification_report(yc,pc,labels=[4,5,6],target_names=["Prioritas 4","Prioritas 5","Prioritas 6"],zero_division=0))
    st.text("Confusion matrix (urutan kelas 4, 5, 6)")
    st.dataframe(pd.DataFrame(confusion_matrix(yc,pc,labels=[4,5,6]),
        index=["Aktual 4","Aktual 5","Aktual 6"],columns=["Prediksi 4","Prediksi 5","Prediksi 6"]))
except Exception as e:
    st.error(f"Evaluasi klasifikasi tidak dapat dihitung: {e}")
