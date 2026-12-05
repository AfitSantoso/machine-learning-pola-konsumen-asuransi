# Hasil pertemuan 7

Semua angka berikut berasal dari data sintetis hasil eksekusi.

| model | rows | positives | prevalence | roc_auc | average_precision | brier | precision_at_10pct | recall_at_10pct | lift_at_10pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | 17468 | 311 | 0.0178 | 0.7063 | 0.0548 | 0.0172 | 0.0543 | 0.3055 | 3.0473 |

AP bootstrap customer 95% [0.0417, 0.0760]. Interval tidak menangkap seluruh shock kalender bersama atau ketidakpastian training.

| model | weekly_mae | wape |
| --- | --- | --- |
| poisson_regression | 13.8082 | 0.0908 |

Evaluasi akuisisi adalah satu minggu ke depan, dengan actual lag minggu sebelumnya tersedia; bukan forecast seluruh horizon sekaligus. Top10 dialokasikan per bulan; confusion matrix memakai threshold validation tetap. Jangan tuning kembali menggunakan test.

![Calibration](calibration.png)
