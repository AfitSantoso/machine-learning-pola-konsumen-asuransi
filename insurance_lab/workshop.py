"""Reproducible, disk-backed stages for the eight-session Indonesian workshop.

Run: python -m insurance_lab.workshop --all
or:  python -m insurance_lab.workshop --day 3
"""
import argparse
import hashlib
import html
import importlib.metadata
import json
import os
import platform
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/insurance_workshop_mpl")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, PoissonRegressor
from sklearn.metrics import average_precision_score, confusion_matrix, mean_absolute_error
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from .config import ROOT, NUMERIC, CATEGORICAL, TARGET, split_months, ACQ_NUMERIC, ACQ_FEATURES
from .data import audit_policy_data, engineer_acquisition_features, engineer_policy_features
from .modeling import capacity_selection, classifier_metrics, preprocess
from .workshop_data import generate

DAYS = ["day1-business-data-understanding", "day2-data-quality",
        "day3-EDA", "day4-event-cohort-analysis", "day5-feature-engineering",
        "day6-modeling", "day7-evaluation", "day8-business-insights"]
EXTRA_NUM = ["children_count", "second_child_recent", "claims_12m",
             "observed_history_months", "no_claim_full_year", "promo_received"]
NUM = NUMERIC + EXTRA_NUM
CAT = CATEGORICAL + ["event_name"]
FEATURES = NUM + CAT
DATE_COLS = ["snapshot_date", "feature_as_of", "label_end_date", "entry_date"]


def folder(day):
    return ROOT / DAYS[day - 1] / "outputs"


def read_policy(day, filename):
    return pd.read_csv(folder(day) / filename, parse_dates=DATE_COLS)


def save_table(frame, path):
    frame.to_csv(path, index=False)


def md_table(frame, limit=20):
    # No optional tabulate dependency. Escape pipes and newlines for valid Markdown.
    data = frame.head(limit).copy()
    def cell(v):
        if isinstance(v, (float, np.floating)):
            return f"{v:.4f}"
        return str(v).replace("|", "/").replace("\n", " ")
    rows = ["| " + " | ".join(map(str, data.columns)) + " |",
            "| " + " | ".join(["---"] * len(data.columns)) + " |"]
    rows += ["| " + " | ".join(cell(v) for v in row) + " |" for row in data.itertuples(index=False, name=None)]
    return "\n".join(rows)


def note(day, text):
    (folder(day) / "HASIL.md").write_text(
        f"# Hasil pertemuan {day}\n\nSemua angka berikut berasal dari data sintetis hasil eksekusi.\n\n{text}\n",
        encoding="utf-8")


def chart(series, path, title, ylabel):
    fig, ax = plt.subplots(figsize=(10, 4.8))
    series.plot.bar(ax=ax, color="#087e8b")
    ax.set(title=title + " — SINTETIS", ylabel=ylabel, xlabel="")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def day1(customers, seed):
    policy, acq, calendar = generate(customers, seed)
    save_table(policy, folder(1) / "policy_raw.csv")
    save_table(acq, folder(1) / "acquisition_raw.csv")
    save_table(calendar, folder(1) / "event_calendar.csv")
    schema = pd.DataFrame({"column": policy.columns, "dtype": policy.dtypes.astype(str).values,
                           "missing": policy.isna().sum().values})
    save_table(schema, folder(1) / "policy_schema.csv")
    manifest = {"seed": seed, "customers": customers, "synthetic": True,
                "python": platform.python_version(),
                "packages": {p: importlib.metadata.version(p) for p in
                             ["numpy", "pandas", "scikit-learn", "matplotlib", "joblib"]}}
    (folder(1) / "manifest.json").write_text(json.dumps(manifest, indent=2))
    note(1, f"{len(policy):,} snapshot polis, {policy.customer_id.nunique():,} nasabah; "
         f"{len(acq):,} region-minggu akuisisi. Seed {seed}.\n\n"
         "Unit analisis berbeda: jangan join tabel ini pada baris individu. "
         "Polis aktif belum tentu membayar penuh. `paid_full_next_month` adalah label pembayaran "
         "terpisah dari churn.\n\n" + md_table(schema, 40))


