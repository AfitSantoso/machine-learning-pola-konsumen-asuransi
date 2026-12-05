# Day 6 — Baseline dan model prediksi

## Tujuan dan agenda (180 menit)

Melatih model churn dan count akuisisi, memilih dengan validation, dan menyimpan
pipeline yang dapat dipakai kembali. Test belum dievaluasi pada tahap ini.

| Menit | Kegiatan |
| --- | --- |
| 0–25 | Baseline dan tujuan prediksi |
| 25–65 | Logistic regression, HGB dan preprocessing |
| 65–85 | Metrik untuk rare churn |
| 85–95 | Istirahat |
| 95–140 | Training, selection dan penyimpanan model |
| 140–165 | Naive lag1 vs Poisson untuk acquisition |
| 165–180 | Review importance dan model card awal |

```bash
python -m insurance_lab.workshop --day 6
```

## Model churn dan alasan pemakaian

**DummyClassifier (prior):** memprediksi prevalensi train yang sama untuk semua orang.
Memberi pembanding minimal. Baseline ikut seleksi; model kompleks tidak dipaksakan
menang. Ranking skor sama dipecahkan dengan customer_id untuk alokasi kapasitas.

**LogisticRegression:** `p(churn) = 1 / (1 + exp(−(β0 + βX)))`.
Regulasi L2 mengendalikan koefisien. Cocok sebagai model awal yang relatif mudah
ditelusuri. Koefisien menunjukkan hubungan prediktif bersyarat pada fitur; bukan efek sebab-akibat.

**HistGradientBoostingClassifier:** menggabungkan pohon secara bertahap untuk
menangkap nonlinearity dan interaksi, misalnya renewal × keterlambatan.
Kedalaman/ukuran daun dibatasi dan regularisasi dipakai untuk mengurangi overfit.
Parameter ditetapkan sebelum test, tanpa pencarian besar agar kelas selesai di laptop.

## Pipeline preprocessing

Numerik: median imputation → standard scaling. Kategori: modus imputation → one-hot
encoding dengan `handle_unknown="ignore"`. Preprocessor di-fit hanya pada train dan
dipakai tanpa fit ulang pada validation/test. HGB tidak membutuhkan scaling, tetapi
jalur preprocessing yang sama memudahkan perbandingan dan pembelajaran.

Histori klaim belum lengkap menghasilkan missing `no_claim_full_year`; median
imputation dipakai bersama fitur panjang histori. Ini pendekatan sederhana, bukan
cara sempurna menangani unknown; challenge lanjutan dapat membandingkan missing indicator.

## Memilih model

Gunakan **average precision (AP) validation** terbesar; jika sama, Brier terkecil.
Untuk prevalensi rendah, accuracy bisa tinggi hanya dengan menebak semua tidak churn.
AP merangkum tradeoff precision–recall pada berbagai threshold. Baseline acak memiliki
AP sekitar prevalensi, tetapi pada holdout gunakan angka baseline aktual.

Threshold tetap diambil dari persentil ke-90 skor validation. Alokasi kontak bulanan
top10% berbeda dari threshold tetap ketika distribusi berubah. Keduanya ditinjau day7.

Permutation importance di validation mengacak satu fitur dan mengukur penurunan AP.
Fitur berkorelasi dapat berbagi importance. Nilai negatif kecil bisa muncul akibat
sampling/noise; importance bukan signifikansi atau bukti motivasi nasabah.

## Model akuisisi

**Naive lag1:** prediksi minggu ini sama dengan actual minggu lalu per wilayah.
**PoissonRegressor:** count nonnegatif dengan log link `E[y|X] = exp(β0 + βX)`.
Poisson teratur cocok untuk pengantar count; overdispersion dan ketergantungan waktu
belum ditangani sebagai inference statistik. Pilih berdasarkan MAE total mingguan
validation; jangan membandingkan MAE terhadap AP karena tugasnya berbeda.

## Library dan praktik

`scikit-learn`: Pipeline, ColumnTransformer, imputers, encoders, models dan metrics.
`joblib`: menyimpan model + metadata. `threadpoolctl`: membatasi thread laptop.
`numpy`, `pandas`, `matplotlib`: penyiapan data, tabel dan importance.

```python
import joblib
from insurance_lab.workshop import folder, read_policy
from insurance_lab.config import split_months

bundle = joblib.load(folder(6) / "churn_model.joblib")
valid = split_months(read_policy(5, "policy_features.csv"))["validation"]
p = bundle["pipeline"].predict_proba(valid[bundle["features"]])[:, 1]
print(bundle["model"], p[:5])
```

Muat file joblib hanya dari sumber tepercaya. Kode model: fungsi `day6` pada
[workshop.py](../insurance_lab/workshop.py); helper preprocessing di
[modeling.py](../insurance_lab/modeling.py).

## Output, latihan dan penilaian

- [validation_metrics.csv](outputs/validation_metrics.csv): pembanding churn.
- [acquisition_validation.csv](outputs/acquisition_validation.csv): pembanding count.
- `outputs/churn_model.joblib` dan `outputs/acquisition_model.joblib`: pipeline tersimpan.
- [validation_importance.csv](outputs/validation_importance.csv), [importance.png](outputs/importance.png).
- [HASIL.md](outputs/HASIL.md): model pemenang aktual; tidak harus selalu HGB.

Latihan: tulis model card awal (tujuan, populasi, fitur, periode train, metrik selection,
threshold dan limitation). Jelaskan mengapa AP tinggi tidak berarti promo efektif.
Syarat selesai: model mengalahkan atau dipilih secara jujur terhadap baseline,
preprocessor fit hanya train, serta model load kembali dapat memberi probabilitas.

Lanjut: [day7 — evaluasi akhir](../day7-evaluation/README.md).
