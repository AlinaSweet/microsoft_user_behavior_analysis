"""Train and score the natural-distribution purchasing baseline at maturity."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression  # type: ignore[import-untyped]
from sklearn.pipeline import Pipeline  # type: ignore[import-untyped]
from threadpoolctl import threadpool_limits  # type: ignore[import-untyped]

from user_behavior_analysis.dao.traditional_repository import historical_transform
from user_behavior_analysis.service.purchase_features import WEEK
from user_behavior_analysis.service.ranking_policy import calibrated
from user_behavior_analysis.service.ranking_policy import calibration_mask
from user_behavior_analysis.service.ranking_policy import optional_sigmoid
from user_behavior_analysis.service.validation_metrics import validation_f1_threshold

FEATURES = (
    "user_purchase_record_share_7d",
    "item_purchase_record_share_7d",
    "category_purchase_record_share_7d",
    "pair_purchase_record_share_7d",
    "user_category_purchase_record_share_7d",
    "user_extra_same_key_share_7d",
    "pair_extra_same_key_share_7d",
    "user_active_day_share_7d",
    "item_active_day_share_7d",
    "pair_active_day_share_7d",
    "user_top_category_key_share_7d",
    "user_category_key_share_7d",
    "pair_user_key_share_7d",
    "item_same_window_purchase_coverage_7d",
    "user_funnel_pv_to_cart_rate_7d",
    "user_funnel_fav_to_buy_rate_7d",
)
KEYS = ["as_of_time", "user_id", "item_id"]


@dataclass(frozen=True)
class PurchaseModel:
    """Carry one fitted transform, classifier, probability mapping and operating point.

    Attributes:
        transform: Imputer and standardization fitted exclusively on training rows.
        classifier: Natural-distribution logistic classifier.
        mapping: Validated sigmoid slope and intercept, or None for raw scores.
        threshold: F1 threshold chosen using validation decision users.
        available_from: Earliest prediction time after all validation labels matured.
    """

    transform: Pipeline
    classifier: LogisticRegression
    mapping: dict[str, float] | None
    threshold: float
    available_from: pd.Timestamp


def _matrix(rows: pd.DataFrame) -> np.ndarray:
    """Return the ordered float32 matrix after checking keys and historical boundaries.

    Args:
        rows: One snapshot containing the sixteen prior features plus identity.

    Returns:
        C-contiguous feature matrix, preserving missing ratios.
    """
    fields = [*KEYS, "pair_source_max_event_time", *FEATURES]
    if not rows.columns.is_unique or not set(fields).issubset(rows):
        raise ValueError("Incomplete or ambiguous candidate schema")
    if rows[KEYS].isna().any().any() or rows.duplicated(KEYS).any():
        raise ValueError("Missing or duplicate candidate keys")
    anchor = pd.to_datetime(rows["as_of_time"], errors="raise")
    latest = pd.to_datetime(rows["pair_source_max_event_time"], errors="raise")
    if anchor.dt.tz is not None or latest.dt.tz is not None:
        raise ValueError("Use source-calendar timestamps without a timezone")
    if not rows.empty and (
        anchor.nunique() != 1
        or not (anchor == anchor.dt.normalize()).all()
        or not ((latest >= anchor - WEEK) & (latest < anchor)).all()
    ):
        raise ValueError("Features must belong to one prior seven-day window")
    matrix = np.ascontiguousarray(rows[list(FEATURES)].to_numpy(), dtype=np.float32)
    if np.any((matrix < 0) | (matrix > 1)):
        raise ValueError("Historical ratios must be missing or in [0, 1]")
    return matrix


def _outcomes(rows: pd.DataFrame) -> tuple[np.ndarray, pd.Timestamp]:
    """Require both observed classes and the specified nonoverlapping seven-day labels.

    Args:
        rows: Labeled, nonempty output of build_samples.

    Returns:
        Binary outcome vector and cutoff.
    """
    if rows.empty or not {"label_start", "label_end_exclusive", "target"}.issubset(
        rows
    ):
        raise ValueError("Expected mature binary purchase labels")
    cutoff = pd.Timestamp(rows["as_of_time"].iloc[0])
    target = rows["target"]
    if (
        not target.isin([0, 1]).all()
        or target.nunique() != 2
        or not pd.to_datetime(rows["label_start"]).eq(cutoff).all()
        or not pd.to_datetime(rows["label_end_exclusive"]).eq(cutoff + WEEK).all()
    ):
        raise ValueError("Invalid seven-day label interval or missing class")
    return target.to_numpy(dtype=np.int8), cutoff


def _decision(
    raw: np.ndarray, target: np.ndarray, users: pd.Series
) -> tuple[dict[str, float] | None, float]:
    """Select a probability mapping and threshold on separate validation users.

    Args:
        raw: Positive-class scores in validation order.
        target: Mature validation outcomes.
        users: Corresponding stable user keys.

    Returns:
        Optional monotone calibration and frozen decision threshold.
    """
    fit = calibration_mask(users)
    decision = ~fit
    if len(np.unique(target[decision])) != 2:
        raise ValueError("Decision users need both validation outcome classes")
    selected = None
    values = raw[decision]
    mapping = optional_sigmoid(raw, target, fit)
    if mapping is not None:
        alternative = calibrated(values, mapping)
        if np.mean((alternative - target[decision]) ** 2) < np.mean(
            (values - target[decision]) ** 2
        ):
            selected, values = mapping, alternative
    return selected, validation_f1_threshold(target[decision], values)


def train(train_rows: pd.DataFrame, validation_rows: pd.DataFrame) -> PurchaseModel:
    """Fit the natural baseline, then freeze calibration and threshold on later users.

    Args:
        train_rows: Natural labeled candidates at a mature training cutoff.
        validation_rows: Natural later candidates with complete observation.

    Returns:
        Reusable model whose earliest permitted scoring date follows validation.
    """
    x_train, x_valid = _matrix(train_rows), _matrix(validation_rows)
    y_train, first = _outcomes(train_rows)
    y_valid, valid = _outcomes(validation_rows)
    if first + WEEK > valid:
        raise ValueError("Training labels overlap the validation cutoff")
    transform = historical_transform()
    classifier = LogisticRegression(
        C=1.0, solver="lbfgs", max_iter=300, tol=0.0001, class_weight={0: 1.0, 1: 1.0}
    )
    with threadpool_limits(limits=1):
        classifier.fit(transform.fit_transform(x_train), y_train)
        if int(classifier.n_iter_[0]) >= 300:
            raise ValueError("Training did not converge")
        scores = classifier.predict_proba(transform.transform(x_valid))[:, 1]
        mapping, threshold = _decision(
            np.asarray(scores, dtype=float), y_valid, validation_rows["user_id"]
        )
    return PurchaseModel(transform, classifier, mapping, threshold, valid + WEEK)


def predict(model: PurchaseModel, rows: pd.DataFrame) -> pd.DataFrame:
    """Score one snapshot in input order, using only the frozen prior-feature list.

    Args:
        model: Trained model with mature calibration and threshold.
        rows: Output of build_features or an equivalent checked historical frame.

    Returns:
        Candidate keys, raw probability, selected probability and binary decision.
    """
    matrix = _matrix(rows)
    output = rows[KEYS].copy()
    raw = np.empty(0, dtype=float)
    if len(rows):
        if pd.Timestamp(rows["as_of_time"].iloc[0]) < model.available_from:
            raise ValueError("Prediction cutoff precedes validation label maturity")
        raw = np.asarray(
            model.classifier.predict_proba(model.transform.transform(matrix))[:, 1],
            dtype=float,
        )
    scores = calibrated(raw, model.mapping) if model.mapping is not None else raw
    output["raw_probability"] = raw
    output["probability"] = scores
    output["selected"] = scores >= model.threshold
    return output
