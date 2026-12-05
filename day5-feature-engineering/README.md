# Day 5 — Feature engineering dan pemisahan waktu

## Tujuan dan agenda (180 menit)

Membentuk fitur perilaku yang tersedia sebelum keputusan dibuat, membangun lag
akuisisi, dan memisahkan train/validation/test tanpa leakage.

| Menit | Kegiatan |
| --- | --- |
| 0–30 | Fitur vs label vs informasi masa depan |
| 30–65 | Rasio premi, interaksi renewal, histori klaim |
| 65–85 | Lag per region dan seasonality |
| 85–95 | Istirahat |
| 95–145 | Temporal split dan pemeriksaan maturity label |
| 145–180 | Review feature contract dan latihan leakage |

```bash
python -m insurance_lab.workshop --day 5
```

Input: policy bersih day2 dan acquisition raw day1. Day4 diperlukan sebagai bekal
interpretasi event dan histori, sebelum variabelnya dipakai untuk prediksi.

## Fitur polis

| Fitur | Formula / definisi | Alasan |
| --- | --- | --- |
| premium_to_income | premium_idr / income_monthly_idr | Beban premi relatif terhadap pendapatan |
| renewal_payment_interaction | 1(months_to_renewal ≤ 1) × late_payments_3m | Keterlambatan mendekati renewal dapat memiliki pola berbeda |
| no_claim_full_year | claims_12m == 0, hanya jika histori ≥12 bulan | Memisahkan tanpa klaim dari histori tidak lengkap |
| second_child_recent | Update anak kedua dalam tiga bulan historis | Perubahan kebutuhan keluarga yang sudah tercatat |
| observed_history_months | Maksimum 12 bulan perilaku yang teramati | Membantu menafsirkan nol pada rolling count |
| event_name | Window bulanan yang direncanakan | Konteks kalender diketahui sebelum outcome |
| promo_received | Penugasan promo aktif bulan ini | Konteks treatment sintetis yang sudah diketahui |

`premium_change_pct` pada simulator adalah level +10% relatif premi dasar sejak
Januari 2025, **bukan** kenaikan tambahan 10% setiap bulan.
Histori rolling pada raw disediakan simulator sebagai agregat sebelum snapshot.
Untuk data nyata, bangun dari log transaksi dengan timestamp dan ingestion time.

## Fitur akuisisi

Gunakan `groupby("region").shift(lag)` untuk polis baru lag1/lag4, lead lag1,
referral lag1, search lag1, dan campaign lag2. Empat minggu pertama tiap wilayah
tidak memiliki lag4, sehingga dikeluarkan dari dataset model.

`season_sin = sin(2π × week_of_year / 52.18)` dan pasangan cos membuat akhir
tahun berdekatan dengan awal tahun. Campaign minggu berjalan diperbolehkan karena
merupakan jadwal yang sudah diketahui; aktual lead minggu berjalan dilarang.
Label event akuisisi tersedia untuk EDA; model count memakai seasonality dan lag,
belum memakai label event secara langsung. Ini bahan diskusi residual day7.

## Split kalender dan embargo

| Bagian | Periode snapshot policy | Tujuan |
| --- | --- | --- |
| Train | Jan 2023–Jun 2025 | Belajar preprocessing dan parameter |
| Embargo | Jul 2025 | Menunggu label train matang |
| Validation | Agu–Des 2025 | Memilih model dan threshold |
| Embargo | Jan 2026 | Menunggu label validation matang |
| Test | Feb–Sep 2026 | Evaluasi akhir |

Test tidak dipakai memilih fitur, threshold atau parameter. Untuk acquisition, train
sebelum Juli 2025, validation Agustus–Desember 2025, test mulai Februari 2026;
minggu Juli/Januari menjadi gap. Ini kalender fixed, bukan random split per baris.

Nasabah yang sama dapat muncul pada beberapa periode karena tujuan model adalah
memprediksi portofolio aktif di masa depan. Untuk tujuan nasabah baru, butuh evaluasi
tambahan yang juga menahan kelompok nasabah. Random split akan mencampur shock waktu.

## Library dan contoh kode

`pandas`, `numpy`: rasio, kondisi, shift dan datetime. `json`: feature contract.
Metode: domain feature engineering, cyclical encoding dan temporal holdout.

```python
from insurance_lab.workshop import read_policy, FEATURES
from insurance_lab.config import split_months

df = read_policy(5, "policy_features.csv")
parts = split_months(df)
print(df[FEATURES].head())
assert parts["train"].label_end_date.max() < parts["validation"].snapshot_date.min()
assert parts["validation"].label_end_date.max() < parts["test"].snapshot_date.min()
```

Kode: `day5` pada [workshop.py](../insurance_lab/workshop.py), fungsi engineering
dan audit lag pada [data.py](../insurance_lab/data.py).

## Output dan tugas

- [policy_features.csv](outputs/policy_features.csv): fitur beserta metadata audit dan label.
- [acquisition_features.csv](outputs/acquisition_features.csv): fitur lag.
- [feature_contract.json](outputs/feature_contract.json): allowlist fitur model dan larangan.
- [temporal_split.csv](outputs/temporal_split.csv), [HASIL.md](outputs/HASIL.md).

CSV fitur masih memuat label untuk evaluasi. Model **hanya** membaca allowlist,
bukan semua kolom selain target. `paid_full_next_month`, koleksi aktual dan tanggal
akhir label tidak boleh masuk model churn.

Latihan: ubah actual polis baru pada minggu terakhir di salinan DataFrame; buktikan
lag historis minggu tersebut tidak berubah. Jelaskan beda fitur lag dan target lag.
Deliverable: feature specification lima kolom (nama, rumus, source, available_at,
alasan bisnis). Syarat lulus: dua assertion maturity lolos dan tidak ada fitur masa depan.

Lanjut: [day6 — modeling](../day6-modeling/README.md).
