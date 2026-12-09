# Proyek Validasi SMARTANIKU

## Isi
- `data_sumber.xlsx`: workbook sumber yang diberikan.
- `pipeline.py`: profiling, parsing aman, audit sheet kapasitas, dan ekspor CSV.
- `dashboard.py`: dashboard lokal Streamlit.
- `output/`: hasil eksekusi pipeline.
- `requirements.txt`: dependensi.

## Cara menjalankan
```bash
python -m pip install -r requirements.txt
python pipeline.py
streamlit run dashboard.py
```

## Prinsip pengolahan
1. Kolom asli tidak ditimpa; nilai turunan disimpan di kolom terpisah.
2. Parsing angka hanya mengambil angka awal untuk membantu pemeriksaan, bukan mengesahkan nilai sumber.
3. Nilai target 0 dan target tanpa angka ditandai untuk konfirmasi.
4. Satuan non-kg tidak dikonversi tanpa faktor konversi yang disetujui penyuluh/perencana.
5. Sheet kapasitas sumber dipertahankan sebagai estimasi. Status negatif berarti perlu verifikasi, bukan bukti target mustahil.
6. Tidak ada machine learning atau klaim prediksi produksi aktual.

## Catatan interpretasi
Workbook memiliki 76 record, 12 lokasi, dan 61 nama komoditas tertulis unik. Sheet kapasitas mencatat 8 lokasi OVER KAPASITAS dan 4 CUKUP. Hasil tersebut tetap bergantung pada asumsi workbook. Sheet jadwal memiliki 1.059 baris data (di luar header).
