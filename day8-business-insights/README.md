# Day 8 — Dari analisis ke keputusan bisnis

## Tujuan dan agenda (180 menit)

Menyampaikan hasil seolah sedang menjelaskan kepada kepala bisnis asuransi:
apa yang ditemukan, seberapa kuat buktinya, tindakan apa yang layak diuji, dan
bagaimana membuktikan bahwa tindakan itu menghasilkan perbaikan.

| Menit | Kegiatan |
| --- | --- |
| 0–25 | Review pertanyaan awal dan bukti yang sudah tersedia |
| 25–60 | Demonstrasi dashboard dan memo bisnis |
| 60–85 | Kapasitas kontak, biaya dan nilai yang diharapkan |
| 85–95 | Istirahat |
| 95–135 | Menulis memo dan desain pilot |
| 135–170 | Presentasi kelompok dan tanya jawab stakeholder |
| 170–180 | Penilaian dan debrief simulator |

```bash
python -m insurance_lab.workshop --day 8
```

## Hasil akhir yang langsung bisa dibuka

- [Dashboard offline](outputs/dashboard.html): tren, event, eksperimen, keluarga,
  klaim, sensitivitas bisnis dan daftar review. Buka sebagai file HTML di browser;
  tidak membutuhkan server, akun, koneksi internet atau library JavaScript eksternal.
- [Memo bisnis lengkap](outputs/BUSINESS_MEMO.md): kesimpulan memakai angka hasil run.
- [Action list CSV](outputs/action_list.csv): prioritas snapshot historis terakhir;
  tidak memuat label churn, payment atau kas masa depan.
- [Business scenarios CSV](outputs/business_scenarios.csv) dan
  [grafik sensitivitas](outputs/business_scenarios.png).
- [HASIL.md](outputs/HASIL.md), [checksums.json](outputs/checksums.json).

Jika hanya menyalin folder day8, dua panel gambar membutuhkan folder day3.
Untuk berbagi dashboard utuh, salin seluruh struktur day1–day8, atau setidaknya day3
dan day8 dengan nama folder tetap. Seluruh angka sudah berlabel sintetis.

## Mengubah pertanyaan menjadi narasi yang tepat

| Pertanyaan bisnis | Bukti yang disajikan | Bahasa yang tepat |
| --- | --- | --- |
| Apakah Lebaran membuat nasabah tetap membayar? | Payment rate event dan ITT promo | Ada pola pembayaran; eksperimen mengestimasi promo, bukan efek hari raya |
| Apakah anak kedua berkaitan dengan keluar? | Churn pada update anak kedua tiga bulan terakhir | Ada/tidak ada perbedaan segmen pada simulasi; perlu validasi kebutuhan keluarga |
| Apakah orang tanpa klaim merasa tidak membutuhkan asuransi? | Histori 12 bulan penuh dan churn | Perilaku teramati; motif belum diukur, butuh survei |
| Apakah premi aman dinaikkan? | Churn sebelum/sesudah dan komposisi | Belum ada pembanding untuk mengisolasi efek harga |
| Siapa yang ditinjau lebih dahulu? | Ranking churn dan kapasitas bulanan | Prioritas review; bukan daftar orang yang pasti bisa diselamatkan |

Angka aktual dan arah hasil harus mengikuti output. Jika perubahan seed mengubah
temuan, jangan mempertahankan cerita lama. Template memo menarik angka dari tabel,
sehingga contoh kesimpulan tidak terpisah dari hasil analisis.

## Memahami nilai bisnis

`expected_net = p_churn × assumed_rescue_fraction × annual_margin − contact_cost`.

Asumsi kelas: margin tahunan = premi × 12 × 20%; biaya kontak Rp15.000;
rescue conditional = 5%, 10%, 20%, 30%. Rescue adalah peluang menyelamatkan calon churn,
belum hasil eksperimen layanan pada action list ini. Model churn tidak memprediksi
uplift. Perhitungan belum mencakup biaya promo, klaim, kanibalisasi dan diskonto.

Contoh manual: score 0,10, margin Rp1.200.000, rescue 20%, biaya Rp15.000
→ expected net Rp9.000. Angka positif adalah skenario, bukan keuntungan tercapai.
Skenario negatif juga harus dilaporkan; jangan menyeleksi asumsi yang hanya terlihat bagus.

## Dari rekomendasi ke pilot

Acak nasabah eligible pada tingkat customer ke layanan biasa dan intervensi.
Stratifikasi menurut risiko/region bila diperlukan. Tentukan baseline, minimum effect,
power dan ukuran sampel sebelum mulai; jangan menentukan ukuran hanya dari kapasitas kelas.

KPI utama: pembayaran penuh 30 hari. KPI sekunder: churn 90 hari, margin bersih setelah
seluruh biaya. Guardrail: keluhan, opt-out dan ketimpangan layanan antarsegmen.
Tetapkan aturan berhenti, durasi dan jadwal review sebelum membaca hasil pilot.
Data keluarga hanya dipakai untuk review kebutuhan yang relevan dan tervalidasi.

Untuk produksi, minta raw payment ledger, klaim dengan timestamp pelaporan, jadwal
tagihan/renewal, campaign exposure dan allocation, alasan cancel, serta survei manfaat.
Jangan mengganti `paid_rate` dengan status aktif karena ledger belum tersedia.

## Library dan implementasi

`pandas` untuk konsolidasi dan action list; `numpy` untuk skenario;
`matplotlib` untuk grafik; HTML/CSS lokal untuk laporan offline; `hashlib` untuk checksum.
Tidak ada algoritma ML baru pada day8. Fungsi `day8` pada
[workshop.py](../insurance_lab/workshop.py) mengonsumsi output day3/day4/day7,
memakai probabilitas sebelum outcome untuk daftar review, lalu menulis memo dan dashboard.

## Tugas akhir dan rubrik

Deliverable kelompok: memo maksimal dua halaman, presentasi tujuh menit, action list,
dan rancangan pilot satu halaman. Gunakan memo otomatis sebagai contoh, bukan pengganti
penalaran kelompok. Presentasi harus memuat keputusan, bukti, alternatif penjelasan,
besar dampak/ketidakpastian, biaya dan next step.

| Aspek | Bobot | Bukti lulus |
| --- | --- | --- |
| Pertanyaan dan KPI bisnis | 20 | Definisi payment/churn dan keputusan jelas |
| Audit dan waktu fitur | 20 | Grain, histori klaim, split dan leakage benar |
| Analisis dan evaluasi | 25 | Denominator, baseline, effect size dan limitation |
| Rekomendasi ekonomis | 20 | Kapasitas, asumsi biaya, sensitivitas dan pilot |
| Komunikasi | 15 | Narasi ringkas, angka dapat ditelusuri ke output |

Pegangan pengajar: setelah presentasi, buka koefisien pada `workshop_data.py` untuk
menjelaskan bagaimana pola ditanam. Tekankan bahwa mengetahui formula simulator
tidak sama dengan mengetahui penyebab perilaku nasabah nyata. Pengembangan lanjutan:
survival modeling, uplift dengan treatment log, multi-horizon acquisition dan monitoring.
