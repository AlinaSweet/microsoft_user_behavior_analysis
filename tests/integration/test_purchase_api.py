"""Exercise causal window construction and installed public scoring contracts."""

import json
import tempfile
import unittest
from contextlib import ExitStack
from datetime import date
from datetime import timedelta
from pathlib import Path

import pandas as pd

from examples.purchase_workflow import write_demo_csv
from user_behavior_analysis.api.purchase import FEATURES
from user_behavior_analysis.api.purchase import build_features
from user_behavior_analysis.api.purchase import build_samples
from user_behavior_analysis.api.purchase import open_events
from user_behavior_analysis.api.purchase import predict
from user_behavior_analysis.api.purchase import train
from user_behavior_analysis.common.constants import PROJECT_ROOT


class PurchaseApiTests(unittest.TestCase):
    """Test anchored features, label maturity and frozen-model scoring."""

    def setUp(self) -> None:
        """Make a fully observed fictional log with known repeat preferences."""
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.folder = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.csv = self.folder / "log.csv"
        write_demo_csv(self.csv)
        self.start, self.end = date(2025, 1, 1), date(2025, 1, 29)
        self.log = stack.enter_context(open_events(self.csv, self.start, self.end))
        self.cutoff = date(2025, 1, 8)

    def test_prediction_uses_history_only(self) -> None:
        """Changing all post-cutoff purchases leaves every predictive feature intact."""
        subset = pd.read_csv(self.csv, dtype=str)
        subset.loc[subset["time"] >= self.cutoff.isoformat(), "behavior_type"] = "4"
        changed = self.folder / "changed.csv"
        subset.to_csv(changed, index=False)
        with open_events(changed, self.start, self.end) as log:
            comparison = build_features(log, self.cutoff)
        pd.testing.assert_frame_equal(build_features(self.log, self.cutoff), comparison)

    def test_unobserved_future_is_unlabeled(self) -> None:
        """At the last observed midnight features exist but labels are unavailable."""
        rows = build_features(self.log, self.end)
        self.assertNotIn("target", rows)
        self.assertGreater(len(rows), 0)
        with self.assertRaisesRegex(ValueError, "Incomplete observation"):
            build_samples(self.log, self.end)

    def test_feature_columns_match_approved_sampling(self) -> None:
        """Reject schema drift between the public release and the training contract."""
        config = json.loads((PROJECT_ROOT / "configs/stage3_sampling.json").read_text())
        self.assertEqual(list(FEATURES), config["features"])

    def test_validate_feature_time(self) -> None:
        """Reject a feature whose latest event is exactly the forecasting cutoff."""
        samples = build_samples(self.log, self.cutoff)
        samples["pair_source_max_event_time"] = samples["as_of_time"]
        with self.assertRaisesRegex(ValueError, "prior seven-day"):
            train(samples, samples)

    def test_train_overlapping_windows(self) -> None:
        """A later training label cannot overlap validation."""
        first = build_samples(self.log, self.cutoff)
        overlapping = build_samples(self.log, self.cutoff + timedelta(days=1))
        with self.assertRaisesRegex(ValueError, "overlap"):
            train(first, overlapping)

    def test_score_enforces_validation_maturity(self) -> None:
        """Scoring must follow the end of the validation observation window."""
        first = build_samples(self.log, self.cutoff)
        valid = build_samples(self.log, self.cutoff + timedelta(days=7))
        model = train(first, valid)
        with self.assertRaisesRegex(ValueError, "precedes validation"):
            predict(model, valid)

    def test_labels_are_never_predictors(self) -> None:
        """Prediction is unchanged when a retained evaluation label is reversed."""
        model = train(
            build_samples(self.log, self.cutoff),
            build_samples(self.log, self.cutoff + timedelta(days=7)),
        )
        rows = build_samples(self.log, self.cutoff + timedelta(days=14))
        pd.testing.assert_frame_equal(
            predict(model, rows), predict(model, rows.assign(target=1 - rows["target"]))
        )

    def test_reject_invalid_behavior(self) -> None:
        """Unexpected codes fail the extract rather than silently losing records."""
        invalid = self.folder / "bad.csv"
        invalid.write_text(
            "time,user_id,item_id,item_category,behavior_type\n2025-01-02 10,u,i,c,9\n"
        )
        with self.assertRaisesRegex(ValueError, "invalid"):
            with open_events(invalid, self.start, self.end):
                self.fail("Invalid event accepted")

    def test_empty_candidates(self) -> None:
        """A complete but inactive week returns an empty, structured prediction."""
        model = train(
            build_samples(self.log, self.cutoff),
            build_samples(self.log, self.cutoff + timedelta(days=7)),
        )
        with open_events(self.csv, self.start, self.end + timedelta(days=7)) as log:
            candidates = build_features(log, self.end + timedelta(days=7))
        result = predict(model, candidates)
        self.assertTrue(result.empty)
        self.assertEqual(
            result.columns[-3:].tolist(), ["raw_probability", "probability", "selected"]
        )

    def test_reject_aware_timestamps(self) -> None:
        """A timezone-aware caller cannot shift a source-calendar cutoff."""
        rows = build_samples(self.log, self.cutoff)
        rows["as_of_time"] = rows["as_of_time"].dt.tz_localize("UTC")
        with self.assertRaisesRegex(ValueError, "timezone"):
            train(rows, rows)

    def test_preserve_repeated_hour(self) -> None:
        """Multiplicity remains visible in the model's repeated-key share."""
        path = self.folder / "repeats.csv"
        path.write_text(
            "time,user_id,item_id,item_category,behavior_type\n"
            + "2025-01-01 08,001,i,c,1\n" * 2
        )
        with open_events(path, self.start, self.end) as log:
            entry = build_features(log, self.cutoff).iloc[0]
        self.assertEqual(entry["user_id"], "001")
        self.assertEqual(entry["pair_extra_same_key_share_7d"], 0.5)
