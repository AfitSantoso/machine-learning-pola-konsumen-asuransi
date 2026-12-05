# Hasil pertemuan 2

Semua angka berikut berasal dari data sintetis hasil eksekusi.

Audit lolos: 0 duplikasi; tidak ada snapshot setelah churn.

Tidak membuang nasabah yang memiliki missing value. Imputasi dipelajari di train pada day6. Baris terminal tetap dipertahankan sebagai outcome penting.

| column | missing_count | missing_pct |
| --- | --- | --- |
| region | 595 | 0.5226 |
| app_sessions_1m | 1123 | 0.9863 |

![Missingness](missingness.png)