def day2():
    raw = read_policy(1, "policy_raw.csv")
    audit = audit_policy_data(raw)
    assert (raw.collected_next_month_idr == raw.premium_idr * raw.paid_full_next_month).all()
    assert not ((raw[TARGET] == 1) & (raw.paid_full_next_month == 1)).any()
    quality = pd.DataFrame({"column": raw.columns, "missing_count": raw.isna().sum().values,
                            "missing_pct": raw.isna().mean().values * 100})
    save_table(quality, folder(2) / "quality.csv")
    # Missing numeric/category values are deliberately retained for train-only imputers.
    cleaned = raw.sort_values(["customer_id", "snapshot_date"]).reset_index(drop=True)
    save_table(cleaned, folder(2) / "policy_clean.csv")
    (folder(2) / "audit.json").write_text(json.dumps(audit, indent=2))
    chart(quality.set_index("column").missing_pct.loc[lambda s: s > 0],
          folder(2) / "missingness.png", "Missing values yang dipertahankan", "% baris")
    note(2, f"Audit lolos: {audit['duplicate_keys']} duplikasi; tidak ada snapshot setelah churn.\n\n"
         "Tidak membuang nasabah yang memiliki missing value. Imputasi dipelajari di train "
         "pada day6. Baris terminal tetap dipertahankan sebagai outcome penting.\n\n"
         + md_table(quality.loc[quality.missing_count > 0]) + "\n\n![Missingness](missingness.png)")


def monthly_summary(df):
    return df.groupby("snapshot_date").agg(
        active_policies=(TARGET, "size"), churned=(TARGET, "sum"),
        churn_rate=(TARGET, "mean"), paid_rate=("paid_full_next_month", "mean"),
        collected_idr=("collected_next_month_idr", "sum")).reset_index()


def day3():
    df = read_policy(2, "policy_clean.csv")
    monthly = monthly_summary(df)
    save_table(monthly, folder(3) / "monthly_kpi.csv")
    grouped = df.groupby(["event_name", "income_band"]).agg(
        exposures=(TARGET, "size"), churn_rate=(TARGET, "mean"),
        paid_rate=("paid_full_next_month", "mean")).reset_index()
    save_table(grouped, folder(3) / "event_income.csv")
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.plot(monthly.snapshot_date, monthly.churn_rate * 100, label="Churn %")
    ax.plot(monthly.snapshot_date, (1 - monthly.paid_rate) * 100, label="Tidak bayar penuh %")
    ax.axvline(pd.Timestamp("2025-01-01"), color="tomato", linestyle="--", label="Premi +10%")
    ax.set(title="Tren portofolio — SINTETIS", ylabel="% snapshot aktif")
    ax.legend()
    fig.tight_layout()
    fig.savefig(folder(3) / "portfolio_trend.png", dpi=140)
    plt.close(fig)
    note(3, "Denominator churn adalah polis aktif di awal setiap bulan. Jumlah baris "
         "bukan jumlah nasabah unik. Penurunan koleksi bisa berasal dari jumlah polis atau "
         "pembayaran, sehingga selalu lihat keduanya.\n\n" + md_table(monthly.tail(12)) +
         "\n\n![Tren](portfolio_trend.png)")


def segment_table(df, col):
    result = df.groupby(col, dropna=False).agg(
        exposures=(TARGET, "size"), unique_customers=("customer_id", "nunique"),
        churned=(TARGET, "sum"), churn_rate=(TARGET, "mean"),
        paid_rate=("paid_full_next_month", "mean")).reset_index()
    result.insert(0, "dimension", col)
    return result.rename(columns={col: "segment"})


def promo_experiment(df):
    # First eligible Ramadan/Lebaran per person: no survivor conditioning after treatment.
    first = df.loc[df.event_name == "Ramadan_Lebaran"].sort_values("snapshot_date").drop_duplicates("customer_id")
    groups = first.groupby("promo_arm")[TARGET].agg(["size", "sum", "mean"])
    control, treated = groups.loc[0], groups.loc[1]
    diff = treated["mean"] - control["mean"]
    se = np.sqrt(sum(g["mean"] * (1 - g["mean"]) / g["size"] for g in [control, treated]))
    return first, pd.DataFrame([{
        "control_n": int(control["size"]), "treated_n": int(treated["size"]),
        "control_churn": control["mean"], "treated_churn": treated["mean"],
        "risk_difference": diff, "ci95_low": diff - 1.96 * se, "ci95_high": diff + 1.96 * se,
        "method": "First exposure per randomized customer; Wald normal CI"}])


