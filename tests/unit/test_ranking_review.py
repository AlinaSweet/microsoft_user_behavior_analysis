"""Check time boundaries, cluster inference and probability calibration for review."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score  # type: ignore[import-untyped]
from sklearn.metrics import brier_score_loss

from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.dao.ranking_repository import rebuild_cutoff
from user_behavior_analysis.service.ranking_metrics import _replicates
from user_behavior_analysis.service.ranking_metrics import evaluate_ranking
from user_behavior_analysis.service.ranking_metrics import leave_one_day_out
from user_behavior_analysis.service.ranking_policy import calibrated
from user_behavior_analysis.service.ranking_policy import calibration_mask
from user_behavior_analysis.service.ranking_publication import RANKING_REPORT
from user_behavior_analysis.service.ranking_publication import public_review


class RankingReviewTests(unittest.TestCase):
    """Cover small examples that distinguish same-user ties and future windows."""

    def test_weighted_ap_and_brier_match_explicit_resamples(self) -> None:
        """Retain negative rows tied with positives and bootstrap whole users."""
        y = np.array([0, 1, 1, 0, 1, 0, 0, 0])
        p = np.array([0.9, 0.9, 0.7, 0.7, 0.4, 0.3, 0.2, 0.1])
        users = np.array([0, 1, 2, 1, 0, 2, 1, 2])
        draws = np.array([[1, 1, 1], [2, 0, 1], [0, 1, 2], [0, 0, 3]])
        ap, bs = _replicates(y, p, users, draws)
        for i, draw in enumerate(draws):
            w = draw[users]
            self.assertAlmostEqual(
                ap[i], average_precision_score(y, p, sample_weight=w)
            )
            self.assertAlmostEqual(bs[i], brier_score_loss(y, p, sample_weight=w))

    def test_prior_standardization_survives_prevalence_change(self) -> None:
        """Duplicating each positive leaves AP at a common reference prior unchanged."""
        y = np.array([0, 1, 0, 1, 0])
        p = np.array([0.8, 0.8, 0.6, 0.4, 0.1])
        base, _ = evaluate_ranking(y, p, 0.6, 0.12)
        shifted, _ = evaluate_ranking(
            np.r_[y, y[y == 1]], np.r_[p, p[y == 1]], 0.6, 0.12
        )
        self.assertAlmostEqual(base["ap_at_train_prior"], shifted["ap_at_train_prior"])
        self.assertGreater(shifted["average_precision"], base["average_precision"])

    def test_validation_roles_stay_with_users_after_permutation(self) -> None:
        """Shuffling candidate row order cannot move a user's calibration assignment."""
        users = pd.Series(["alfa", "beta", "beta", "gamma", "omega"])
        order = np.array([3, 2, 4, 1, 0])
        np.testing.assert_array_equal(
            calibration_mask(users)[order], calibration_mask(users.iloc[order])
        )

    def test_calibration_handles_rounded_probability_endpoints(self) -> None:
        """Map rounded endpoints to finite values in score order."""
        p = np.array([0, 0.1, 0.4, 1.0])
        y = calibrated(p, {"intercept": -2.0, "slope": 0.7})
        self.assertTrue(np.isfinite(y).all() and (np.diff(y) > 0).all())

    def test_incomplete_seven_day_followup_rejected_before_read(self) -> None:
        """The first unobservable outcome window must fail before loading any data."""
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            rebuild_cutoff(
                {
                    "start": "2025-11-18T00:00:00",
                    "end_exclusive": "2025-12-19T00:00:00",
                },
                "2025-12-13",
                Path("unused"),
                False,
            )

    def test_omitting_a_day_preserves_repeat_purchases_on_other_dates(self) -> None:
        """Keep a multi-day buyer positive after dropping either purchase day."""
        days = pd.DataFrame(
            {str(i): [i in (0, 1), i == 0, i == 2, False] for i in range(7)}
        )
        result = leave_one_day_out(days, {"score": np.array([0.9, 0.7, 0.2, 0.1])}, 0.1)
        self.assertEqual(result[0]["positives"], 2)
        self.assertEqual(result[1]["positives"], 3)

    def test_dashboard_rejects_altered_review_inputs(self) -> None:
        """Reject an altered metric before copying it to the public site."""
        audit = (PROJECT_ROOT / RANKING_REPORT / "audit.json").read_bytes()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "audit.json").write_bytes(audit)
            (folder / "metrics.csv").write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "source changed"):
                public_review(folder, {"models": {}})

    def test_review_support_agrees_with_original_dashboard(self) -> None:
        """Require the default model cohort to have the same candidate support."""
        folder = PROJECT_ROOT / "outputs/reports/stage3_business_v1"
        dashboard = json.loads((folder / "dashboard.json").read_bytes())
        result = json.loads(public_review(PROJECT_ROOT / RANKING_REPORT, dashboard))
        original = result["periods"][dashboard["cutoff"]]
        self.assertEqual(original["rows"], dashboard["replay"]["candidate_rows"])
