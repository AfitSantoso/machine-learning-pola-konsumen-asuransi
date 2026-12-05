# Memo bisnis — portofolio asuransi sintetis

## Keputusan yang disarankan

Lakukan pilot retensi terukur: review kebutuhan keluarga, bantuan pembayaran, dan edukasi manfaat proteksi sesuai konteks nasabah. Uji secara acak sebelum memperluas promo; jangan menaikkan/menurunkan premi otomatis berdasarkan model ini.

## Bukti perilaku dari data

- Perubahan menjadi anak kedua dalam 3 bulan: selisih churn **+3.13 poin persentase** dibanding kelompok pembanding; asosiasi pada simulator, bukan bukti penyebab.
- Tidak ada klaim selama 12 bulan observasi penuh: selisih churn **+1.18 poin persentase** dibanding kelompok pembanding; asosiasi pada simulator, bukan bukti penyebab.
- Premi +10%: churn sebelum 1.65%, sesudah 1.88%. Perubahan komposisi, waktu dan survival bercampur dengan perubahan harga; belum mengisolasi efek premi.
- Promo Ramadan/Lebaran: ITT paparan pertama -0.62 poin persentase; 95% CI [-1.29, 0.06] (mencakup nol). Ini efek penugasan promo dalam dunia sintetis, bukan efek hari raya.

## Event dan pembayaran

| dimension | segment | exposures | unique_customers | churned | churn_rate | paid_rate |
| --- | --- | --- | --- | --- | --- | --- |
| event_name | Akhir_tahun | 7663 | 3464 | 134 | 0.0175 | 0.9405 |
| event_name | Kemerdekaan | 9941 | 3644 | 210 | 0.0211 | 0.9312 |
| event_name | Ramadan_Lebaran | 10170 | 3790 | 112 | 0.0110 | 0.9569 |
| event_name | Reguler | 76026 | 3985 | 1283 | 0.0169 | 0.9428 |
| event_name | Tahun_ajaran_baru | 10063 | 3688 | 257 | 0.0255 | 0.9254 |

`paid_rate` benar-benar memakai label bayar penuh, bukan 1 − churn. Tidak ada klaim tidak membuktikan nasabah merasa tidak membutuhkan proteksi; uji persepsi lewat survei/wawancara. Variabel keluarga harus tervalidasi dan dibatasi penggunaannya pada layanan yang relevan, bukan dasar perlakuan harga yang merugikan.

## Kemampuan model dan kapasitas tim

Model logistic_regression: AP test 0.0548, baseline prevalensi 0.0178, lift top10 bulanan 3.05×. Action list snapshot 2026-09: 203 dari 2028 polis aktif, dipilih sesuai kapasitas 10% (pembulatan ke atas). Ini replay historis, bukan scoring nasabah nyata hari ini. Akuisisi: poisson_regression, MAE total mingguan 13.81 polis, WAPE 9.08%.

## Nilai bisnis: skenario, belum keuntungan aktual

| assumed_rescue_fraction | contacts | hypothetical_net_idr |
| --- | --- | --- |
| 0.0500 | 203 | -2208867.5570 |
| 0.1000 | 203 | -1372735.1140 |
| 0.2000 | 203 | 299529.7721 |
| 0.3000 | 203 | 1971794.6581 |

Asumsi: margin premi tahunan 20%, biaya kontak Rp15.000, probabilitas penyelamatan bersyarat 5–30% untuk calon churn. Rumus = score × rescue × margin − biaya. Churn model bukan uplift model. Nilai ini belum memasukkan biaya promo, klaim, kanibalisasi, diskonto atau nilai waktu; gunakan untuk diskusi sensitivitas.

## Rancangan validasi bisnis berikutnya

Acak nasabah eligible ke layanan biasa dan intervensi pada customer, stratifikasi risiko dan region. Tentukan ukuran sampel berdasarkan baseline, minimum effect dan power sebelum pilot. Primary KPI: pembayaran penuh 30 hari; secondary: churn 90 hari dan net margin setelah biaya. Pantau keluhan, opt-out dan dampak antarsegmen. Tetapkan aturan berhenti dan jadwal review. Untuk harga, butuh variasi perlakuan/control yang sah; before-after serentak tidak cukup.

## Batas interpretasi

Semua pola dihasilkan simulator yang koefisiennya sengaja ditetapkan. Tidak ada bukti perilaku populasi Indonesia. Angka segmen menghitung snapshot berulang dan rentan survivor bias. Dua tabel raw adalah populasi latihan terpisah, sehingga akuisisi tidak direkonsiliasi dengan jumlah entry polis. Data eksternal produksi membutuhkan izin, definisi bisnis dan audit waktu ketersediaan.