def day4():
    df = read_policy(2, "policy_clean.csv")
    df["premium_period"] = np.where(df.premium_change_pct > 0, "Setelah +10%", "Sebelum")
    segments = [segment_table(df, col) for col in ["event_name", "premium_period", "second_child_recent"]]
    full = df.loc[df.observed_history_months >= 12].copy()
    full["no_claim_full_year"] = (full.claims_12m == 0).astype(int)
    segments.append(segment_table(full, "no_claim_full_year"))
    combined = pd.concat(segments, ignore_index=True)
    save_table(combined, folder(4) / "segments.csv")
    first, experiment = promo_experiment(df)
    save_table(first[["customer_id", "snapshot_date", "promo_arm", TARGET]], folder(4) / "first_promo_exposure.csv")
    save_table(experiment, folder(4) / "promo_experiment.csv")
    # Inception-only survival, administrative censoring: no treating missing future as zero.
    inc = df.loc[df.is_inception_cohort].copy()
    inc["cohort"] = inc.entry_date.dt.to_period("Q").astype(str)
    cohort = inc.groupby(["cohort", "tenure_months"])[TARGET].agg(["size", "sum"]).reset_index()
    cohort["survival_after_month"] = (1 - cohort["sum"] / cohort["size"]).groupby(cohort.cohort).cumprod()
    save_table(cohort, folder(4) / "inception_survival.csv")
    chart(df.groupby("event_name")[TARGET].mean() * 100, folder(4) / "event_churn.png",
          "Churn menurut window event (deskriptif)", "% snapshot")
    e = experiment.iloc[0]
    note(4, md_table(combined) + "\n\n## Eksperimen promo sintetis\n\n" + md_table(experiment) +
         f"\n\nSelisih treatment − control: **{e.risk_difference * 100:.2f} poin persentase**, "
         f"95% CI [{e.ci95_low * 100:.2f}, {e.ci95_high * 100:.2f}]. "
         "Interval normal ini bersifat ilustratif; untuk kejadian langka gunakan interval lebih robust. "
         "Randomisasi mendukung estimasi ITT promo pada paparan pertama dalam simulator, "
         "bukan efek Lebaran atau premi. Perbandingan segmen lain bersifat deskriptif, "
         "berulang per nasabah, tanpa interval independen per baris.\n\n![Event](event_churn.png)")


def day5():
    df = engineer_policy_features(read_policy(2, "policy_clean.csv"))
    # Unknown history is NOT evidence of a year without a claim.
    df["no_claim_full_year"] = np.where(df.observed_history_months >= 12,
                                       (df.claims_12m == 0).astype(float), np.nan)
    save_table(df, folder(5) / "policy_features.csv")
    acq = pd.read_csv(folder(1) / "acquisition_raw.csv", parse_dates=["week"])
    af = engineer_acquisition_features(acq)
    save_table(af, folder(5) / "acquisition_features.csv")
    splits = split_months(df)
    split_info = []
    for name, frame in splits.items():
        split_info.append({"split": name, "rows": len(frame), "customers": frame.customer_id.nunique(),
                           "start": frame.snapshot_date.min(), "end": frame.snapshot_date.max(),
                           "last_label_end": frame.label_end_date.max()})
    assert splits["train"].label_end_date.max() < splits["validation"].snapshot_date.min()
    assert splits["validation"].label_end_date.max() < splits["test"].snapshot_date.min()
    info = pd.DataFrame(split_info)
    save_table(info, folder(5) / "temporal_split.csv")
    contract = {"numeric": NUM, "categorical": CAT, "target": TARGET,
                "forbidden": ["customer_id", "label_end_date", "paid_full_next_month",
                              "collected_next_month_idr", TARGET], "acquisition_features": ACQ_FEATURES}
    assert not set(FEATURES) & set(contract["forbidden"])
    (folder(5) / "feature_contract.json").write_text(json.dumps(contract, indent=2))
    note(5, md_table(info) + "\n\nEmbargo Juli 2025 dan Januari 2026 agar label matang. "
         "Nasabah dapat muncul pada beberapa split karena tujuannya memprediksi bulan berikutnya "
         "untuk portofolio aktif, bukan mengukur generalisasi ke nasabah baru. "
         "`no_claim_full_year` kosong jika observasi <12 bulan; pipeline mengimputasi bersama "
         "fitur panjang histori. Fitur akuisisi memakai shift per region, bukan rolling lintas wilayah.")


