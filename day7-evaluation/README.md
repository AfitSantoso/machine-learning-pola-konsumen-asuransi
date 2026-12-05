# Day 7 — Evaluasi holdout dan kesiapan keputusan

## Tujuan dan agenda (180 menit)

Mengukur kemampuan model pada masa depan yang ditahan, menilai probabilitas dan
kapasitas operasional, serta menjelaskan ketidakpastian dan kesalahan model.

| Menit | Kegiatan |
| --- | --- |
| 0–35 | AP, ROC-AUC, Brier, precision dan recall |
| 35–65 | Confusion matrix dan kapasitas kontak |
| 65–85 | Calibration dan subgroup diagnostics |
| 85–95 | Istirahat |
| 95–145 | Customer bootstrap dan residual acquisition |
| 145–180 | Evaluasi model card dan keputusan siap pilot |

```bash
python -m insurance_lab.workshop --day 7
```

Input: feature day5 dan model day6. Pipeline dimuat, bukan dilatih ulang.
Final test dipakai untuk laporan; tidak digunakan lagi memilih parameter.
Perbaikan setelah membaca test membutuhkan periode holdout baru pada eksperimen berikutnya.

## Metrik dan artinya

| Metrik | Definisi praktis | Batas interpretasi |
| --- | --- | --- |
| AP | Rata-rata precision berbobot pertambahan recall | Sensitif terhadap prevalensi |
| ROC-AUC | Kemampuan memberi ranking positif di atas negatif | Bisa tampak baik pada kelas langka |
| Brier | Rata-rata `(probabilitas − label)^2` | Mencampur calibration dan discrimination |
| Precision@top10 | Proporsi churn aktual di 10% prioritas bulanan | Bukan peluang sukses intervensi |
| Recall@top10 | Proporsi churn yang tertangkap daftar bulanan | Nasabah di luar daftar tetap dapat churn |
| Lift@top10 | Precision@top10 / prevalensi test | Pembanding random dengan kapasitas sama |
| MAE acquisition | Rata-rata absolute error total polis per minggu | Satuan polis, bukan persen |
| WAPE acquisition | Total absolute error / total actual | Bisa menyembunyikan kesalahan antarwilayah |

Confusion matrix memakai threshold dari validation. False positive: ditandai berisiko
tetapi tidak churn; false negative: churn tetapi tidak ditandai. Biaya kesalahannya
berbeda. Daftar top10% justru selalu membatasi jumlah kontak per bulan, termasuk
pembulatan ke atas pada portofolio kecil.

## Calibration, kelompok dan ketidakpastian

Pada bin probabilitas, bandingkan mean prediksi dengan mean outcome. Skor 0,10 berarti
kira-kira 10% akan churn jika model terkalibrasi pada kelompok itu, bukan kepastian
bahwa individu tersebut akan churn. Grafik yang dibuat adalah diagnostik, belum recalibration.

Periksa outcome dan ukuran segmen menurut region, income dan event. Tabel segmen ini
belum merupakan audit fairness atau audit performa lengkap: tambahkan precision/recall,
calibration dan konteks layanan jika akan diproduksikan.

Bootstrap dilakukan pada **customer**, bukan baris, agar snapshot orang yang sama
ikut tersampling bersama. Seratus replikasi memberi interval pengajaran ilustratif,
bersyarat pada model yang sudah fit. Shock waktu bersama dan ketidakpastian training
belum seluruhnya tercakup. Jangan melaporkannya sebagai jaminan kinerja produksi.

Akuisisi dievaluasi one-step-ahead. Actual minggu sebelumnya tersedia pada setiap
origin. Bila perusahaan meminta forecast delapan minggu sekaligus, lag aktual yang
belum terjadi tidak tersedia; butuh evaluasi recursive/direct multi-horizon terpisah.

## Library dan contoh

`sklearn.metrics`, `numpy`: metrik dan bootstrap; `pandas`: subgroup dan residual;
`matplotlib`: calibration; `joblib`: inference model tersimpan.

```python
import pandas as pd
from insurance_lab.workshop import folder

scores = pd.read_csv(folder(7) / "test_predictions.csv")
print(pd.read_csv(folder(7) / "test_metrics.csv").T)
print(scores.groupby("snapshot_date").selected_top10_month.sum())
acq = pd.read_csv(folder(7) / "acquisition_test.csv")
print(acq.loc[acq.residual.abs().nlargest(5).index,
              ["week", "region", "event_name", "new_policies", "prediction", "residual"]])
```

Kode: `day7`, `classifier_metrics`, dan `capacity_selection` pada modul workshop/modeling.

## Output dan latihan

- [test_metrics.csv](outputs/test_metrics.csv), [confusion_matrix.csv](outputs/confusion_matrix.csv).
- [test_predictions.csv](outputs/test_predictions.csv): label tetap disimpan untuk evaluasi historis.
- [calibration.csv](outputs/calibration.csv), [calibration.png](outputs/calibration.png).
- [test_subgroups.csv](outputs/test_subgroups.csv), [customer_bootstrap.csv](outputs/customer_bootstrap.csv).
- [acquisition_test.csv](outputs/acquisition_test.csv), [acquisition_test_metrics.csv](outputs/acquisition_test_metrics.csv).
- [HASIL.md](outputs/HASIL.md): metrik aktual dan keterbatasan.

Tugas: jelaskan satu false positive dan false negative tanpa menyebut model “salah total”.
Tentukan kapasitas kontak dengan alasan biaya; diskusikan tradeoff jika kapasitas 5% atau
20%. Tulis tiga limitation pada model card. Challenge: lihat apakah residual acquisition
terbesar terkonsentrasi pada window event yang belum masuk fitur langsung.

Syarat selesai: murid membaca AP relatif baseline, membedakan threshold dan top10,
serta tidak mengubah model berdasarkan test yang baru dilihat.

Lanjut: [day8 — komunikasi dan keputusan bisnis](../day8-business-insights/README.md).
