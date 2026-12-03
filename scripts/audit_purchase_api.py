"""Replay the portable purchase API against the registered CSV and stage-three model."""

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

import duckdb
import joblib  # type: ignore[import-untyped]
import numpy as np
import pandas as pd

from user_behavior_analysis.api.purchase import FEATURES
from user_behavior_analysis.api.purchase import PurchaseModel
from user_behavior_analysis.api.purchase import build_features
from user_behavior_analysis.api.purchase import build_samples
from user_behavior_analysis.api.purchase import open_events
from user_behavior_analysis.api.purchase import predict
from user_behavior_analysis.api.purchase import train
from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.common.utils import sha256_file
from user_behavior_analysis.dao.traditional_repository import load_temporal_plan
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.service.ranking_policy import calibrated


def _compare_rows(rows: pd.DataFrame, reference: Path) -> dict[str, int]:
    """Count missing keys, changed labels, timestamps or float32 model inputs.

    Args:
        rows: Portable API candidates at one mature business cutoff.
        reference: Verified natural stage-three partition.

    Returns:
        Aggregate support and differences without candidate identifiers.
    """
    difference = [
        "a.target IS DISTINCT FROM b.target",
        "a.pair_source_max_event_time IS DISTINCT FROM b.pair_source_max_event_time",
    ]
    difference.extend(
        f"a.{field}::FLOAT IS DISTINCT FROM b.{field}::FLOAT" for field in FEATURES
    )
    with duckdb.connect(config={"threads": 2}) as db:
        db.register("candidate", rows)
        actual = db.execute(
            "SELECT count(*) FROM candidate a FULL JOIN read_parquet(?) b "
            + "USING (as_of_time,user_id,item_id) WHERE a.user_id IS NULL "
            + "OR b.user_id IS NULL OR "
            + " OR ".join(difference),
            [str(reference)],
        ).fetchone()
    if actual is None or actual[0]:
        raise ValueError(f"Stage-three candidate mismatch: {actual}")
    return {
        "rows": len(rows),
        "positive_pairs": int(rows["target"].sum()),
        "mismatches": 0,
    }


def _compare_scores(
    test: pd.DataFrame, model: PurchaseModel, sampling: Path, selection: Path
) -> dict[str, Any]:
    """Compare new scores and threshold decisions with the original frozen control.

    Args:
        test: Original test cutoff rebuilt from the source.
        model: Model retrained using the public interface.
        sampling: Catalog of fingerprinted reference controls.
        selection: Prior review's validation-frozen probability policy.

    Returns:
        Whole-partition numerical errors and decision support.
    """
    catalog = read_json_object(sampling)
    bundle = joblib.load(verify_registered_file(catalog["models"]))["protocols"][
        "time_backtest"
    ]
    frozen = read_json_object(selection)
    if frozen["winner"] != "natural":
        raise ValueError("The reference policy did not select natural training")
    expected = frozen["options"]["natural"]
    values = np.ascontiguousarray(test[list(FEATURES)].to_numpy(), dtype=np.float32)
    raw = (
        bundle["models"]["natural"]
        .predict_proba(bundle["preprocess"].transform(values))[:, 1]
        .astype(float)
    )
    mapping = expected["chosen_mapping"]
    score = calibrated(raw, expected["sigmoid"]) if mapping == "sigmoid" else raw
    reference_threshold = expected["mappings"][mapping]["threshold"]
    result = predict(model, test)
    errors = {
        "raw_max_abs_error": float(np.max(np.abs(raw - result["raw_probability"]))),
        "probability_max_abs_error": float(
            np.max(np.abs(score - result["probability"]))
        ),
        "decision_differences": int(
            np.count_nonzero((score >= reference_threshold) != result["selected"])
        ),
        "validated_threshold": model.threshold,
        "reference_threshold": reference_threshold,
        "rows": len(result),
    }
    if (
        max(
            errors["raw_max_abs_error"],
            errors["probability_max_abs_error"],
            abs(model.threshold - reference_threshold),
        )
        > 2e-5
        or errors["decision_differences"]
    ):
        raise ValueError(f"Portable model did not replay the reference: {errors}")
    return errors


def audit_api(source: Path, sampling: Path, selection: Path) -> dict[str, Any]:
    """Rebuild three labeled windows and the last unlabeled deployment snapshot.

    Args:
        source: Full, read-only CSV identified by the registered SHA-256.
        sampling: Stage-three natural sample and control catalog.
        selection: Stage-three ranking review validation decision JSON.

    Returns:
        Aggregate source, chronological row, score and deployment evidence.
    """
    fingerprint = sha256_file(source)
    registered = read_json_object(PROJECT_ROOT / "data/catalog/user_behavior_raw.json")
    if (
        fingerprint != registered["sha256"]
        or source.stat().st_size != registered["size_bytes"]
    ):
        raise ValueError("Source CSV differs from its registered fingerprint")
    plan = load_temporal_plan(sampling)
    if tuple(FEATURES) != plan.features:
        raise ValueError("Feature order does not match the stage-three contract")
    splits = {}
    parts = {}
    with open_events(source, date(2025, 11, 18), date(2025, 12, 19)) as log:
        for split in ("train", "validation", "test"):
            rows = build_samples(log, date.fromisoformat(plan.anchors[split]))
            reference = verify_registered_file(plan.partitions[split]["file"])
            splits[split] = _compare_rows(rows, reference)
            parts[split] = rows
        model = train(parts.pop("train"), parts.pop("validation"))
        replay = _compare_scores(parts.pop("test"), model, sampling, selection)
        latest = build_features(log, date(2025, 12, 19))
        scores = predict(model, latest)
        if "target" in latest or not np.isfinite(scores["probability"]).all():
            raise ValueError("Invalid unlabeled deployment scores")
    if sha256_file(source) != fingerprint:
        raise ValueError("Source CSV changed while the replay was running")
    return {
        "status": "passed",
        "source_sha256": fingerprint,
        "feature_count": len(FEATURES),
        "mature_windows": splits,
        "test_replay": replay,
        "unlabeled": {
            "cutoff": "2025-12-19",
            "scored_rows": len(scores),
            "target_present": False,
        },
    }


def main() -> int:
    """Write an aggregate replay audit to a new project-relative path.

    Returns:
        Zero after the full run passes and the new JSON report is saved.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument(
        "--sampling", type=Path, default="data/catalog/stage3_samples_v1.json"
    )
    parser.add_argument(
        "--selection",
        type=Path,
        default="outputs/reports/stage3_ranking_review_v1/validation_selection.json",
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    destination = project_output_path(args.output)
    if destination.exists():
        raise FileExistsError(destination)
    evidence = audit_api(args.csv.resolve(strict=True), args.sampling, args.selection)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(evidence, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
