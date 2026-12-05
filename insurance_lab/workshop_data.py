"""Independent eight-session simulator; never overwrites the original lab data.

Latent coefficients describe an invented world, not Indonesian consumers.
Features are known at snapshot; labels cover the following monthly interval.
"""
import numpy as np
import pandas as pd

from .data import REGIONS, simulate_acquisition

SEASON_MONTH = {2023: 4, 2024: 4, 2025: 3, 2026: 3}


def event_name(date):
    # Planning windows, not exact religious dates. 2026 is a scenario assumption.
    if date.month == SEASON_MONTH[date.year]:
        return "Ramadan_Lebaran"
    return {7: "Tahun_ajaran_baru", 8: "Kemerdekaan", 12: "Akhir_tahun"}.get(
        date.month, "Reguler")


def generate(customers=4000, seed=26):
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2023-01-01", "2026-09-01", freq="MS")
    n = customers
    entry = np.where(rng.random(n) < .65, 0, rng.integers(1, 32, n))
    initial_tenure = np.where(entry == 0, rng.integers(1, 49, n), 0)
    income_band = rng.choice(["Low", "Mid", "High"], n, p=[.36, .45, .19])
    income = np.select([income_band == "Low", income_band == "Mid"],
                       [3_800_000, 8_500_000], default=19_000_000)
    premium = rng.integers(180, 850, n) * 1000
    age = rng.integers(24, 61, n)
    region = rng.choice(REGIONS, n)
    product = rng.choice(["Kesehatan", "Jiwa", "Kendaraan"], n, p=[.5, .32, .18])
    children = rng.choice([0, 1, 2, 3], n, p=[.28, .38, .25, .09])
    # Family update is recorded BEFORE the snapshot, once per simulated person.
    birth_month = rng.integers(5, 43, n)
    birth_month = np.where(rng.random(n) < .30, birth_month, 999)
    second_birth_at = np.full(n, -999)
    # Persistent randomized allocation, never selected using future outcomes.
    promo_arm = rng.binomial(1, .5, n)
    latent = rng.normal(0, .4, n)
    active = np.ones(n, dtype=bool)
    late_history, claim_history, complaint_history = [], [], []
    rows = []
    for i, date in enumerate(dates):
        eligible = active & (entry <= i)
        newborn = eligible & (birth_month == i) & (entry < i)
        second = newborn & (children == 1)
        children[newborn] += 1
        second_birth_at[second] = i
        second_recent = ((i - second_birth_at) < 3).astype(int)
        observed = np.minimum(np.maximum(i - entry, 0), 12)
        tenure = initial_tenure + np.maximum(i - entry, 0)
        renewal = (12 - tenure % 12) % 12
        school = int(date.month == 7)
        late = rng.binomial(1, .06 + .15 * (income_band == "Low") + .07 * school)
        claims = rng.binomial(1, .05 + .07 * (product == "Kesehatan"), n)
        complaints = rng.binomial(1, .04, n)
        for values in [late, claims, complaints]:
            values[entry >= i] = 0
        late_history.append(late)
        claim_history.append(claims)
        complaint_history.append(complaints)
        late3 = np.sum(late_history[-3:], axis=0)
        claim3 = np.sum(claim_history[-3:], axis=0)
        claim12 = np.sum(claim_history[-12:], axis=0)
        complaints3 = np.sum(complaint_history[-3:], axis=0)
        full_year = observed >= 12
        no_claim12 = full_year & (claim12 == 0)
        lebaran = int(event_name(date) == "Ramadan_Lebaran")
        promo = promo_arm * lebaran
        hike = int(date >= pd.Timestamp("2025-01-01"))
        billed = premium * (1 + .10 * hike)
        contact = rng.integers(1, 180, n)
        sessions = rng.poisson(np.maximum(.3, 4 - .6 * late3))
        stress = .25 + .18 * school
        logit = (-4.9 + .7 * late3 + .6 * complaints3 + .65 * (renewal <= 1)
                 + .45 * (income_band == "Low") + .003 * contact - .1 * sessions
                 + .10 * hike + .8 * second_recent + .65 * no_claim12
                 + .3 * school - .2 * lebaran - .7 * promo + latent)
        churn = rng.binomial(1, 1 / (1 + np.exp(-logit)))
        paid = (rng.random(n) < np.clip(.98 - .08 * late3 + .02 * lebaran, .5, .99)) & (churn == 0)
        frame = pd.DataFrame({
            "customer_id": np.arange(1, n + 1), "snapshot_date": date,
            "feature_as_of": date - pd.Timedelta(days=1),
            "label_end_date": date + pd.offsets.MonthBegin(1),
            "entry_date": [dates[j] for j in entry], "is_inception_cohort": entry > 0,
            "age": age, "region": region, "product": product, "income_band": income_band,
            "income_monthly_idr": income, "tenure_months": tenure,
            "premium_idr": billed.astype(int), "premium_change_pct": .10 * hike,
            "economic_stress_index": stress, "months_to_renewal": renewal,
            "late_payments_3m": late3, "complaints_3m": complaints3, "claims_3m": claim3,
            "claims_12m": claim12, "observed_history_months": observed,
            "children_count": children.copy(), "second_child_recent": second_recent,
            "days_since_contact": contact, "app_sessions_1m": sessions,
            "event_name": event_name(date), "promo_arm": promo_arm,
            "promo_received": promo, "churn_next_month": churn,
            "paid_full_next_month": paid.astype(int),
            "collected_next_month_idr": (billed * paid).astype(int),
        })
        rows.append(frame.loc[eligible].copy())
        active &= ~(eligible & (churn == 1))
    policy = pd.concat(rows, ignore_index=True)
    policy.loc[rng.random(len(policy)) < .01, "app_sessions_1m"] = np.nan
    policy.loc[rng.random(len(policy)) < .005, "region"] = np.nan
    acquisition = simulate_acquisition(seed)
    acquisition["event_name"] = acquisition.week.map(event_name)
    # Event demand is an explicit synthetic assumption, separate from policy cohort.
    extra = acquisition.event_name.map({"Ramadan_Lebaran": 8, "Kemerdekaan": 5}).fillna(0)
    acquisition["new_policies"] += rng.poisson(extra)
    calendar = pd.DataFrame({"snapshot_date": dates, "event_name": [event_name(d) for d in dates]})
    calendar["basis"] = "Window perencanaan simulasi; bukan tanggal hari raya"
    return policy, acquisition, calendar
