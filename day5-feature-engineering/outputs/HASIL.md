# Hasil pertemuan 5

Semua angka berikut berasal dari data sintetis hasil eksekusi.

| split | rows | customers | start | end | last_label_end |
| --- | --- | --- | --- | --- | --- |
| train | 78952 | 3898 | 2023-01-01 00:00:00 | 2025-06-01 00:00:00 | 2025-07-01 00:00:00 |
| validation | 12468 | 2598 | 2025-08-01 00:00:00 | 2025-12-01 00:00:00 | 2026-01-01 00:00:00 |
| test | 17468 | 2315 | 2026-02-01 00:00:00 | 2026-09-01 00:00:00 | 2026-10-01 00:00:00 |

Embargo Juli 2025 dan Januari 2026 agar label matang. Nasabah dapat muncul pada beberapa split karena tujuannya memprediksi bulan berikutnya untuk portofolio aktif, bukan mengukur generalisasi ke nasabah baru. `no_claim_full_year` kosong jika observasi <12 bulan; pipeline mengimputasi bersama fitur panjang histori. Fitur akuisisi memakai shift per region, bukan rolling lintas wilayah.
