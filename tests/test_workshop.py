"""Workshop semantics: time, incomplete history, experiment units and serving output."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd

from insurance_lab.config import TARGET, split_months
from insurance_lab.data import audit_policy_data, engineer_acquisition_features
from insurance_lab.workshop import (DAYS, FEATURES, ROOT, folder, promo_experiment,
                                    read_policy, verify_previous)
from insurance_lab.workshop_data import generate


class WorkshopDataContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy, cls.acq, cls.calendar = generate(1200, 26)

    def test_reproducibility_and_terminal_outcomes(self):
        pd.testing.assert_frame_equal(self.policy, generate(1200, 26)[0])
        audit_policy_data(self.policy)
        self.assertFalse(((self.policy[TARGET] == 1) & (self.policy.paid_full_next_month == 1)).any())
        np.testing.assert_array_equal(self.policy.collected_next_month_idr,
                                      self.policy.premium_idr * self.policy.paid_full_next_month)
        # Unpaid-but-retained exists: payment rate is not retention rate.
        self.assertTrue(((self.policy[TARGET] == 0) & (self.policy.paid_full_next_month == 0)).any())

    def test_history_and_family_are_known_before_labels(self):
        first = self.policy.groupby("customer_id").head(1)
        self.assertTrue((first.claims_12m == 0).all())
        self.assertTrue((first.observed_history_months == 0).all())
        self.assertTrue((self.policy.claims_12m <= self.policy.observed_history_months).all())
        self.assertTrue((self.policy.loc[self.policy.second_child_recent == 1, "children_count"] == 2).all())

    def test_randomization_and_first_exposure(self):
        self.assertTrue((self.policy.groupby("customer_id").promo_arm.nunique() == 1).all())
        expected = self.policy.promo_arm * (self.policy.event_name == "Ramadan_Lebaran")
        np.testing.assert_array_equal(expected, self.policy.promo_received)
        first, result = promo_experiment(self.policy)
        self.assertTrue(first.customer_id.is_unique)
        self.assertEqual(int(result.control_n.iloc[0] + result.treated_n.iloc[0]), len(first))
        expected_first = self.policy.loc[self.policy.event_name == "Ramadan_Lebaran"].groupby("customer_id").snapshot_date.min()
        pd.testing.assert_series_equal(first.set_index("customer_id").snapshot_date.sort_index(), expected_first.sort_index())

    def test_actual_current_acquisition_cannot_change_own_features(self):
        old = engineer_acquisition_features(self.acq)
        changed = self.acq.copy()
        changed.loc[changed.week == changed.week.max(), "new_policies"] += 5000
        new = engineer_acquisition_features(changed)
        columns = [c for c in old if "lag" in c]
        pd.testing.assert_frame_equal(old[columns], new[columns])

    def test_feature_allowlist_excludes_future_cash_and_labels(self):
        forbidden = {TARGET, "paid_full_next_month", "collected_next_month_idr", "label_end_date", "customer_id"}
        self.assertFalse(set(FEATURES) & forbidden)

    def test_checkpoint_rejects_changed_and_mixed_generations(self):
        from insurance_lab.workshop import checkpoint
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def temporary_folder(day):
                path = root / f"day{day}"
                path.mkdir(exist_ok=True)
                return path
            with patch("insurance_lab.workshop.ROOT", root), patch("insurance_lab.workshop.folder", temporary_folder):
                source = temporary_folder(1) / "raw.csv"
                source.write_text("generation1")
                checkpoint(1)
                (temporary_folder(2) / "clean.csv").write_text("clean1")
                checkpoint(2)
                verify_previous(3)
                source.write_text("generation2")
                with self.assertRaisesRegex(ValueError, "berubah/hilang"):
                    verify_previous(3)
                checkpoint(1)
                with self.assertRaisesRegex(ValueError, "run lama"):
                    verify_previous(3)


class WorkshopArtifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (folder(8) / "stage.json").exists():
            raise unittest.SkipTest("Run python -m insurance_lab.workshop --all first")

    def test_checkpoints_and_all_outputs(self):
        verify_previous(9)
        for day in range(1, 9):
            self.assertTrue((ROOT / DAYS[day-1] / "README.md").exists())
            self.assertTrue((folder(day) / "HASIL.md").exists())

    def test_unknown_history_not_treated_as_no_claim_year(self):
        df = read_policy(5, "policy_features.csv")
        self.assertTrue(df.loc[df.observed_history_months < 12, "no_claim_full_year"].isna().all())
        full = df.loc[df.observed_history_months >= 12]
        np.testing.assert_array_equal(full.no_claim_full_year, (full.claims_12m == 0).astype(float))

    def test_saved_model_predictions_and_train_only_preprocessing(self):
        df = read_policy(5, "policy_features.csv")
        bundle = joblib.load(folder(6) / "churn_model.joblib")
        parts = split_months(df)
        actual = bundle["pipeline"].predict_proba(parts["test"][bundle["features"]])[:, 1]
        saved = pd.read_csv(folder(7) / "test_predictions.csv")
        np.testing.assert_allclose(actual, saved.score, rtol=1e-10, atol=1e-12)
        imputer = bundle["pipeline"].named_steps["preprocess"].named_transformers_["numeric"].named_steps["impute"]
        from insurance_lab.workshop import NUM
        np.testing.assert_allclose(imputer.statistics_, parts["train"][NUM].median().values)
        scores = pd.read_csv(folder(6) / "validation_metrics.csv")
        winner = scores.sort_values(["average_precision", "brier"], ascending=[False, True]).iloc[0].model
        self.assertEqual(bundle["model"], winner)

    def test_action_list_has_no_future_outcomes_and_respects_capacity(self):
        actions = pd.read_csv(folder(8) / "action_list.csv")
        self.assertFalse(set(actions) & {TARGET, "paid_full_next_month", "collected_next_month_idr"})
        self.assertTrue(actions.customer_id.is_unique)
        scores = pd.read_csv(folder(7) / "test_predictions.csv")
        last = scores.loc[scores.snapshot_date == scores.snapshot_date.max()]
        self.assertEqual(len(actions), int(np.ceil(len(last) * .1)))
        self.assertEqual(set(actions.customer_id), set(last.loc[last.selected_top10_month, "customer_id"]))

    def test_dashboard_local_links_and_manifest(self):
        path = folder(8) / "dashboard.html"
        for target in re.findall(r'(?:src|href)="([^"]+)"', path.read_text()):
            self.assertTrue((path.parent / target).exists(), target)
        state = json.loads((folder(1) / "manifest.json").read_text())
        self.assertTrue(state["synthetic"])
        self.assertIn("scikit-learn", state["packages"])


if __name__ == "__main__":
    unittest.main()