def day6(seed):
    df = read_policy(5, "policy_features.csv")
    splits = split_months(df)
    train, valid = splits["train"], splits["validation"]
    candidates = {"prevalence_baseline": DummyClassifier(strategy="prior"),
                  "logistic_regression": LogisticRegression(max_iter=600, random_state=seed),
                  "hist_gradient_boosting": HistGradientBoostingClassifier(
                      max_iter=110, max_leaf_nodes=12, min_samples_leaf=50,
                      l2_regularization=8, early_stopping=False, random_state=seed)}
    metrics, fitted = [], {}
    for name, estimator in candidates.items():
        model = Pipeline([("preprocess", preprocess(NUM, CAT)), ("model", estimator)])
        model.fit(train[FEATURES], train[TARGET])
        scored = valid[["customer_id", "snapshot_date", TARGET]].copy()
        scored["score"] = model.predict_proba(valid[FEATURES])[:, 1]
        metrics.append({"model": name, **classifier_metrics(scored)})
        fitted[name] = model
    metrics = pd.DataFrame(metrics)
    # Baseline is a valid winner; do not force complexity if it loses.
    winner = metrics.sort_values(["average_precision", "brier"], ascending=[False, True]).iloc[0].model
    chosen = fitted[winner]
    threshold = float(np.quantile(chosen.predict_proba(valid[FEATURES])[:, 1], .90))
    joblib.dump({"pipeline": chosen, "features": FEATURES, "model": winner,
                 "threshold": threshold, "seed": seed, "synthetic": True}, folder(6) / "churn_model.joblib")
    save_table(metrics, folder(6) / "validation_metrics.csv")
    sample = valid.sample(min(3000, len(valid)), random_state=seed)
    importance = permutation_importance(chosen, sample[FEATURES], sample[TARGET],
                                       scoring="average_precision", n_repeats=3, random_state=seed)
    imp = pd.DataFrame({"feature": FEATURES, "AP_drop": importance.importances_mean,
                        "repeat_std": importance.importances_std}).sort_values("AP_drop", ascending=False)
    save_table(imp, folder(6) / "validation_importance.csv")
    chart(imp.head(10).set_index("feature").AP_drop, folder(6) / "importance.png",
          "Permutation importance validation", "Penurunan AP")
    acq = pd.read_csv(folder(5) / "acquisition_features.csv", parse_dates=["week"])
    atrain = acq.loc[acq.week < "2025-07-01"]
    aval = acq.loc[(acq.week >= "2025-08-01") & (acq.week < "2026-01-01")]
    poisson = Pipeline([("preprocess", preprocess(ACQ_NUMERIC, ["region"])),
                        ("model", PoissonRegressor(alpha=.2, max_iter=500))])
    poisson.fit(atrain[ACQ_FEATURES], atrain.new_policies)
    am = []
    for name, pred in [("lag1_naive", aval.new_policies_lag1),
                       ("poisson_regression", poisson.predict(aval[ACQ_FEATURES]))]:
        temp = aval[["week", "new_policies"]].assign(prediction=np.asarray(pred)).groupby("week").sum()
        am.append({"model": name, "weekly_mae": mean_absolute_error(temp.new_policies, temp.prediction)})
    am = pd.DataFrame(am)
    awinner = am.sort_values("weekly_mae").iloc[0].model
    joblib.dump({"pipeline": poisson, "model": awinner, "features": ACQ_FEATURES}, folder(6) / "acquisition_model.joblib")
    save_table(am, folder(6) / "acquisition_validation.csv")
    note(6, f"Model churn terpilih: **{winner}**; threshold validation {threshold:.4f}. "
         "Test belum dievaluasi pada tahap ini.\n\n" + md_table(metrics) +
         "\n\nAkuisisi: " + md_table(am) + "\n\n![Importance](importance.png)\n\n"
         "Importance mengukur kontribusi prediksi, bukan alasan kausal nasabah. "
         "Baseline ikut seleksi; model kompleks tidak otomatis lebih baik.")


