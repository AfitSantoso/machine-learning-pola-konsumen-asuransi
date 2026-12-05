# Hasil pertemuan 4

Semua angka berikut berasal dari data sintetis hasil eksekusi.

| dimension | segment | exposures | unique_customers | churned | churn_rate | paid_rate |
| --- | --- | --- | --- | --- | --- | --- |
| event_name | Akhir_tahun | 7663 | 3464 | 134 | 0.0175 | 0.9405 |
| event_name | Kemerdekaan | 9941 | 3644 | 210 | 0.0211 | 0.9312 |
| event_name | Ramadan_Lebaran | 10170 | 3790 | 112 | 0.0110 | 0.9569 |
| event_name | Reguler | 76026 | 3985 | 1283 | 0.0169 | 0.9428 |
| event_name | Tahun_ajaran_baru | 10063 | 3688 | 257 | 0.0255 | 0.9254 |
| premium_period | Sebelum | 63188 | 3630 | 1043 | 0.0165 | 0.9417 |
| premium_period | Setelah +10% | 50675 | 2957 | 953 | 0.0188 | 0.9410 |
| second_child_recent | 0 | 112998 | 4000 | 1954 | 0.0173 | 0.9416 |
| second_child_recent | 1 | 865 | 303 | 42 | 0.0486 | 0.9156 |
| no_claim_full_year | 0 | 43840 | 2751 | 630 | 0.0144 | 0.9438 |
| no_claim_full_year | 1 | 25765 | 2573 | 675 | 0.0262 | 0.9329 |

## Eksperimen promo sintetis

| control_n | treated_n | control_churn | treated_churn | risk_difference | ci95_low | ci95_high | method |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1865 | 1925 | 0.0145 | 0.0083 | -0.0062 | -0.0129 | 0.0006 | First exposure per randomized customer; Wald normal CI |

Selisih treatment − control: **-0.62 poin persentase**, 95% CI [-1.29, 0.06]. Interval normal ini bersifat ilustratif; untuk kejadian langka gunakan interval lebih robust. Randomisasi mendukung estimasi ITT promo pada paparan pertama dalam simulator, bukan efek Lebaran atau premi. Perbandingan segmen lain bersifat deskriptif, berulang per nasabah, tanpa interval independen per baris.

![Event](event_churn.png)
