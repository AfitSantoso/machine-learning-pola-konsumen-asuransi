# Data dictionary jalur 8 pertemuan

Sumber generator: [workshop_data.py](../insurance_lab/workshop_data.py).
Data tersimpan di `day1-business-data-understanding/outputs/`, bukan menimpa `data/raw/`.
Satu customer memiliki satu polis, tanpa identitas pribadi nyata. Seluruh uang, pendapatan,
aktivitas dan outcome merupakan angka buatan.

## Policy raw dan fitur

| Kolom | Satuan / ketersediaan | Definisi |
| --- | --- | --- |
| customer_id | ID | Identitas buatan; dilarang sebagai fitur |
| snapshot_date | tanggal | Awal bulan saat polis masih aktif |
| feature_as_of | tanggal | Cutoff sehari sebelum snapshot |
| label_end_date | tanggal | Akhir eksklusif periode outcome bulan berikutnya |
| entry_date | tanggal | Awal observasi; inception bagi nasabah baru |
| is_inception_cohort | bool | Inception teramati setelah awal dataset |
| age | tahun | Umur awal, disederhanakan tetap |
| region | kategori | Lima wilayah sintetis; dapat missing |
| product | kategori | Kesehatan, Jiwa, Kendaraan |
| income_band | kategori | Low/Mid/High; bukan klasifikasi resmi |
| income_monthly_idr | IDR | Pendapatan fiktif tetap per segmen |
| tenure_months | bulan | Usia polis pada snapshot, termasuk tenure sebelum observasi bagi cohort lama |
| premium_idr | IDR/bulan | Premi kontraktual saat snapshot; belum tentu terkoleksi |
| premium_change_pct | proporsi | Level 0,10 relatif premi dasar sejak Jan 2025; bukan perubahan month-on-month |
| economic_stress_index | indeks | Konteks biaya buatan; bukan BPS/BI |
| months_to_renewal | 0–11 bulan | Window renewal ≤1 |
| late_payments_3m | 0–3 | Bulan historis dengan keterlambatan |
| complaints_3m | 0–3 | Bulan historis dengan keluhan |
| claims_3m | 0–3 | Bulan historis dengan klaim, bukan jumlah tagihan klaim |
| claims_12m | 0–12 | Bulan dengan klaim dalam maksimum 12 bulan teramati |
| observed_history_months | 0–12 | Panjang histori perilaku yang teramati, bukan tenure |
| children_count | hitungan | Jumlah anak tercatat sebelum snapshot |
| second_child_recent | 0/1 | Perubahan dari satu menjadi dua anak pada tiga bulan terakhir |
| days_since_contact | hari | Recency kontak sintetis; bukan derived dari ledger kontak nyata |
| app_sessions_1m | hitungan | Aktivitas historis; missing sengaja disisipkan |
| event_name | kategori | Window bulanan perencanaan; sudah diketahui sebelum outcome |
| promo_arm | 0/1 | Penugasan random tetap per customer, untuk audit eksperimen |
| promo_received | 0/1 | Arm aktif pada Ramadan/Lebaran; penugasan = penerimaan dalam simulator |
| churn_next_month | 0/1, label | Terminal cancel/lapse dalam interval snapshot sampai label_end_date |
| paid_full_next_month | 0/1, label | Bayar penuh dalam interval; churn=1 mengharuskan paid=0 dalam penyederhanaan ini |
| collected_next_month_idr | IDR, outcome | premium_idr × paid_full_next_month; tanpa partial payment |
| premium_to_income | rasio, day5 | Beban premi kontraktual terhadap pendapatan |
| renewal_payment_interaction | hitungan, day5 | 1(renewal ≤1) × late_payments_3m |
| no_claim_full_year | 0/1/NaN, day5 | claims_12m=0 jika histori penuh; NaN jika histori belum cukup |

