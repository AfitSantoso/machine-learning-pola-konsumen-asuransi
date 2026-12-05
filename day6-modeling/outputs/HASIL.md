# Hasil pertemuan 6

Semua angka berikut berasal dari data sintetis hasil eksekusi.

Model churn terpilih: **logistic_regression**; threshold validation 0.0383. Test belum dievaluasi pada tahap ini.

| model | rows | positives | prevalence | roc_auc | average_precision | brier | precision_at_10pct | recall_at_10pct | lift_at_10pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prevalence_baseline | 12468 | 246 | 0.0197 | 0.5000 | 0.0197 | 0.0194 | 0.0232 | 0.1179 | 1.1768 |
| logistic_regression | 12468 | 246 | 0.0197 | 0.7077 | 0.0683 | 0.0190 | 0.0608 | 0.3089 | 3.0840 |
| hist_gradient_boosting | 12468 | 246 | 0.0197 | 0.6976 | 0.0617 | 0.0190 | 0.0673 | 0.3415 | 3.4086 |

Akuisisi: | model | weekly_mae |
| --- | --- |
| lag1_naive | 21.0455 |
| poisson_regression | 12.1279 |

![Importance](importance.png)

Importance mengukur kontribusi prediksi, bukan alasan kausal nasabah. Baseline ikut seleksi; model kompleks tidak otomatis lebih baik.
