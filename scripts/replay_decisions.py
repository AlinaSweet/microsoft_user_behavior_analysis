"""Refit the frozen XGBoost recipe directly from CSV and replay two budgets."""

import argparse
import json
from datetime import date
from datetime import timedelta
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score  # type: ignore[import-untyped]
from sklearn.metrics import log_loss  # type: ignore[import-untyped]
from sklearn.metrics import roc_auc_score  # type: ignore[import-untyped]
from xgboost import XGBClassifier

from user_behavior_analysis.api.purchase import FEATURES
from user_behavior_analysis.api.purchase import EventHistory
from user_behavior_analysis.api.purchase import build_samples
from user_behavior_analysis.api.purchase import open_events
from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.common.utils import sha256_file
from user_behavior_analysis.dao.traditional_repository import historical_transform
from user_behavior_analysis.dao.wide_repository import read_json_object

REPORTS = PROJECT_ROOT / "outputs/reports"
EVIDENCE = REPORTS / "stage3_model_assessment_v1/assessment_evidence.json"


def _matrix(frame: pd.DataFrame) -> np.ndarray:
    """Use the original 16-column training order and float32 precision.

    Args:
        frame: Candidate pairs rebuilt from the registered CSV.

    Returns:
        Contiguous array without identifiers or outcomes.
    """
    return np.ascontiguousarray(frame[list(FEATURES)].to_numpy(), dtype=np.float32)


def _fit(events: EventHistory) -> tuple[Any, XGBClassifier]:
    """Fit only on the historical training window using validation's frozen recipe.

    Args:
        events: Validated events with complete coverage.

    Returns:
        Fitted training-only transformations and tree classifier.
    """
    selected = read_json_object(
        REPORTS / "stage3_traditional_v1/validation_selection.json"
    )["models"]["xgboost_tuned"]
    config = read_json_object(PROJECT_ROOT / "configs/stage3_traditional.json")
    options = dict(selected["parameters"])
    if options.pop("positive_weight") != 1:
        raise ValueError("Expected the frozen equal-weight model")
    model = XGBClassifier(
        objective="binary:logistic",
        eval_metric="auc",
        tree_method="hist",
        device="cpu",
        max_bin=128,
        n_jobs=config["threads"],
        random_state=config["seed"],
        **options,
    )
    train = build_samples(events, date(2025, 11, 25))
    transform = historical_transform()
    values = transform.fit_transform(_matrix(train))
    model.fit(values, train.target.to_numpy(), sample_weight=np.ones(len(train)))
    return transform, model


def _rule(events: EventHistory, anchor: date) -> pd.DataFrame:
    """Get pre-cutoff add-to-cart and favorite counts for each candidate.

    Args:
        events: Validated hour-level keys.
        anchor: First day of the outcome period.

    Returns:
        Pair keys and distinct-hour counts in the preceding seven days.
    """
    with duckdb.connect(config={"threads": 2}) as db:
        return db.execute(
            """
            SELECT user_id, item_id,
                count(*) FILTER (WHERE behavior_type = 3) AS cart,
                count(*) FILTER (WHERE behavior_type = 2) AS favorite
            FROM read_parquet(?) WHERE event_time >= ? AND event_time < ?
            GROUP BY user_id, item_id
            """,
            [str(events.parquet), anchor - timedelta(days=7), anchor],
        ).df()


def _hits(frame: pd.DataFrame, ranking: list[str]) -> int:
    """Evaluate one item per user with lexicographically ascending item ties.

    Args:
        frame: One row per candidate with the outcome stored separately.
        ranking: Descending pre-outcome ranking columns in precedence order.

    Returns:
        Number of users buying their selected item within seven days.
    """
    order = frame.sort_values(
        ["user_id", *ranking, "item_id"],
        ascending=[True, *([False] * len(ranking)), True],
    )
    return int(order.drop_duplicates("user_id")["target"].sum())


def _measure(frame: pd.DataFrame) -> dict[str, Any]:
    """Compare global slots with per-user slots on the same candidates.

    Args:
        frame: Scores, historical rule inputs and outcomes for one cutoff.

    Returns:
        Aggregate rankings, calibration errors and exact user hit counts.
    """
    target = frame.target.to_numpy()
    scores = frame.score.to_numpy(dtype=np.float64)
    budget = int(np.ceil(len(scores) * 0.01))
    boundary = np.partition(scores, -budget)[-budget]
    above = scores > boundary
    expected = (
        target[above].sum() + (budget - above.sum()) * target[scores == boundary].mean()
    )
    return {
        "rows": len(frame),
        "positives": int(target.sum()),
        "users": int(frame.user_id.nunique()),
        "history_rule_hits": _hits(
            frame, ["cart", "favorite", "pair_source_max_event_time"]
        ),
        "user_top_one_hits": _hits(frame, ["score"]),
        "budget": budget,
        "precision": float(expected / budget),
        "average_precision": float(average_precision_score(target, scores)),
        "roc_auc": float(roc_auc_score(target, scores)),
        "brier": float(np.mean((scores - target) ** 2)),
        "log_loss": float(log_loss(target, scores)),
    }


def _compare(actual: dict[str, Any], window: dict[str, Any]) -> None:
    """Require identical counts and numerically comparable ranking metrics.

    Args:
        actual: Recalculated budget and performance measurements.
        window: Versioned reference values used only after predicting.

    Raises:
        ValueError: A count differs or an absolute metric difference exceeds 1e-6.
    """
    model = window["models"]["xgboost_tuned"]
    raw = model["probability_metrics"]["raw"]
    expected = {**window, **model, **raw, **raw["top_1_percent"]}
    for key, value in actual.items():
        limit = 0.0 if isinstance(value, int) else 1e-6
        if not np.isfinite(value) or abs(expected[key] - value) > limit:
            raise ValueError(f"{window['cutoff']} {key}: {value} != {expected[key]}")


def main() -> None:
    """Print checked four-window aggregates, with no raw user or product output."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, type=Path)
    source = parser.parse_args().csv.resolve(strict=True)
    known = read_json_object(PROJECT_ROOT / "data/catalog/user_behavior_raw.json")
    if sha256_file(source) != known["sha256"]:
        raise ValueError("Expected the registered CSV")
    with open_events(source, date(2025, 11, 18), date(2025, 12, 19)) as events:
        transform, model = _fit(events)
        windows = read_json_object(EVIDENCE)["business_review"]["test_windows"]
        for window in windows:
            anchor = date.fromisoformat(window["cutoff"])
            sample = build_samples(events, anchor)
            values = transform.transform(_matrix(sample))
            sample["score"] = model.predict_proba(values)[:, 1]
            matched = sample.merge(
                _rule(events, anchor), on=["user_id", "item_id"], validate="1:1"
            )
            if len(matched) != len(sample):
                raise ValueError("Missing historical rule inputs")
            actual = _measure(matched)
            print(json.dumps({"cutoff": str(anchor), **actual}), flush=True)
            _compare(actual, window)
            del sample, matched, values
    if sha256_file(source) != known["sha256"]:
        raise ValueError("Input changed during replay")


if __name__ == "__main__":
    main()
