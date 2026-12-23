"""Replay nine copies of the registered CSV through isolated production cleaning."""

import argparse
import json
import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.common.utils import sha256_file
from user_behavior_analysis.config import load_cleaning_policy
from user_behavior_analysis.config import load_config
from user_behavior_analysis.models.cleaning_models import CleaningRequest
from user_behavior_analysis.service.cleaning import run_cleaning

COPIES = 9


def _repeat(source: Path, target: Path) -> None:
    """Stream the original bytes once per copy, preserving one header only.

    Args:
        source: Fingerprinted, read-only CSV.
        target: Fresh stress input under a temporary project directory.
    """
    with source.open("rb") as stream, target.open("xb") as output:
        output.write(stream.readline())
        offset = stream.tell()
        stream.seek(-1, os.SEEK_END)
        newline = stream.read() != b"\n"
        for _ in range(COPIES):
            stream.seek(offset)
            shutil.copyfileobj(stream, output, length=1024 * 1024)
            if newline:
                output.write(b"\n")


def stress(source: Path) -> dict[str, Any]:
    """Check global deduplication, conflicts, export integrity and memory.

    Args:
        source: Original CSV matching the registration in data/catalog.

    Returns:
        Aggregate measurements without private input paths or identifiers.

    Raises:
        ValueError: Source, reference counts or output checks disagree.
    """
    reference = PROJECT_ROOT / "data/catalog/user_behavior_raw.json"
    fingerprint = sha256_file(source)
    if fingerprint != json.loads(reference.read_text(encoding="utf-8"))["sha256"]:
        raise ValueError("Expected the registered source CSV")
    cache = PROJECT_ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache, prefix="stress-") as folder:
        root = Path(folder)
        target = root / "repeated.csv"
        _repeat(source, target)
        policy = load_cleaning_policy("configs/cleaning.json")
        request = CleaningRequest(root / "data", root / "reports", policy)
        report = run_cleaning(load_config(None), target, request)
        stats = report["row_accounting"]
        baseline = PROJECT_ROOT / "outputs/reports/stage1_step3/quality.json"
        original = json.loads(baseline.read_text(encoding="utf-8"))["row_accounting"]
        if (
            stats["input_rows"] != COPIES * original["input_rows"]
            or stats["input_rows"] < 100_000_000
            or stats["clean_rows"] != original["clean_rows"]
            or stats["invalid_rows"]
            or stats["conflicting_rows_quarantined"]
        ):
            raise ValueError("Repeated-input row reconciliation failed")
        if sha256_file(source) != fingerprint:
            raise ValueError("Source changed during cleaning")
        return {
            "scope": "Repeated CSV stress test. Unique keys remain unchanged.",
            "source_sha256": fingerprint,
            "copies": COPIES,
            "input_bytes": target.stat().st_size,
            "partitions": len(report["partitions"]),
            "backend": report["validation_backend"],
            "chunk_rows": policy.chunk_rows,
            "counts": stats,
            "export_matches": report["output_integrity"]["values_match"],
            "memory": report["memory"],
            "cleaning_seconds": report["wall_seconds"],
            "status": report["status"],
        }


def main() -> int:
    """Print one JSON result after the full cleaning and integrity checks.

    Returns:
        Zero upon success.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, type=Path)
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(stress(options.csv.resolve(strict=True)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
