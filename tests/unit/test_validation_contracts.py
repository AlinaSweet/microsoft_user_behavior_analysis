"""Check temporal boundaries, exhaustive grouping and protected feature decisions."""

import copy
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import duckdb

from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.dao.validation_repository import load_validation_settings
from user_behavior_analysis.service.sample_pipeline import _export_samples
from user_behavior_analysis.service.sample_pipeline import _verified_inputs
from user_behavior_analysis.service.validation_groups import business_protected
from user_behavior_analysis.service.validation_groups import feature_group


class ValidationContractTests(unittest.TestCase):
    """Reject leakage-prone configurations before reading model data."""

    def setUp(self) -> None:
        """Read the small, versioned experiment configuration."""
        self.configuration = json.loads(
            (PROJECT_ROOT / "configs/feature_validation.json").read_text()
        )

    def test_training_samples_have_canonical_order(self) -> None:
        """Keep shuffled input joins from changing seeded training batches."""
        # Arrange
        settings = load_validation_settings(
            PROJECT_ROOT / "configs/feature_validation.json"
        )
        with (
            tempfile.TemporaryDirectory(dir=PROJECT_ROOT) as temp,
            duckdb.connect() as db,
        ):
            source = Path(temp) / "wide.parquet"
            db.execute("SET preserve_insertion_order = false")
            db.sql(
                "SELECT 7 AS as_of_time,* FROM (VALUES (9,3),(1,4),(1,2)) "
                + "AS items(user_id,item_id)"
            ).write_parquet(str(source))
            db.read_parquet(str(source)).create_view("inputs")
            db.execute(
                "CREATE VIEW targets AS SELECT *, item_id = 3 AS target, "
                + "true AS target_available,7 AS label_start,14 AS label_end_exclusive "
                + "FROM inputs"
            )
            snapshot = {
                "anchor": "2025-11-25",
                "parts": [{"path": str(source)}],
                "columns": ["as_of_time", "user_id", "item_id"],
                "rows": 3,
            }
            # Act
            parts = _export_samples(
                db, replace(settings, sample_root=Path(temp)), snapshot
            )
            result = db.read_parquet(str(PROJECT_ROOT / parts[0]["path"]))
            observed = result.project("user_id,item_id,target").fetchall()
        # Assert
        self.assertEqual(observed, [(1, 2, False), (1, 4, False), (9, 3, True)])

    def test_overlapping_label_windows_are_rejected(self) -> None:
        """A training label must mature before validation prediction time."""
        # Arrange
        configuration = copy.deepcopy(self.configuration)
        configuration["splits"]["validation"] = "2025-12-01"
        # Act / Assert
        with patch(
            ("user_behavior_analysis.dao.validation_reposit" + "ory.read_json_object"),
            return_value=configuration,
        ):
            with self.assertRaisesRegex(ValueError, "overlap"):
                load_validation_settings(PROJECT_ROOT / "unused.json")

    def test_windows_base_part_is_fingerprint_checked(self) -> None:
        """Apply the same source-file guard to paths with Windows separators."""
        # Arrange
        settings = load_validation_settings(
            PROJECT_ROOT / "configs/feature_validation.json"
        )
        audit = {"path": "outputs/reports/wide/audit.json"}
        events = {"path": r"data\processed\base\events\part_00000.parquet"}
        wide = {"status": "passed", "snapshots": [], "audit_report": audit}
        base = {"files": [events]}
        module = "user_behavior_analysis.service.sample_pipeline."
        # Act
        with (
            patch(module + "read_json_object", side_effect=[wide, base]),
            patch(module + "file_record"),
            patch(module + "verify_registered_file") as verify,
        ):
            _verified_inputs(settings)
        # Assert
        verify.assert_any_call(events)

    def test_output_escape_is_rejected(self) -> None:
        """Model samples must remain within the project root."""
        # Arrange
        configuration = copy.deepcopy(self.configuration)
        configuration["sample_root"] = "../outside"
        # Act / Assert
        with patch(
            ("user_behavior_analysis.dao.validation_reposit" + "ory.read_json_object"),
            return_value=configuration,
        ):
            with self.assertRaisesRegex(ValueError, "remain under"):
                load_validation_settings(PROJECT_ROOT / "unused.json")

    def test_original_scalars_are_assigned_once(self) -> None:
        """Cover the real dictionary without including six raw arrays or IDs."""
        # Arrange
        dictionary = json.loads(
            (
                PROJECT_ROOT
                / (
                    "outputs/reports/feature_system_20261029/featu"
                    + "re_dictionary.json"
                )
            ).read_text()
        )
        definitions = [d for d in dictionary["features"] if d["table"] != "sequence"]
        # Act
        groups = {d["name"]: feature_group(d) for d in definitions}
        # Assert
        self.assertEqual(len(groups), 439)

    def test_business_funnel_has_explicit_protection(self) -> None:
        """Retain historical funnel meaning despite a weak univariate score."""
        # Arrange / Act
        protected = business_protected(
            {"name": "pair_funnel_has_buy_7d", "family": "严格小时漏斗"}
        )
        # Assert
        self.assertTrue(protected)


if __name__ == "__main__":
    unittest.main()
