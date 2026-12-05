# Day 4 — Event Indonesia, cohort dan estimasi dampak promo

## Tujuan dan agenda (180 menit)

Murid membedakan asosiasi event, retention cohort, dan estimasi treatment dengan control.
Input: data bersih day2, ditafsirkan dengan pertanyaan dari day3.

| Menit | Kegiatan |
| --- | --- |
| 0–30 | Confounding dan mengapa before-after belum cukup |
| 30–65 | Event, keluarga dan histori klaim |
| 65–85 | Cohort baru, survival dan censoring |
| 85–95 | Istirahat |
| 95–145 | Randomisasi promo, risk difference dan interval |
| 145–180 | Review klaim bisnis dan batas interpretasi |

```bash
python -m insurance_lab.workshop --day 4
```

## Konteks Indonesia

Window Ramadan/Lebaran ditetapkan pada April 2023, April 2024, Maret 2025 dan Maret
2026 untuk latihan perencanaan bulanan. Ini bukan kalender hari raya harian atau durasi
resmi Ramadan. Tahun ajaran baru Juli, Kemerdekaan Agustus dan akhir tahun Desember
juga merupakan window simulasi; efeknya adalah asumsi, bukan hasil riset Indonesia.

Penetapan Idul Fitri 10 April 2024 dan 31 Maret 2025 dapat dibaca pada
[Kemenag 2024](https://kemenag.go.id/ar/pers-rilis/pemerintah-tetapkan-1-syawal-1445-h-jatuh-pada-10-april-2024-9cEIu)
dan [Kemenag 2025](https://sulteng.kemenag.go.id/ppid/berita/29/03/2025/pemerintah-tetapkan-1-syawal-1446-h-jatuh-pada-31-maret-2025).
Window Maret 2026 adalah asumsi skenario latihan, bukan verifikasi tanggal hari raya.
Tanggal resmi yang baru diumumkan setelah snapshot tidak dimasukkan sebagai fitur historis.

## Empat analisis yang berbeda

1. **Event:** bandingkan rate pembayaran dan churn menurut window; tetap deskriptif.
2. **Keluarga:** `second_child_recent=1` berarti update anak kedua tercatat dalam
   tiga bulan terakhir. Bukan seluruh keluarga dengan dua anak dan bukan informasi masa depan.
3. **Klaim:** hitung setahun tanpa klaim hanya pada `observed_history_months >= 12`.
   Nasabah baru tanpa histori tidak boleh dimasukkan sebagai “setahun tidak klaim”.
4. **Cohort:** gunakan inception baru teramati, bukan mencampur nasabah lama yang
   sudah bertahan sebelum data dimulai. Survival per tenure = produk `(1 − churn / at_risk)`.

Cohort terlambat belum punya observasi tenure panjang: itu administrative censoring,
bukan retention nol. File hanya memuat tenure yang telah teramati. Rasio aktif mentah
terhadap ukuran cohort dapat menyesatkan jika censoring diabaikan.

## Eksperimen promo

`promo_arm` diacak 50:50 per nasabah sebelum outcome, tetap sepanjang simulasi.
`promo_received` sama dengan arm hanya pada window Ramadan/Lebaran. Dalam simulator,
penugasan dan penerimaan identik; data nyata bisa mengalami noncompliance.

Analisis memakai **paparan Lebaran pertama per nasabah**. Menggabungkan seluruh
paparan tahun berikutnya dapat membandingkan kelompok survivor yang komposisinya
sudah dipengaruhi treatment. Satu baris per orang juga menghindari pseudo-replikasi.

`risk_difference = churn_treatment − churn_control`.

`SE = sqrt(p1(1−p1)/n1 + p0(1−p0)/n0)`; interval ilustratif `RD ± 1.96 × SE`.

Nilai negatif menunjukkan estimasi penurunan risiko absolut. −0,01 berarti turun satu
poin persentase, bukan turun 1% relatif. Interval yang mencakup nol menunjukkan
ketidakpastian arah pada pendekatan ini; tidak membuktikan tidak ada efek.
Untuk kejadian jarang, pertimbangkan interval skor atau randomization inference.
Tidak ada uji yang dapat mengubah data dummy menjadi bukti pasar Indonesia.

## Library dan contoh

`pandas` untuk cohort dan pemilihan paparan; `numpy` untuk standard error;
`matplotlib` untuk segmentasi. Metode: survival diskret product-limit dan
perbandingan proporsi dari randomized trial sintetis; bukan causal ML/uplift model.

```python
from insurance_lab.workshop import read_policy, promo_experiment

df = read_policy(2, "policy_clean.csv")
first, estimate = promo_experiment(df)
assert first.customer_id.is_unique
print(estimate.T)
```

Kode: `promo_experiment` dan `day4` pada [workshop.py](../insurance_lab/workshop.py).

## Output, tugas dan pegangan pengajar

- [segments.csv](outputs/segments.csv): event, premi, keluarga dan klaim dengan ukuran segmen.
- [promo_experiment.csv](outputs/promo_experiment.csv): effect size dan CI sintetis.
- [first_promo_exposure.csv](outputs/first_promo_exposure.csv): unit eksperimen untuk audit.
- [inception_survival.csv](outputs/inception_survival.csv): at-risk, churn dan survival teramati.
- [event_churn.png](outputs/event_churn.png) dan [HASIL.md](outputs/HASIL.md).

Tugas: tulis satu temuan deskriptif dan satu estimasi eksperimen; identifikasi estimand,
populasi eligible, periode, dan keterbatasan. Jelaskan mengapa efek promo berbeda dari
efek Lebaran. Challenge: plot survival dua inception cohort dan tandai panjang observasinya.

Kriteria selesai: memakai pp dengan benar, mengecualikan histori klaim tidak lengkap,
serta tidak menyebut jumlah anak atau tidak klaim sebagai alasan psikologis yang terbukti.

Lanjut: [day5 — feature engineering](../day5-feature-engineering/README.md).
