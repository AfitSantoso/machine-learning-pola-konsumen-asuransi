# Day 1 — Pertanyaan bisnis dan memahami raw data

## Tujuan dan cerita project

Anda adalah analis perusahaan asuransi fiktif. Manajemen melihat premi naik tetapi
nasabah tetap bertahan. Pada waktu lain pembatalan meningkat tanpa perubahan harga.
Tim marketing ingin mengetahui apakah promo membantu pembayaran dan apakah waktu
event memengaruhi akuisisi. Tugas akhir Anda adalah memo keputusan berbasis bukti,
bukan sekadar model berakurasi tinggi.

Setelah pertemuan ini, murid mampu membedakan unit data, merumuskan hipotesis,
mendefinisikan target, dan menjelaskan informasi yang tersedia saat prediksi dibuat.
Prasyarat: dasar Python, variabel, fungsi dan membaca CSV. Durasi: 180 menit.

## Agenda pengajaran

| Menit | Kegiatan |
| --- | --- |
| 0–25 | Cerita bisnis: keputusan apa yang akan berubah setelah analisis? |
| 25–55 | Target, grain, denominator dan periode label |
| 55–75 | Demonstrasi policy dan acquisition raw |
| 75–85 | Istirahat |
| 85–140 | Praktik membaca schema dan membuat daftar hipotesis |
| 140–165 | Diskusi event, pembayaran dan risiko kesimpulan |
| 165–180 | Review hasil dan exit ticket |

## Menjalankan dari root project

```bash
python -m insurance_lab.workshop --day 1 --customers 4000 --seed 26
```

Gunakan environment pada [panduan utama](../WORKSHOP_8_PERTEMUAN.md). Hasil sudah
tersedia di [outputs/HASIL.md](outputs/HASIL.md), sehingga kelas bisa dimulai tanpa training.
Perintah ini menghasilkan ulang data jalur 8 pertemuan; setelah mengubah seed atau ukuran
data, jalankan ulang day2–day8. Data pipeline lama di `data/raw/` tetap terpisah.

## Materi inti

**Grain policy:** satu nasabah, satu polis, satu snapshot awal bulan. Nasabah yang sama
muncul berkali-kali selama masih aktif. `customer_id` unik hanya pada tingkat nasabah;
kunci baris adalah pasangan `customer_id` dan `snapshot_date`.

**Grain acquisition:** satu wilayah, satu minggu. Targetnya jumlah polis baru.
Ini populasi simulasi terpisah; tidak bisa di-join langsung ke policy pada tingkat individu
dan tidak direkonsiliasi dengan entry nasabah policy.

**Target churn:** terminal lapse/cancel selama interval `[snapshot_date, label_end_date)`.
**Target pembayaran:** apakah premi dibayar penuh selama interval yang sama.
Tidak membayar penuh bulan ini belum tentu langsung churn; `1 − churn` bukan payment rate.
Klaim juga berbeda dari pembayaran premi.

**Batas waktu:** `feature_as_of` adalah sehari sebelum snapshot. Label hanya boleh
digunakan setelah `label_end_date`. Premi kontraktual dan jadwal promo sudah diketahui
sebelum bulan prediksi; koleksi kas aktual belum diketahui.

Contoh: snapshot 1 April memakai perilaku sampai 31 Maret. Churn April baru diketahui
setelah 1 Mei. Memasukkan pembayaran April ke model churn April adalah leakage.

## Hipotesis yang dibawa sampai day8

| Pertanyaan | Data yang diperlukan | Kesimpulan yang mungkin sah |
| --- | --- | --- |
| Premi naik, mengapa tetap bertahan? | Timeline premi, renewal, pembayaran, control harga | Deskripsi sebelum/sesudah; motif memerlukan riset tambahan |
| Promo Lebaran membantu? | Penugasan promo dan kelompok kontrol | ITT promo pada eksperimen sintetis |
| Anak kedua berkaitan dengan churn? | Update keluarga sebelum snapshot | Asosiasi segmen, bukan sebab otomatis |
| Setahun tanpa klaim berkaitan dengan churn? | Histori penuh 12 bulan | Asosiasi; persepsi manfaat perlu survei |
| Campaign ramai tapi akuisisi tertunda? | Lead, campaign dan lag per wilayah | Hubungan waktu dan kemampuan prediksi |

## Library dan metode

- `pandas`: `read_csv`, `head`, `info`, `nunique`, agregasi.
- `numpy`: bilangan acak reproducible untuk simulator.
- `pathlib`, `json`: lokasi file dan manifest.
- Belum ada algoritma ML; business understanding menentukan apakah target ML berguna.

```python
import pandas as pd
from insurance_lab.workshop import folder

policy = pd.read_csv(folder(1) / "policy_raw.csv")
acq = pd.read_csv(folder(1) / "acquisition_raw.csv")
print(policy[["customer_id", "snapshot_date", "premium_idr", "churn_next_month"]].head())
print(len(policy), policy.customer_id.nunique())
print(acq.groupby("region").new_policies.sum())
```

Implementasi: [workshop_data.py](../insurance_lab/workshop_data.py), fungsi `generate`;
orkestrasi: [workshop.py](../insurance_lab/workshop.py), fungsi `day1`.
Definisi lengkap: [kamus data workshop](../docs/WORKSHOP_DATA_DICTIONARY.md).

## Output dan cara membaca

- [policy_raw.csv](outputs/policy_raw.csv): raw bulanan untuk investigasi retensi.
- [acquisition_raw.csv](outputs/acquisition_raw.csv): raw mingguan untuk pertumbuhan.
- [event_calendar.csv](outputs/event_calendar.csv): window kalender simulasi.
- [policy_schema.csv](outputs/policy_schema.csv): tipe dan missing values.
- [manifest.json](outputs/manifest.json): seed, jumlah nasabah dan versi library.
- [HASIL.md](outputs/HASIL.md): ringkasan angka aktual hasil eksekusi.

## Latihan dan penilaian

Minta setiap kelompok menulis problem statement 150 kata, tiga hipotesis, definisi
churn rate dan payment rate, serta lima kolom yang tidak boleh dipakai sebagai fitur.
Exit ticket: mengapa 50.000 baris policy tidak berarti 50.000 nasabah?

Kriteria selesai: murid menyebut keputusan bisnis, grain kedua tabel, horizon target,
denominator dan waktu ketersediaan fitur dengan benar. Pegangan pengajar: jangan
membocorkan koefisien simulator sebelum kelompok menulis hipotesisnya.

Lanjut: [day2 — kualitas data](../day2-data-quality/README.md).
