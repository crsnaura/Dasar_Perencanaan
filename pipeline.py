"""
Pipeline validasi data SMARTANIKU.
Menjaga nilai sumber; hasil parsing disimpan pada kolom turunan dan tidak menimpa data asli.
"""
from pathlib import Path
import re
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data_sumber.xlsx"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

def number_prefix(value):
    if pd.isna(value): return np.nan
    s = str(value).strip().replace(",", ".")
    m = re.search(r"[-+]?\d+(?:\.\d+)?", s)
    return float(m.group()) if m else np.nan

def unit_from_text(value):
    if pd.isna(value): return "TIDAK TERIDENTIFIKASI"
    s = str(value).lower()
    for token, unit in [
        ("kg", "kg"), ("butir", "butir"), ("ekor", "ekor"),
        ("batang", "batang"), ("ikat", "ikat"), ("buah", "buah"),
        ("tundun", "tundun")
    ]:
        if token in s: return unit
    return "TIDAK TERIDENTIFIKASI"

def main():
    xls = pd.ExcelFile(SOURCE)
    master = pd.read_excel(xls, sheet_name="1_Data_Induk")
    cap = pd.read_excel(xls, sheet_name="3_Cek_Kapasitas_Lahan")
    jadwal = pd.read_excel(xls, sheet_name="4_Jadwal_Tanam_Panen")
    gagal = pd.read_excel(xls, sheet_name="6_Gagal_Panen_0kg")

    df = master.copy()
    df["luas_m2_parse"] = df["Luas Area Produksi"].map(number_prefix)
    df["target_angka_parse"] = df["Target Panen Harian"].map(number_prefix)
    df["satuan_terdeteksi"] = df["Target Panen Harian"].map(unit_from_text)
    df["komoditas_normalisasi_teks"] = (
        df["Komoditi"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True).str.casefold()
    )
    df["status_target"] = np.select(
        [
            df["target_angka_parse"].isna(),
            df["target_angka_parse"].eq(0),
            df["satuan_terdeteksi"].eq("kg"),
        ],
        ["PERLU KONFIRMASI: TANPA ANGKA", "PERLU KONFIRMASI: NILAI NOL",
         "ANGKA KG TERBACA (BELUM VALIDASI HASIL PRODUKSI)"],
        default="PERLU KONVERSI/VALIDASI SATUAN"
    )
    df["status_luas"] = np.where(
        df["luas_m2_parse"].notna(), "ANGKA DAPAT DIEKSTRAK; PERLU CEK SUMBER",
        "PERLU KONFIRMASI"
    )
    # Audit capacity: use the source workbook's calculated estimates as reference,
    # not recompute agronomic assumptions that have not been validated.
    cap["selisih_hitung_ulang"] = (
        cap["Luas Lahan Dilaporkan (m2)"] -
        cap["Total Kebutuhan Luas Bersamaan (m2, estimasi)"]
    )
    cap["status_audit"] = np.where(
        cap["selisih_hitung_ulang"] < 0, "PERLU VERIFIKASI KAPASITAS",
        "CUKUP MENURUT ESTIMASI SUMBER"
    )
    df.to_csv(OUT / "data_induk_hasil_validasi.csv", index=False, encoding="utf-8-sig")
    cap.to_csv(OUT / "audit_kapasitas_lahan.csv", index=False, encoding="utf-8-sig")
    jadwal.to_csv(OUT / "jadwal_tanam_panen.csv", index=False, encoding="utf-8-sig")
    gagal.to_csv(OUT / "catatan_gagal_panen_dan_data_tanpa_angka.csv", index=False, encoding="utf-8-sig")

    summary = {
        "jumlah_record": int(len(df)),
        "jumlah_lokasi": int(df["Lokasi/Kelompok Tani"].nunique()),
        "jumlah_komoditas_tertulis_unik": int(df["Komoditi"].nunique()),
        "target_tanpa_angka": int(df["target_angka_parse"].isna().sum()),
        "target_nol": int(df["target_angka_parse"].eq(0).sum()),
        "target_satuan_kg": int(df["satuan_terdeteksi"].eq("kg").sum()),
        "target_satuan_nonkg_atau_tidak_terdeteksi": int((~df["satuan_terdeteksi"].eq("kg")).sum()),
        "luas_dapat_diekstrak": int(df["luas_m2_parse"].notna().sum()),
        "lokasi_over_kapasitas_sumber": int((cap["Status"].astype(str).str.upper()=="OVER KAPASITAS").sum()),
        "lokasi_cukup_sumber": int((cap["Status"].astype(str).str.upper()=="CUKUP").sum()),
        "jumlah_baris_jadwal": int(len(jadwal)),
        "jumlah_catatan_gagal_panen_data_nol": int(len(gagal))
    }
    pd.Series(summary, name="nilai").to_csv(OUT / "ringkasan_profiling.csv", encoding="utf-8-sig")
    print(pd.Series(summary).to_string())
    print("\\nStatus target:")
    print(df["status_target"].value_counts().to_string())
    print("\\nStatus kapasitas:")
    print(cap[["Lokasi/Kelompok Tani","Luas Lahan Dilaporkan (m2)",
               "Total Kebutuhan Luas Bersamaan (m2, estimasi)",
               "selisih_hitung_ulang","status_audit"]].to_string(index=False))

if __name__ == "__main__":
    main()
