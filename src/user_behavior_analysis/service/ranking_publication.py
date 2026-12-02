"""Publish the minimal aggregate inputs for the temporal review panel."""

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

RANKING_REPORT = "outputs/reports/stage3_ranking_review_v1"


def public_review(folder: Path, dashboard: dict[str, Any]) -> bytes:
    """Check aggregate fingerprints and row support before publishing allowlisted data.

    Args:
        folder: Resolved directory containing the review and model decision.
        dashboard: Verified model names, original cutoff and support from stage 3.5.

    Returns:
        Encoded public aggregate JSON, limited to metrics and date-level summaries.

    Raises:
        ValueError: Source bytes, coverage or per-cutoff sample sizes disagree.
    """
    audit = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
    models = set(dashboard["models"])
    files = {}
    for name in ("metrics.csv", "validation_selection.json"):
        data = (folder / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != audit["aggregate_sha256"][name]:
            raise ValueError("Temporal review source changed: " + name)
        files[name] = data.decode("utf-8")
    policy = json.loads(files["validation_selection.json"])
    options = {k: v["chosen_mapping"] for k, v in policy["options"].items()}
    chosen = policy["winner"]
    controls = {"natural", "smote", "undersample", "class_weight"}
    if (
        set(options) != controls
        or chosen not in controls
        or audit["status"] != "passed"
    ):
        raise ValueError("Invalid frozen strategy decision")
    periods: dict[str, Any] = {
        row["cutoff"]: {
            "rows": row["rows"],
            "positives": row["positives"],
            "scores": {},
        }
        for row in audit["snapshots"]
        if row["cutoff"] in audit["test_origins"]
    }
    if (
        set(periods) != set(audit["test_origins"])
        or audit["original_partitions_verified"]["test"] != dashboard["cutoff"]
        or dashboard["cutoff"] not in periods
        or periods[dashboard["cutoff"]]["rows"] != dashboard["replay"]["candidate_rows"]
    ):
        raise ValueError("Temporal report does not match the published model cohort")
    for row in csv.DictReader(files["metrics.csv"].splitlines()):
        if row["stage"] != "rolling":
            continue
        period = periods[row["cutoff"]]
        name, kind = row["strategy"], row["mapping"]
        if (
            name not in models | controls
            or int(row["rows"]) != period["rows"]
            or int(row["positives"]) != period["positives"]
            or kind in period["scores"].get(name, {})
        ):
            raise ValueError(
                "Temporal comparison uses different candidates or duplicate scores"
            )
        period["scores"].setdefault(name, {})[kind] = {
            key: float(row[key])
            for key in (
                "average_precision",
                "roc_auc",
                "ap_at_train_prior",
                "brier_score",
                "mean_probability",
                "ece10",
                "top_one_percent_precision",
            )
        }
    for period in periods.values():
        scores = period["scores"]
        if (
            set(scores) != models | controls
            or any(set(scores[n]) != {"raw", "sigmoid"} for n in controls)
            or any(set(scores[n]) != {"published"} for n in models)
        ):
            raise ValueError("Incomplete temporal model comparison")
    return json.dumps(
        {
            "periods": periods,
            "winner": chosen,
            "options": options,
            "prior": policy["train_prior"],
            "overlap_days": audit["adjacent_test_window_shared_days"],
        },
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")
