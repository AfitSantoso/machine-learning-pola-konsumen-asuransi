# Workshop 8 pertemuan — perilaku konsumen asuransi

Jalur project-based learning: mulai dari raw policy dan acquisition, lalu menghasilkan
rekomendasi retensi dan eksperimen bisnis yang dapat dipertanggungjawabkan.
Semua data, pola konsumen dan nilai uang adalah **sintetis**, bukan hasil studi nasabah Indonesia.
Konteks kalender Indonesia membuat latihan relevan; tidak menjadikan hasilnya bukti pasar nyata.

## Peta kelas

Delapan pertemuan × 180 menit = 24 jam. Setiap pertemuan terdiri atas pengantar,
demonstrasi, praktik, diskusi dan review. Prasyarat peserta: Python dasar dan membaca CSV.
Materi mengajar seluruhnya Markdown; kode bersama disimpan sebagai modul Python supaya
tidak ada delapan salinan algoritma yang sulit dirawat.

| Hari | Materi dan panduan | Metode utama | Output yang bisa diperiksa |
| --- | --- | --- | --- |
| 1 | [Business & data understanding](day1-business-data-understanding/README.md) | Grain, target, hipotesis, profiling | Dua raw CSV, schema, kalender, manifest |
| 2 | [Data quality](day2-data-quality/README.md) | Key/timestamp/terminal-event audit | Cleaned CSV, audit JSON, grafik missing |
| 3 | [EDA](day3-EDA/README.md) | KPI, timeline, segmentasi | Tren churn/payment, KPI bulanan |
| 4 | [Event & cohort](day4-event-cohort-analysis/README.md) | Cohort survival, descriptive segments, randomized promo | Tabel keluarga/klaim/event, ITT dan CI |
| 5 | [Feature engineering](day5-feature-engineering/README.md) | Rasio, interaksi, lag, temporal split | Feature CSV, contract dan split |
| 6 | [Modeling](day6-modeling/README.md) | Dummy, logistik, HGB; naive dan Poisson | Validation, importance, model joblib |
| 7 | [Evaluation](day7-evaluation/README.md) | AP, lift, calibration, bootstrap, MAE/WAPE | Metrik holdout, residual, uncertainty |
| 8 | [Business insights](day8-business-insights/README.md) | Memo, kapasitas, sensitivitas, desain pilot | Dashboard HTML, action list, memo bisnis |

Fitur diletakkan sebelum modeling agar peserta memahami bahan yang masuk model.
Setiap folder memiliki `README.md` sebagai bahan ajar dan `outputs/HASIL.md` untuk
membaca hasil eksekusi; file CSV/grafik/HTML merupakan bukti hasil tahap tersebut.

## Cara mulai

Hasil sudah disiapkan. Buka [dashboard day8](day8-business-insights/outputs/dashboard.html)
di browser dan [memo bisnis](day8-business-insights/outputs/BUSINESS_MEMO.md) untuk melihat
tujuan akhir, lalu ajarkan dari day1. Tidak memerlukan layanan berbayar, GPU atau data internet.

macOS/Linux, jalankan dari root project:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m insurance_lab.workshop --all
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m insurance_lab.workshop --all
```

Python 3.11+ direkomendasikan. Snapshot dependency verifikasi awal project ada di
`requirements-lock.txt`; versi yang benar-benar digunakan untuk jalur workshop ada pada
[manifest day1](day1-business-data-understanding/outputs/manifest.json). Modul workshop tidak
menambah dependency. `requirements.txt` adalah rentang kompatibilitas, bukan jaminan
hasil numerik identik lintas versi.

## Menjalankan per pertemuan

```bash
python -m insurance_lab.workshop --day 1 --customers 4000 --seed 26
python -m insurance_lab.workshop --day 2
python -m insurance_lab.workshop --day 3
python -m insurance_lab.workshop --day 4
python -m insurance_lab.workshop --day 5
python -m insurance_lab.workshop --day 6
python -m insurance_lab.workshop --day 7
python -m insurance_lab.workshop --day 8
```

Jalankan berurutan; minimal 1.000 nasabah. Default 4.000 memberi sekitar puluhan ribu
snapshot. Untuk eksperimen seed/ukuran lain, gunakan `--all --seed 42 --customers 2000`.
Rerun menulis ulang hasil pada delapan folder ini. Simpan salinan project jika ingin
membandingkan beberapa eksperimen. `--seed` dan `--customers` menentukan generator day1;
day6 membaca seed dari manifest day1, sehingga perintah kelas tidak perlu mengulang seed.

Checkpoint `stage.json` dan checksum memeriksa output sebelumnya. Jika day1 dibuat
ulang tetapi model lama masih ada, menjalankan langsung day7 akan ditolak: ulangi
day2–day6 agar input/model konsisten. Untuk latihan mengubah data, gunakan DataFrame
salinan di memori. Mengedit output kanonis mengharuskan tahap pembuatnya dibuat ulang.

## Organisasi dan batas jalur

```text
insurance_lab/workshop_data.py      # Generator khusus kelas 8 hari
insurance_lab/workshop.py           # Tahap disk-backed, CLI, model dan laporan
day1-business-data-understanding/   # README + outputs masing-masing hari
day2-data-quality/
day3-EDA/
day4-event-cohort-analysis/
day5-feature-engineering/
day6-modeling/
day7-evaluation/
day8-business-insights/
docs/WORKSHOP_DATA_DICTIONARY.md     # Kontrak data dan asumsi simulator
tests/test_workshop.py              # Pemeriksaan semantik dan artifact
```

`python build_case.py` tetap menjalankan paket lama lengkap dengan notebook dan slide.
`python -m insurance_lab.workshop` menjalankan jalur 8 hari ini dengan data yang diperkaya.
Slide/notebook/laporan lama bukan output dari dataset workshop baru; jangan mencampur
angka keduanya dalam presentasi. Semua cross-day output workshop diambil dari folder day.

## Panduan pengajar dan hasil belajar

Gunakan README tiap hari sebagai teaching notes; setiap file memuat tujuan, agenda,
konsep, library, contoh kode, lokasi implementasi, output, latihan dan kriteria selesai.
Kelompok disarankan 2–3 murid. Minta mereka menulis hipotesis sebelum melihat output
day4 dan menulis keputusan sebelum membuka memo otomatis day8.

Penilaian akhir tersedia di README day8: KPI 20%, audit/waktu 20%, analisis 25%,
rekomendasi 20%, komunikasi 15%. Keberhasilan bukan harus menemukan arah yang sama
pada setiap seed, melainkan membuktikan temuan dengan output dan mengakui uncertainty.

Debrief simulator setelah presentasi: koefisien family update, no-claim, season dan promo
sengaja ditetapkan di generator. Efek promo dapat diestimasi pada randomisasi sintetis,
sedangkan efek premi serentak dan motif psikologis belum dapat diidentifikasi.
Jangan menyimpulkan “tidak klaim berarti tidak butuh asuransi” atau “harga pasti aman naik”.

## Verifikasi

```bash
python -m unittest discover -s tests -v
```

Pengujian mencakup kontrak pipeline lama dan workshop baru. Checksum hasil workshop
tersedia di [checksums.json](day8-business-insights/outputs/checksums.json).
Dashboard memakai gambar relatif lokal; pertahankan susunan folder saat membagikan project.
Untuk membuka notebook secara interaktif, Jupyter bersifat opsional dan bukan syarat kelas ini.
