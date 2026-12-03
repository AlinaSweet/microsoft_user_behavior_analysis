"""Freeze four imbalance controls, probability calibration and validation thresholds."""

import hashlib
from pathlib import Path
from typing import Any

import joblib  # type: ignore[import-untyped]
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression  # type: ignore[import-untyped]

from user_behavior_analysis.dao.ranking_repository import validation_users
from user_behavior_analysis.dao.traditional_repository import read_temporal_split
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.models.traditional_models import TemporalPlan
from user_behavior_analysis.service.ranking_metrics import SEED
from user_behavior_analysis.service.ranking_metrics import evaluate_ranking
from user_behavior_analysis.service.ranking_metrics import paired_intervals
from user_behavior_analysis.service.sampling_strategies import STRATEGIES
from user_behavior_analysis.service.validation_metrics import validation_f1_threshold
from user_behavior_analysis.service.wide_contracts import require_contract


def control_scores(bundle: dict[str, Any], values: np.ndarray) -> dict[str, np.ndarray]:
    """Apply the four original training-only control models.

    Args:
        bundle: Registered natural-time 3.1 model and training preprocessing.
        values: Strictly historical dense inputs in frozen order.

    Returns:
        Raw probabilities in the same candidate order.
    """
    matrix = bundle["preprocess"].transform(
        np.ascontiguousarray(values, dtype=np.float32)
    )
    return {
        key: model.predict_proba(matrix)[:, 1].astype(np.float64)
        for key, model in bundle["models"].items()
    }


def _log_odds(scores: np.ndarray) -> np.ndarray:
    """Represent endpoint probabilities by the closest finite interior log odds.

    Args:
        scores: Raw probabilities, including values rounded to zero or one.

    Returns:
        Log odds suitable for both fitting and applying sigmoid calibration.
    """
    values = np.clip(scores, np.nextafter(0.0, 1.0), np.nextafter(1.0, 0.0))
    return np.asarray(np.log(values) - np.log1p(-values))


def calibrated(scores: np.ndarray, mapping: dict[str, float]) -> np.ndarray:
    """Apply a positive-slope sigmoid in log-odds space.

    Args:
        scores: Probabilities from the frozen classifier.
        mapping: Intercept and slope estimated on calibration users.

    Returns:
        Recalibrated probabilities in the original ranking order.
    """
    logits = _log_odds(scores)
    adjusted = mapping["intercept"] + mapping["slope"] * logits
    return np.asarray(np.exp(-np.logaddexp(0.0, -adjusted)))


def optional_sigmoid(
    scores: np.ndarray, target: np.ndarray, fit: np.ndarray
) -> dict[str, float] | None:
    """Fit one sigmoid mapping using only the designated calibration set.

    Args:
        scores: Raw probabilities for validation users.
        target: Their natural outcomes.
        fit: User-disjoint mask for fitting calibration.

    Returns:
        Positive-slope mapping, or None if calibration cannot preserve ranking.
    """
    require_contract(
        bool(np.all((scores >= 0) & (scores <= 1))), "Need finite log odds"
    )
    if len(np.unique(target[fit])) < 2 or np.ptp(scores[fit]) == 0:
        return None
    logits = _log_odds(scores[fit]).reshape(-1, 1)
    model = LogisticRegression(C=np.inf, solver="lbfgs", max_iter=300, tol=1e-10)
    model.fit(logits, target[fit])
    slope = float(model.coef_[0, 0])
    if slope <= 0 or int(model.n_iter_[0]) >= 300:
        return None
    return {"slope": slope, "intercept": float(model.intercept_[0])}


def fit_candidates(
    scores: np.ndarray, target: np.ndarray, fit: np.ndarray
) -> dict[str, float]:
    """Require a valid monotone sigmoid in the four-way research comparison.

    Args:
        scores: Frozen raw validation probabilities.
        target: Mature natural validation outcomes.
        fit: Mask for validation users assigned to fitting.

    Returns:
        The fitted sigmoid's positive slope and intercept.
    """
    mapping = optional_sigmoid(scores, target, fit)
    if mapping is None:
        raise ValueError("Calibration must converge and preserve rank")
    return mapping


