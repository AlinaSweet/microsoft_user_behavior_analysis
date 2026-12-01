"""Exercise purchased-item replay with deterministic equal-budget decisions."""

import unittest

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score  # type: ignore[import-untyped]
from sklearn.metrics import roc_auc_score  # type: ignore[import-untyped]

from user_behavior_analysis.service.business_simulation import compare_policies
from user_behavior_analysis.service.business_simulation import sample_per_arm
from user_behavior_analysis.service.model_dashboard_metrics import _rank_curves


class BusinessSimulationTests(unittest.TestCase):
    """Check the key accounting and rare-event metrics used by stage 3.5."""

    def test_replay_compares_the_same_users(self) -> None:
        """Count one selected item per arm before reading the binary labels."""
        frame = pd.DataFrame(
            {
                "user_id": [1, 1, 2, 2],
                "item_id": [100, 200, 100, 200],
                "pair_cart_key_count_7d": [2, 0, 0, 0],
                "pair_fav_key_count_7d": [0, 0, 0, 0],
                "source_max_event_time": pd.to_datetime(["2025-12-01"] * 4),
                "stacking": [0.1, 0.8, 0.4, 0.4],
                "target": [1, 0, 1, 0],
            }
        )
        result = compare_policies(frame, seed=18)
        self.assertEqual(result["users"], 2)
        self.assertEqual(result["control_hits"], 2)
        self.assertEqual(result["stacking_hits"], 1)
        self.assertEqual(result["changed_product_users"], 1)

    def test_power_reproduces_preregistered_size(self) -> None:
        """Round the two-independent-proportion design up to whole users."""
        self.assertEqual(sample_per_arm(0.05, 0.005, 0.05, 0.8), 31234)

    def test_curve_areas_preserve_probability_ties(self) -> None:
        """Match exact sklearn AUC and AP despite chart-point compression."""
        y = np.array([1, 0, 1, 0, 0, 1])
        scores = np.array([0.9, 0.8, 0.8, 0.7, 0.2, 0.2])
        result = _rank_curves(y, scores)
        self.assertAlmostEqual(result["roc_auc"], roc_auc_score(y, scores))
        self.assertAlmostEqual(
            result["average_precision"], average_precision_score(y, scores)
        )

    def test_curve_reports_undefined_single_class(self) -> None:
        """Avoid drawing an AUC or AP for a scope with no positives."""
        output = _rank_curves(np.array([0, 0]), np.array([0.4, 0.1]))
        self.assertIsNone(output["roc_auc"])
