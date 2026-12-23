"""Check that the handoff workbook is traceable to the versioned evidence."""

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook  # type: ignore[import-untyped]

from user_behavior_analysis.common.constants import PROJECT_ROOT

REPORT = PROJECT_ROOT / "outputs/reports/stage2"
WORKBOOK = REPORT / "feature_dictionary.xlsx"


class FeatureExportTests(unittest.TestCase):
    """Compare the delivered Excel tables with source records and a fresh export."""

    def test_template_and_coverage(self) -> None:
        """Check all original template columns and every source definition."""
        # Arrange
        evidence = json.loads((REPORT / "feature_dictionary.json").read_bytes())
        expected = [item["name"] for item in evidence["features"]]
        # Act
        sheet = load_workbook(WORKBOOK)["特征拆分"]
        fields = [cell.value for cell in sheet[3]][:5]
        names = [row[1] for row in sheet.iter_rows(min_row=4, values_only=True)]
        # Assert
        self.assertEqual(fields, ["所在表", "特征名", "特征", "计算方法", "特征描述"])
        self.assertEqual(len(set(names)), 445)
        self.assertEqual(names, expected)

    def test_frozen_order(self) -> None:
        """Keep the model input order independent from the earlier screening."""
        # Arrange
        manifest = PROJECT_ROOT / "data/catalog/stage3_samples_v1.json"
        expected = json.loads(manifest.read_bytes())["features"]
        # Act
        workbook = load_workbook(WORKBOOK)
        rows = workbook["正式模型输入"].iter_rows(min_row=4, values_only=True)
        inputs = [(row[0], row[1]) for row in rows]
        source = workbook["特征拆分"].iter_rows(min_row=4, values_only=True)
        mapping = sorted((row[6], row[1]) for row in source if row[6] is not None)
        # Assert
        self.assertEqual(len(inputs), 16)
        self.assertEqual(inputs, list(enumerate(expected, 1)))
        self.assertEqual(mapping, inputs)

    def test_export_matches_saved_tables(self) -> None:
        """Allow Excel rounding but reject changed labels, numbers or ordering."""
        # Arrange
        reference = load_workbook(WORKBOOK)
        script = PROJECT_ROOT / "scripts/export_feature_dictionary.py"
        # Act
        with tempfile.TemporaryDirectory() as directory:
            fresh = Path(directory) / "dictionary.xlsx"
            subprocess.run(
                [sys.executable, str(script), "--output", str(fresh)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                check=True,
            )
            exported = load_workbook(fresh)
        # Assert
        self.assertEqual(reference.sheetnames, exported.sheetnames)
        self.assertEqual(len(reference.sheetnames), 5)
        for sheet in reference:
            recomputed = exported[sheet.title]
            self.assertEqual(sheet.freeze_panes, "A4")
            self.assertEqual(len(sheet.tables), 1)
            for row in sheet.iter_rows(min_row=3):
                for cell in row:
                    value = recomputed[cell.coordinate].value
                    where = f"{sheet.title} {cell.coordinate}"
                    if isinstance(cell.value, float) and isinstance(
                        value, (int, float)
                    ):
                        self.assertTrue(
                            math.isclose(
                                cell.value, value, rel_tol=1e-12, abs_tol=1e-14
                            ),
                            where,
                        )
                    else:
                        self.assertEqual(cell.value, value, where)
            self.assertEqual(sheet.dimensions, recomputed.dimensions)