def day7():
    df = read_policy(5, "policy_features.csv")
    test = split_months(df)["test"]
    bundle = joblib.load(folder(6) / "churn_model.joblib")
    pred = test.copy()
    pred["score"] = bundle["pipeline"].predict_proba(pred[bundle["features"]])[:, 1]
    pred["selected_top10_month"] = capacity_selection(pred)
    save_table(pred, folder(7) / "test_predictions.csv")
    metrics = pd.DataFrame([{"model": bundle["model"], **classifier_metrics(pred)}])
    save_table(metrics, folder(7) / "test_metrics.csv")
    cm = confusion_matrix(pred[TARGET], pred.score >= bundle["threshold"], labels=[0, 1])
    save_table(pd.DataFrame({"actual": [0, 1], "predicted_0": cm[:, 0], "predicted_1": cm[:, 1]}),
               folder(7) / "confusion_matrix.csv")
    pred["score_band"] = pd.cut(pred.score, [0, .01, .025, .05, .1, .2, 1], include_lowest=True)
    calibration = pred.groupby("score_band", observed=True).agg(
        n=(TARGET, "size"), predicted=("score", "mean"), observed=(TARGET, "mean")).reset_index()
    save_table(calibration, folder(7) / "calibration.csv")
    chart(calibration.set_index("score_band")[["predicted", "observed"]],
          folder(7) / "calibration.png", "Probabilitas prediksi vs aktual", "Proporsi")
    subgroups = pd.concat([segment_table(pred, c) for c in ["region", "income_band", "event_name"]], ignore_index=True)
    save_table(subgroups, folder(7) / "test_subgroups.csv")
    # Customer bootstrap accounts for repeated individuals, conditional on fixed model.
    rng = np.random.default_rng(bundle["seed"])
    codes, ids = pd.factorize(pred.customer_id)
    bootstrap = []
    for _ in range(100):
        weights = rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)))[codes]
        bootstrap.append(average_precision_score(pred[TARGET], pred.score, sample_weight=weights))
    interval = np.quantile(bootstrap, [.025, .975])
    save_table(pd.DataFrame([{"metric": "AP", "lower95": interval[0], "upper95": interval[1],
                             "repeats": 100}]), folder(7) / "customer_bootstrap.csv")
    acq = pd.read_csv(folder(5) / "acquisition_features.csv", parse_dates=["week"])
    acq = acq.loc[acq.week >= "2026-02-01"].copy()
    ab = joblib.load(folder(6) / "acquisition_model.joblib")
    acq["prediction"] = (acq.new_policies_lag1 if ab["model"] == "lag1_naive"
                         else ab["pipeline"].predict(acq[ACQ_FEATURES]))
    acq["residual"] = acq.new_policies - acq.prediction
    save_table(acq, folder(7) / "acquisition_test.csv")
    totals = acq.groupby("week")[["new_policies", "prediction"]].sum()
    am = pd.DataFrame([{"model": ab["model"], "weekly_mae": mean_absolute_error(totals.new_policies, totals.prediction),
                        "wape": (totals.new_policies - totals.prediction).abs().sum() / totals.new_policies.sum()}])
    save_table(am, folder(7) / "acquisition_test_metrics.csv")
    note(7, md_table(metrics) + f"\n\nAP bootstrap customer 95% [{interval[0]:.4f}, {interval[1]:.4f}]. "
         "Interval tidak menangkap seluruh shock kalender bersama atau ketidakpastian training.\n\n"
         + md_table(am) + "\n\nEvaluasi akuisisi adalah satu minggu ke depan, dengan actual lag minggu "
         "sebelumnya tersedia; bukan forecast seluruh horizon sekaligus. "
         "Top10 dialokasikan per bulan; confusion matrix memakai threshold validation tetap. "
         "Jangan tuning kembali menggunakan test.\n\n![Calibration](calibration.png)")


