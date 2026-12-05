# Hasil pertemuan 1

Semua angka berikut berasal dari data sintetis hasil eksekusi.

113,863 snapshot polis, 4,000 nasabah; 975 region-minggu akuisisi. Seed 26.

Unit analisis berbeda: jangan join tabel ini pada baris individu. Polis aktif belum tentu membayar penuh. `paid_full_next_month` adalah label pembayaran terpisah dari churn.

| column | dtype | missing |
| --- | --- | --- |
| customer_id | int64 | 0 |
| snapshot_date | datetime64[us] | 0 |
| feature_as_of | datetime64[us] | 0 |
| label_end_date | datetime64[us] | 0 |
| entry_date | datetime64[us] | 0 |
| is_inception_cohort | bool | 0 |
| age | int64 | 0 |
| region | str | 595 |
| product | str | 0 |
| income_band | str | 0 |
| income_monthly_idr | int64 | 0 |
| tenure_months | int64 | 0 |
| premium_idr | int64 | 0 |
| premium_change_pct | float64 | 0 |
| economic_stress_index | float64 | 0 |
| months_to_renewal | int64 | 0 |
| late_payments_3m | int64 | 0 |
| complaints_3m | int64 | 0 |
| claims_3m | int64 | 0 |
| claims_12m | int64 | 0 |
| observed_history_months | int64 | 0 |
| children_count | int64 | 0 |
| second_child_recent | int64 | 0 |
| days_since_contact | int64 | 0 |
| app_sessions_1m | float64 | 1123 |
| event_name | str | 0 |
| promo_arm | int64 | 0 |
| promo_received | int64 | 0 |
| churn_next_month | int64 | 0 |
| paid_full_next_month | int64 | 0 |
| collected_next_month_idr | int64 | 0 |