def calibration_mask(users: pd.Series) -> np.ndarray:
    """Assign all rows of an individual to exactly one validation role.

    Args:
        users: Stable identifiers from the original validation cutoff.

    Returns:
        Reproducible SHA-256 half-split mask, independent of labels and row order.
    """
    assignment = {
        user: hashlib.sha256(f"{SEED}|{user}".encode()).digest()[0] % 2 == 0
        for user in users.unique()
    }
    return users.map(assignment).to_numpy(dtype=bool)


def freeze_policy(
    plan: TemporalPlan,
    sampling: Path,
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    """Decide from validation whether a contender merits replacing natural training.

    Args:
        plan: Approved natural temporal plan.
        sampling: Registered source of the four fixed control models.

    Returns:
        Validation-only decision, original model bundle and validation metrics.
    """
    source = joblib.load(verify_registered_file(read_json_object(sampling)["models"]))
    require_contract(
        tuple(source["features"]) == plan.features, "Control schema mismatch"
    )
    bundle = source["protocols"]["time_backtest"]
    valid, _ = read_temporal_split(plan, "validation")
    users = validation_users(plan)
    fit = calibration_mask(users)
    y = valid.target[~fit]
    require_contract(
        not set(users[fit]).intersection(users[~fit]), "Shared validation users"
    )
    raw = control_scores(bundle, valid.values)
    prior = plan.partitions["train"]["positive_rate"]
    options: dict[str, Any] = {}
    scores, rows = {}, []
    for key in STRATEGIES:
        mapping = fit_candidates(raw[key], valid.target, fit)
        predictions = {
            "raw": raw[key][~fit],
            "sigmoid": calibrated(raw[key][~fit], mapping),
        }
        choices = {}
        for kind, values in predictions.items():
            threshold = validation_f1_threshold(y, values)
            metrics, _ = evaluate_ranking(y, values, threshold, prior)
            rows.append(
                {
                    "cutoff": plan.anchors["validation"],
                    "stage": "decision",
                    "strategy": key,
                    "mapping": kind,
                    **metrics,
                }
            )
            choices[kind] = {
                "threshold": threshold,
                "brier": metrics["brier_score"],
                "ap": metrics["average_precision"],
            }
        chosen = (
            "raw"
            if choices["raw"]["brier"] <= choices["sigmoid"]["brier"]
            else "sigmoid"
        )
        scores[key] = predictions[chosen]
        options[key] = {
            "sigmoid": mapping,
            "mappings": choices,
            "chosen_mapping": chosen,
        }
    intervals = paired_intervals(y, scores, users[~fit], "natural")
    eligible = ["natural"] + [
        key
        for key in STRATEGIES
        if key != "natural"
        and intervals[key]["brier_delta"]
        <= 0
        < intervals[key]["ap_lower_three_challenges"]
    ]
    winner = max(eligible, key=lambda k: intervals[k]["ap_delta"])
    return (
        {
            "validation_cutoff": plan.anchors["validation"],
            "train_prior": prior,
            "validation_roles": {
                name: {
                    "rows": int(mask.sum()),
                    "users": users[mask].nunique(),
                    "positives": int(valid.target[mask].sum()),
                }
                for name, mask in (("calibration", fit), ("decision", ~fit))
            },
            "rule": "Lowest decision Brier per strategy. Replace natural only with "
            + "positive paired AP lower bound (one-sided 0.05/3) and no higher Brier.",
            "threshold_rule": "Maximum decision-set F1, highest threshold on ties",
            "options": options,
            "paired_vs_natural": intervals,
            "winner": winner,
        },
        bundle,
        rows,
    )
