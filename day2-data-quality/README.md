# Day 2 — Audit kualitas dan kontrak data

## Tujuan dan agenda (180 menit)

Murid dapat mengaudit kunci, tanggal, missingness, nilai uang, dan aturan terminal churn.
Input: output day1. Tidak mengunduh data eksternal.

| Menit | Kegiatan |
| --- | --- |
| 0–25 | Review unit analisis dan definisi target |
| 25–60 | Missing, duplicate dan invalid value: masalah yang berbeda |
| 60–85 | Demonstrasi audit dan pembacaan error |
| 85–95 | Istirahat |
| 95–145 | Praktik memperbaiki salinan data rusak |
| 145–180 | Data cleaning log dan review kontrak |

```bash
python -m insurance_lab.workshop --day 2
```

## Konsep dan metode

**Duplicate key:** pasangan nasabah–bulan tidak boleh berulang. Jangan menjalankan
`drop_duplicates()` tanpa memahami asal duplikasi; dua record konflik membutuhkan
aturan source of truth. Audit pipeline menolak duplicate, bukan diam-diam menghapusnya.

**Missing bukan nol:** `app_sessions_1m` kosong berarti belum diketahui, bukan otomatis
tidak membuka aplikasi. `region` kosong juga tidak boleh ditafsirkan sebagai wilayah tertentu.
Raw disimpan utuh; cleaned diurutkan, tipe tanggal dikonversi, dan missing dipertahankan.
Median/modus baru dipelajari pada train di day6 untuk mencegah leakage.

**Validitas waktu:** `feature_as_of < snapshot_date < label_end_date`.
Setelah churn terminal, nasabah tidak boleh muncul lagi. Jangan menghapus baris yang
memuat churn; justru baris itu menyimpan label positif yang diperlukan.

**Validitas uang:** premi positif. Koleksi sintetis sama dengan premi jika bayar penuh,
dan nol jika tidak; simulasi ini belum memodelkan cicilan parsial atau refund.
Kas yang nol tidak berarti otomatis membatalkan polis pada bulan yang sama.

**Outlier:** premi tinggi tidak otomatis salah. Bandingkan dengan definisi produk dan
domain bisnis; hindari winsorization otomatis tanpa alasan.

## Library dan praktik kode

`pandas` untuk pengecekan baris dan missing, `numpy` untuk operasi angka,
`matplotlib` untuk missingness, `json` untuk audit yang bisa diperiksa mesin.
Metode: data profiling, assertions dan audit rule. Belum ada model prediksi.

```python
import pandas as pd
from insurance_lab.workshop import folder, read_policy
from insurance_lab.data import audit_policy_data

df = read_policy(1, "policy_raw.csv")
print(df.isna().mean().sort_values(ascending=False).head())
print(audit_policy_data(df))
broken = pd.concat([df, df.iloc[[0]]], ignore_index=True)
try:
    audit_policy_data(broken)
except AssertionError as error:
    print("Audit menolak data:", error)
```

Kode audit: `audit_policy_data` pada [data.py](../insurance_lab/data.py).
Output workshop: fungsi `day2` pada [workshop.py](../insurance_lab/workshop.py).

## Output dan interpretasi

- [quality.csv](outputs/quality.csv): jumlah dan persentase missing per kolom.
- [missingness.png](outputs/missingness.png): pemeriksaan visual.
- [audit.json](outputs/audit.json): jumlah baris/nasabah, prevalensi dan audit.
- [policy_clean.csv](outputs/policy_clean.csv): input bersama day3–day5.
- [HASIL.md](outputs/HASIL.md): keputusan cleaning dan hasil run.

Output lolos bukan berarti data sempurna. Simulator tidak memiliki salah ketik wilayah,
duplikasi konflik, keterlambatan pelaporan klaim atau join gagal; semua itu harus
ditambahkan ke kontrak bila memakai data perusahaan.

## Latihan dan pegangan pengajar

Pada salinan DataFrame di memori, buat duplicate, premi negatif dan tanggal fitur di masa
depan. Tunjukkan audit menolak masing-masing kasus. Diskusikan mengapa mengganti seluruh
missing menjadi nol dapat merusak arti perilaku.

Deliverable murid: cleaning log Markdown dengan kolom masalah, bukti, keputusan dan
konsekuensi. Jangan mengedit raw kanonis untuk latihan kerusakan.
Kriteria selesai: minimal tiga audit gagal saat disuntik masalah, audit data asli lolos,
serta murid dapat menjelaskan mengapa imputer belum di-fit pada seluruh data.

Lanjut: [day3 — EDA](../day3-EDA/README.md).
