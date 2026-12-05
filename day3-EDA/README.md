# Day 3 — EDA perilaku, pembayaran dan timeline

## Tujuan dan agenda (180 menit)

Mengubah raw menjadi KPI yang bisa dipahami bisnis, menemukan pola temporal, dan
menyusun pertanyaan lanjutan tanpa menyimpulkan penyebab terlalu dini.

| Menit | Kegiatan |
| --- | --- |
| 0–25 | Review audit dan definisi denominator |
| 25–60 | Distribusi, agregasi, rate vs count |
| 60–85 | Demonstrasi timeline premi dan churn |
| 85–95 | Istirahat |
| 95–150 | Praktik segmentasi event × income |
| 150–180 | Presentasi temuan dan alternatif penjelasan |

```bash
python -m insurance_lab.workshop --day 3
```

Input: [policy_clean.csv](../day2-data-quality/outputs/policy_clean.csv).

## Rumus KPI

`churn_rate_t = jumlah terminal churn selama t / jumlah polis aktif awal t`.

`paid_rate_t = jumlah membayar penuh selama t / jumlah polis aktif awal t`.

`collected_idr_t = jumlah uang premi yang benar-benar diterima dalam simulasi`.

Jangan menggunakan seluruh baris 2023–2026 sebagai denominator untuk churn satu bulan.
Jumlah churn dapat turun hanya karena portofolio aktif menyusut. Nilai kas juga bisa
turun walaupun payment rate stabil karena jumlah polis berkurang.

**Survivor bias:** nasabah yang masih muncul setelah kenaikan premi adalah kelompok
yang bertahan sampai saat itu. Membandingkan rate sebelum/sesudah menggabungkan efek
waktu, komposisi portofolio dan berbagai kejadian lain.

**Simpson's paradox:** agregat bisa terlihat baik sementara kelompok income tertentu
memburuk. Periksa volume dan rate pada tiap segmen; jangan menampilkan persentase
tanpa jumlah observasi. Jumlah snapshot bukan jumlah orang independen.

## Library dan metode

`pandas`: `groupby`, `agg`, `reset_index`; `matplotlib`: grafik tren dan anotasi.
Metode: statistik deskriptif dan eksplorasi panel. Tidak memakai uji signifikansi
berbasis asumsi semua baris independen.

```python
from insurance_lab.workshop import read_policy, monthly_summary

df = read_policy(2, "policy_clean.csv")
monthly = monthly_summary(df)
print(monthly.tail(12))
print(df.groupby(["event_name", "income_band"]).agg(
    snapshot_count=("churn_next_month", "size"),
    people=("customer_id", "nunique"),
    churn_rate=("churn_next_month", "mean"),
    paid_rate=("paid_full_next_month", "mean")))
```

Kode: fungsi `monthly_summary` dan `day3` pada [workshop.py](../insurance_lab/workshop.py).

## Output

- [monthly_kpi.csv](outputs/monthly_kpi.csv): volume, churn, pembayaran dan kas per bulan.
- [event_income.csv](outputs/event_income.csv): segmen untuk membandingkan pola.
- [portfolio_trend.png](outputs/portfolio_trend.png): churn dan tidak bayar penuh dengan penanda kenaikan premi.
- [HASIL.md](outputs/HASIL.md): contoh pembacaan hasil.

Cara membaca: tentukan kapan rate berubah, apakah volume juga berubah, dan segmen mana
yang berkontribusi. Penanda kenaikan premi hanya menunjukkan urutan waktu.
Satu grafik belum menjawab mengapa nasabah tetap bertahan.

## Latihan, diskusi dan penilaian

Pilih satu bulan dengan churn tinggi. Bandingkan dengan bulan sebelumnya dan dengan
bulan kalender sama pada tahun lain. Buat tiga kalimat: fakta, kemungkinan penjelasan,
dan data tambahan yang dibutuhkan. Tambahkan satu tabel event × income dengan ukuran segmen.

Pertanyaan pengajar: apakah payment rate 95% berarti 95% nasabah tidak akan churn tahun depan?
Jawaban: tidak; horizon label hanya satu bulan dan pembayaran berbeda dari survival jangka panjang.

Kriteria selesai: dua grafik/tabel dengan denominator benar, satu alternatif penjelasan,
dan tidak menggunakan kata “menyebabkan” untuk perbandingan observasional ini.

Lanjut: [day4 — event, cohort dan eksperimen](../day4-event-cohort-analysis/README.md).
