from pathlib import Path
import pandas as pd
import streamlit as st

# Semua path dibuat relatif terhadap lokasi dashboard.py,
# sehingga tetap berfungsi di Streamlit Community Cloud.
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
SOURCE = ROOT / "data_sumber.xlsx"

st.set_page_config(page_title="Validasi SMARTANIKU", layout="wide")
st.title("Dashboard Validasi Data dan Kapasitas SMARTANIKU")
st.caption("Prototipe untuk pemeriksaan awal. Status kapasitas bukan keputusan agronomi final.")

MASTER_FILE = OUT / "data_induk_hasil_validasi.csv"
CAP_FILE = OUT / "audit_kapasitas_lahan.csv"

# Jika hasil pipeline belum ada (misalnya folder output tidak ikut terunggah
# ke GitHub), jalankan pipeline secara otomatis dari workbook sumber.
if not MASTER_FILE.exists() or not CAP_FILE.exists():
    if not SOURCE.exists():
        st.error(
            "Workbook sumber tidak ditemukan. Pastikan file "
            "`data_sumber.xlsx` berada satu folder dengan `dashboard.py` "
            "di repository GitHub."
        )
        st.stop()

    with st.spinner("Menyiapkan data validasi dari workbook sumber..."):
        try:
            from pipeline import main as run_pipeline
            run_pipeline()
        except Exception as exc:
            st.error(f"Pipeline gagal dijalankan: {exc}")
            st.exception(exc)
            st.stop()

# Periksa kembali file setelah pipeline dijalankan.
missing = [str(p.relative_to(ROOT)) for p in (MASTER_FILE, CAP_FILE) if not p.exists()]
if missing:
    st.error("File keluaran pipeline belum terbentuk: " + ", ".join(missing))
    st.info("Periksa nama sheet dan struktur workbook `data_sumber.xlsx`.")
    st.stop()

try:
    master = pd.read_csv(MASTER_FILE)
    cap = pd.read_csv(CAP_FILE)
except Exception as exc:
    st.error(f"Gagal membaca file hasil validasi: {exc}")
    st.exception(exc)
    st.stop()

if master.empty:
    st.warning("Data induk hasil validasi kosong.")
    st.stop()

required_master = ["Lokasi/Kelompok Tani", "status_target"]
required_cap = ["Lokasi/Kelompok Tani", "status_audit"]
missing_columns = [c for c in required_master if c not in master.columns]
missing_columns += [c for c in required_cap if c not in cap.columns]
if missing_columns:
    st.error("Kolom yang diperlukan tidak ditemukan: " + ", ".join(missing_columns))
    st.stop()

locs = sorted(master["Lokasi/Kelompok Tani"].dropna().astype(str).unique())
chosen = st.sidebar.selectbox("Pilih kelompok/lokasi", ["Semua lokasi"] + locs)
view = master if chosen == "Semua lokasi" else master[master["Lokasi/Kelompok Tani"].astype(str) == chosen]
cview = cap if chosen == "Semua lokasi" else cap[cap["Lokasi/Kelompok Tani"].astype(str) == chosen]

a, b, c = st.columns(3)
a.metric("Record ditampilkan", len(view))
b.metric(
    "Lokasi perlu verifikasi kapasitas",
    int((cview["status_audit"] == "PERLU VERIFIKASI KAPASITAS").sum())
)
c.metric(
    "Record perlu konfirmasi target",
    int(view["status_target"].astype(str).str.startswith("PERLU").sum())
)

st.subheader("Pemeriksaan kapasitas")
capacity_columns = [
    "Lokasi/Kelompok Tani",
    "Luas Lahan Dilaporkan (m2)",
    "Total Kebutuhan Luas Bersamaan (m2, estimasi)",
    "selisih_hitung_ulang",
    "status_audit",
]
available = [col for col in capacity_columns if col in cview.columns]
st.dataframe(cview[available], use_container_width=True)

st.subheader("Kualitas target panen")
target_columns = [
    "Lokasi/Kelompok Tani", "Komoditi", "Target Panen Harian",
    "satuan_terdeteksi", "status_target", "Luas Area Produksi",
    "luas_m2_parse", "status_luas",
]
available = [col for col in target_columns if col in view.columns]
st.dataframe(view[available], use_container_width=True)

st.info(
    "Nilai 0, target tanpa angka, dan satuan selain kg tidak dikonversi otomatis. "
    "Mohon konfirmasi kepada penyuluh/perencana. Angka kebutuhan luas pada workbook "
    "tetap diperlakukan sebagai estimasi berbasis asumsi."
)
st.download_button(
    "Unduh data hasil validasi",
    view.to_csv(index=False).encode("utf-8-sig"),
    "data_validasi.csv",
    "text/csv",
)