Satu baris per `customer_id × snapshot_date`. Setelah churn terminal, tidak ada snapshot
berikutnya. Outcome memiliki horizon satu bulan, bukan “akan pernah churn”. Fitur perilaku
dianggap tersedia sebelum cutoff tanpa reporting delay; produksi wajib memodelkan delay.

Untuk awal dataset, histori belum penuh walaupun tenure lama. Tidak ada pre-inception
activity; rolling sums memakai maksimum panjang observasi. Birth update terjadi sebelum
snapshot, dengan window tiga bulan termasuk bulan pertama tercatat. Detail umur keluarga
dan produk disederhanakan; jangan menganggap dummy ini model demografi Indonesia.

## Acquisition raw dan fitur

Grain `region × week`, week adalah Senin. Acquisition dan policy berasal dari populasi
simulasi berbeda. Jumlah new_policies tidak sama dengan jumlah customer entry policy.

| Kolom | Definisi dan ketersediaan |
| --- | --- |
| week, region | Kunci wilayah-minggu |
| campaign_planned | Jadwal minggu berjalan, diketahui sebelum week |
| inbound_leads | Lead aktual minggu berjalan; jangan dipakai memprediksi outcome minggu sama |
| search_index | Indeks minat buatan, bukan Google Trends nyata |
| referrals | Referral aktual minggu berjalan |
| new_policies | Count target minggu berjalan |
| event_name | Label konteks kalender untuk analisis event |
| new_policies_lag1 / lag4 | Actual polis satu/empat minggu sebelumnya per region |
| leads_lag1, search_index_lag1, referrals_lag1 | Sinyal minggu sebelumnya |
| campaign_lag2 | Campaign dua minggu sebelumnya |
| season_sin, season_cos | Encoding siklus minggu tahunan |

`new_policies / inbound_leads` bukan conversion rate cohort yang valid: kedua angka
tidak dijamin berasal dari individu/cohort lead yang sama. Empat minggu pertama per
wilayah dibuang dari fitur karena lag4 belum ada.

## Asumsi dan treatment

Window event: Ramadan/Lebaran April 2023/2024 dan Maret 2025/2026; Juli tahun ajaran
baru; Agustus Kemerdekaan; Desember akhir tahun. Ini window perencanaan bulanan,
bukan kalender harian. Sumber tanggal referensi 2024/2025 ditautkan di materi day4;
tahun 2026 diperlakukan sebagai skenario perencanaan, tidak sebagai tanggal resmi terverifikasi.

Simulator sengaja memberi hubungan antara keterlambatan, renewal, histori klaim,
update anak kedua dan churn. Promo mengurangi log-odds churn, bukan otomatis
menjamin pembayaran atau retention. Efek ini merupakan koefisien buatan.
Random arm ditentukan sebelum outcome. Analisis ITT memakai paparan Lebaran pertama
per customer agar tidak mengondisikan pada survival akibat treatment sebelumnya.

Formula psikologis tidak ada: data tidak mengukur rasa membutuhkan asuransi.
Untuk menguji motif perlu survei dengan definisi dan sampling yang tepat.

## Model contract dan batas produksi

Allowlist fitur ada di [workshop.py](../insurance_lab/workshop.py) dan output
`day5-feature-engineering/outputs/feature_contract.json`. Outcome pembayaran,
koleksi dan churn tidak pernah masuk fitur churn. `promo_arm` digunakan untuk estimasi
eksperimen, sementara model prediktif memakai exposure `promo_received` yang diketahui.

Produksi membutuhkan source system, event_time, ingestion_time, revisi record,
aturan label maturation, persetujuan akses data, definisi pembatalan vs lapse dan
business calendar yang berlaku. Unknown category ditoleransi encoder, tetapi tetap perlu
monitoring. Model dan dashboard kelas belum menyediakan live CRM, uplift, causal pricing,
monitoring otomatis, enkripsi penyimpanan atau multi-policy household modeling.
