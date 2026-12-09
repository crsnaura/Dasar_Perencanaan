from pathlib import Path
import pandas as pd
import streamlit as st

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"output"
st.set_page_config(page_title="Validasi SMARTANIKU", layout="wide")
st.title("Dashboard Validasi Data dan Kapasitas SMARTANIKU")
st.caption("Prototipe lokal untuk pemeriksaan awal. Status bukan keputusan agronomi final.")
master=pd.read_csv(OUT/"data_induk_hasil_validasi.csv")
cap=pd.read_csv(OUT/"audit_kapasitas_lahan.csv")
locs=sorted(master["Lokasi/Kelompok Tani"].dropna().unique())
chosen=st.sidebar.selectbox("Pilih kelompok/lokasi", ["Semua lokasi"]+locs)
view=master if chosen=="Semua lokasi" else master[master["Lokasi/Kelompok Tani"]==chosen]
cview=cap if chosen=="Semua lokasi" else cap[cap["Lokasi/Kelompok Tani"]==chosen]
a,b,c=st.columns(3)
a.metric("Record ditampilkan",len(view))
b.metric("Lokasi berstatus perlu verifikasi",int((cview["status_audit"]=="PERLU VERIFIKASI KAPASITAS").sum()))
c.metric("Record perlu konfirmasi target",int(view["status_target"].str.startswith("PERLU").sum()))
st.subheader("Pemeriksaan kapasitas")
st.dataframe(cview[["Lokasi/Kelompok Tani","Luas Lahan Dilaporkan (m2)","Total Kebutuhan Luas Bersamaan (m2, estimasi)","selisih_hitung_ulang","status_audit"]],use_container_width=True)
st.subheader("Kualitas target panen")
st.dataframe(view[["Lokasi/Kelompok Tani","Komoditi","Target Panen Harian","satuan_terdeteksi","status_target","Luas Area Produksi","luas_m2_parse","status_luas"]],use_container_width=True)
st.info("Nilai 0, target tanpa angka, dan satuan selain kg tidak dikonversi otomatis. Mohon konfirmasi kepada penyuluh/perencana. Angka kebutuhan luas pada workbook tetap diperlakukan sebagai estimasi berbasis asumsi.")
st.download_button("Unduh data hasil validasi",view.to_csv(index=False).encode("utf-8-sig"),"data_validasi.csv","text/csv")