def day8():
    pred = pd.read_csv(folder(7) / "test_predictions.csv", parse_dates=["snapshot_date"])
    metrics = pd.read_csv(folder(7) / "test_metrics.csv").iloc[0]
    segments = pd.read_csv(folder(4) / "segments.csv")
    experiment = pd.read_csv(folder(4) / "promo_experiment.csv").iloc[0]
    monthly = pd.read_csv(folder(3) / "monthly_kpi.csv")
    acq = pd.read_csv(folder(7) / "acquisition_test_metrics.csv").iloc[0]
    last = pred.loc[pred.snapshot_date == pred.snapshot_date.max()].copy()
    last["selected"] = capacity_selection(last)
    last["suggested_review"] = np.select(
        [last.complaints_3m > 0, last.second_child_recent == 1, last.late_payments_3m > 0,
         last.no_claim_full_year == 1],
        ["Tinjau keluhan", "Review kebutuhan keluarga", "Bantuan pembayaran", "Edukasi manfaat proteksi"],
        default="Review kebutuhan saat renewal")
    last["assumed_annual_margin_idr"] = last.premium_idr * 12 * .20
    scenarios = []
    for rescue in [.05, .10, .20, .30]:
        selected = last.loc[last.selected]
        net = selected.score * rescue * selected.assumed_annual_margin_idr - 15_000
        scenarios.append({"assumed_rescue_fraction": rescue, "contacts": len(selected),
                          "hypothetical_net_idr": net.sum()})
    save_table(pd.DataFrame(scenarios), folder(8) / "business_scenarios.csv")
    # No labels or actual future collections are exposed to the operational action list.
    action = last.loc[last.selected, ["customer_id", "snapshot_date", "score", "suggested_review",
                                     "premium_idr", "assumed_annual_margin_idr"]].sort_values("score", ascending=False)
    save_table(action, folder(8) / "action_list.csv")
    chart(pd.DataFrame(scenarios).set_index("assumed_rescue_fraction").hypothetical_net_idr,
          folder(8) / "business_scenarios.png", "Sensitivitas nilai intervensi (asumsi)", "IDR")
    def pair(dimension):
        return segments.loc[segments.dimension == dimension]
    event = pair("event_name")
    child = pair("second_child_recent")
    claims = pair("no_claim_full_year")
    premium = pair("premium_period")
    conclusions = []
    for table, label, positive, negative in [
        (child, "Perubahan menjadi anak kedua dalam 3 bulan", "1", "0"),
        (claims, "Tidak ada klaim selama 12 bulan observasi penuh", "1", "0")]:
        rates = table.set_index(table.segment.astype(str)).churn_rate
        delta = rates.loc[positive] - rates.loc[negative]
        conclusions.append(f"- {label}: selisih churn **{delta * 100:+.2f} poin persentase** "
                           "dibanding kelompok pembanding; asosiasi pada simulator, bukan bukti penyebab.")
    p = premium.set_index("segment").churn_rate
    ci = "mencakup nol" if experiment.ci95_low <= 0 <= experiment.ci95_high else "tidak mencakup nol"
    text = (
        "# Memo bisnis — portofolio asuransi sintetis\n\n"
        "## Keputusan yang disarankan\n\n"
        "Lakukan pilot retensi terukur: review kebutuhan keluarga, bantuan pembayaran, "
        "dan edukasi manfaat proteksi sesuai konteks nasabah. Uji secara acak sebelum memperluas "
        "promo; jangan menaikkan/menurunkan premi otomatis berdasarkan model ini.\n\n"
        "## Bukti perilaku dari data\n\n" + "\n".join(conclusions) +
        f"\n- Premi +10%: churn sebelum {p.loc['Sebelum']:.2%}, sesudah {p.loc['Setelah +10%']:.2%}. "
        "Perubahan komposisi, waktu dan survival bercampur dengan perubahan harga; belum mengisolasi efek premi.\n"
        f"- Promo Ramadan/Lebaran: ITT paparan pertama {experiment.risk_difference * 100:+.2f} poin persentase; "
        f"95% CI [{experiment.ci95_low * 100:.2f}, {experiment.ci95_high * 100:.2f}] ({ci}). "
        "Ini efek penugasan promo dalam dunia sintetis, bukan efek hari raya.\n\n"
        "## Event dan pembayaran\n\n" + md_table(event) +
        "\n\n`paid_rate` benar-benar memakai label bayar penuh, bukan 1 − churn. "
        "Tidak ada klaim tidak membuktikan nasabah merasa tidak membutuhkan proteksi; "
        "uji persepsi lewat survei/wawancara. Variabel keluarga harus tervalidasi dan dibatasi penggunaannya "
        "pada layanan yang relevan, bukan dasar perlakuan harga yang merugikan.\n\n"
        "## Kemampuan model dan kapasitas tim\n\n"
        f"Model {metrics['model']}: AP test {metrics.average_precision:.4f}, "
        f"baseline prevalensi {metrics.prevalence:.4f}, lift top10 bulanan {metrics.lift_at_10pct:.2f}×. "
        f"Action list snapshot {last.snapshot_date.max():%Y-%m}: {len(action)} dari {len(last)} polis aktif, "
        "dipilih sesuai kapasitas 10% (pembulatan ke atas). Ini replay historis, bukan scoring nasabah nyata hari ini. "
        f"Akuisisi: {acq['model']}, MAE total mingguan {acq.weekly_mae:.2f} polis, WAPE {acq.wape:.2%}.\n\n"
        "## Nilai bisnis: skenario, belum keuntungan aktual\n\n" + md_table(pd.DataFrame(scenarios)) +
        "\n\nAsumsi: margin premi tahunan 20%, biaya kontak Rp15.000, probabilitas penyelamatan "
        "bersyarat 5–30% untuk calon churn. Rumus = score × rescue × margin − biaya. "
        "Churn model bukan uplift model. Nilai ini belum memasukkan biaya promo, klaim, "
        "kanibalisasi, diskonto atau nilai waktu; gunakan untuk diskusi sensitivitas.\n\n"
        "## Rancangan validasi bisnis berikutnya\n\n"
        "Acak nasabah eligible ke layanan biasa dan intervensi pada customer, stratifikasi risiko dan region. "
        "Tentukan ukuran sampel berdasarkan baseline, minimum effect dan power sebelum pilot. "
        "Primary KPI: pembayaran penuh 30 hari; secondary: churn 90 hari dan net margin setelah biaya. "
        "Pantau keluhan, opt-out dan dampak antarsegmen. Tetapkan aturan berhenti dan jadwal review. "
        "Untuk harga, butuh variasi perlakuan/control yang sah; before-after serentak tidak cukup.\n\n"
        "## Batas interpretasi\n\n"
        "Semua pola dihasilkan simulator yang koefisiennya sengaja ditetapkan. Tidak ada bukti "
        "perilaku populasi Indonesia. Angka segmen menghitung snapshot berulang dan rentan survivor bias. "
        "Dua tabel raw adalah populasi latihan terpisah, sehingga akuisisi tidak direkonsiliasi dengan jumlah entry polis. "
        "Data eksternal produksi membutuhkan izin, definisi bisnis dan audit waktu ketersediaan.\n")
    (folder(8) / "BUSINESS_MEMO.md").write_text(text, encoding="utf-8")
    def html_table(df):
        return df.to_html(index=False, float_format=lambda x: f"{x:,.4f}", border=0)
    page = f"""<!doctype html><html lang="id"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Insurance Business Review</title>
<style>body{{font:16px system-ui;background:#f1f5f9;color:#122c3b;margin:0}}main{{max-width:1140px;margin:auto;padding:32px}}
header,section{{background:white;border-radius:16px;padding:24px;margin:18px 0;overflow:auto}}
h1,h2{{color:#076b77}}.tag{{color:#9b3425;font-weight:bold}}table{{border-collapse:collapse;width:100%;font-size:14px}}
td,th{{padding:10px;text-align:left;border-bottom:1px solid #ddd}}img{{width:100%;max-width:1000px}}a{{color:#076b77}}</style>
<main><header><p class="tag">SIMULASI • BUKAN DATA NASABAH NYATA</p><h1>Insurance Business Review</h1>
<p>AP {metrics.average_precision:.3f} | Lift top10 {metrics.lift_at_10pct:.2f}× | Prioritas {len(action)} polis</p>
<p>Pilot retensi berdasarkan kebutuhan dan evaluasi dengan kelompok kontrol.</p>
<a href="BUSINESS_MEMO.md">Memo lengkap</a> · <a href="action_list.csv">Action list CSV</a></header>
<section><h2>Tren churn dan pembayaran</h2><img src="../../{DAYS[2]}/outputs/portfolio_trend.png" alt="Tren churn dan tidak bayar penuh">
{html_table(monthly.tail(6))}</section><section><h2>Event dan pembayaran</h2>{html_table(event)}
<p>Perbandingan event bersifat deskriptif. Retention dan pembayaran memiliki definisi berbeda.</p></section>
<section><h2>Eksperimen promo sintetis</h2><p>Selisih churn {experiment.risk_difference * 100:+.2f} pp;
95% CI [{experiment.ci95_low * 100:.2f}, {experiment.ci95_high * 100:.2f}]. {html.escape(ci)}.</p>
<p>Randomisasi pada nasabah; hanya paparan Lebaran pertama. Tidak mengukur efek kausal Lebaran.</p></section>
<section><h2>Keluarga dan histori klaim</h2>{html_table(child)}{html_table(claims)}
<p>Asosiasi sintetis. Alasan psikologis memerlukan survei.</p></section>
<section><h2>Skenario bisnis</h2><img src="business_scenarios.png" alt="Sensitivitas nilai bersih hipotetis">
<p>Margin 20%, biaya kontak Rp15.000; efek penyelamatan adalah asumsi. Bukan ROI aktual.</p></section>
<section><h2>Daftar review historis</h2>{html_table(action.head(15))}<p>Tanpa label masa depan dalam action list.</p></section></main></html>"""
    (folder(8) / "dashboard.html").write_text(page, encoding="utf-8")
    note(8, "Buka [dashboard offline](dashboard.html), [memo keputusan](BUSINESS_MEMO.md), "
         "[daftar prioritas](action_list.csv), dan [skenario biaya-manfaat](business_scenarios.csv). "
         "Angka dihasilkan dari output day1–day7, bukan ditulis manual.\n\n![Skenario](business_scenarios.png)")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_previous(day):
    """Reject mixed runs, e.g. new day1 data with old day6 models."""
    for prior in range(1, day):
        stamp = folder(prior) / "stage.json"
        if not stamp.exists():
            raise ValueError(f"Jalankan day{prior} dahulu; checkpoint belum tersedia.")
        state = json.loads(stamp.read_text())
        for relative, expected in state["files"].items():
            path = ROOT / relative
            if not path.exists() or digest(path) != expected:
                raise ValueError(f"Output day{prior} berubah/hilang: {relative}. Jalankan ulang mulai day{prior}.")
        if prior > 1 and state["previous_stage"] != digest(folder(prior - 1) / "stage.json"):
            raise ValueError(f"Output day{prior} berasal dari run lama. Jalankan ulang mulai day{prior}.")


def checkpoint(day):
    files = {str(p.relative_to(ROOT)): digest(p) for p in sorted(folder(day).glob("*"))
             if p.is_file() and p.name not in {"stage.json", "checksums.json"}}
    state = {"day": day, "files": files,
             "previous_stage": digest(folder(day - 1) / "stage.json") if day > 1 else None}
    (folder(day) / "stage.json").write_text(json.dumps(state, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--day", type=int, choices=range(1, 9))
    group.add_argument("--all", action="store_true")
    parser.add_argument("--customers", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=26)
    args = parser.parse_args()
    if args.customers < 1000:
        parser.error("Gunakan minimal 1000 nasabah untuk latihan evaluasi.")
    for day in range(1, 9):
        folder(day).mkdir(parents=True, exist_ok=True)
    stages = {1: lambda: day1(args.customers, args.seed), 2: day2, 3: day3, 4: day4,
              5: day5, 6: lambda: day6(json.loads((folder(1) / "manifest.json").read_text())["seed"]),
              7: day7, 8: day8}
    required = {2: (1, "policy_raw.csv"), 3: (2, "policy_clean.csv"),
                4: (2, "policy_clean.csv"), 5: (4, "segments.csv"),
                6: (5, "policy_features.csv"), 7: (6, "churn_model.joblib"),
                8: (7, "test_metrics.csv")}
    with threadpool_limits(limits=2):
        for day in (range(1, 9) if args.all else [args.day]):
            if day in required:
                prior, filename = required[day]
                if not (folder(prior) / filename).exists():
                    parser.error(f"Output day{prior} belum ada. Jalankan day1–day{day-1} berurutan.")
            try:
                verify_previous(day)
            except ValueError as error:
                parser.error(str(error))
            print(f"Day {day}: {DAYS[day-1]}", flush=True)
            stages[day]()
            checkpoint(day)
    # Record checksums across the delivered curriculum to detect accidental stale edits.
    files = [p for day in range(1, 9) for p in folder(day).glob("*") if p.is_file() and p.name != "checksums.json"]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (folder(8) / "checksums.json").write_text(json.dumps(hashes, indent=2))


if __name__ == "__main__":
    main()
