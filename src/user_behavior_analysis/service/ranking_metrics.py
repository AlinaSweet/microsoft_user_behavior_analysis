"""Evaluate rare-event ranking, reliability and paired user-level uncertainty."""

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score  # type: ignore[import-untyped]

from user_behavior_analysis.service.validation_metrics import probability_metrics
from user_behavior_analysis.service.wide_contracts import require_contract

REPEATS = 800
SEED = 20261201


def reliability(target: np.ndarray, scores: np.ndarray) -> list[dict[str, Any]]:
    """Measure reliability in up to ten equal-frequency bins, keeping ties together.

    Args:
        target: Natural binary outcomes in row order.
        scores: Aligned probabilities.

    Returns:
        Nonempty bins with counts, average probabilities and observed frequencies.
    """
    edges = np.unique(np.quantile(scores, np.arange(1, 10) / 10))
    bins = np.searchsorted(edges, scores, side="right")
    counts = np.bincount(bins, minlength=len(edges) + 1)
    hits = np.bincount(bins, weights=target, minlength=len(counts))
    sums = np.bincount(bins, weights=scores, minlength=len(counts))
    return [
        {
            "bin": i + 1,
            "rows": int(n),
            "positives": int(hits[i]),
            "observed": float(hits[i] / n),
            "predicted": float(sums[i] / n),
        }
        for i, n in enumerate(counts)
        if n
    ]


def evaluate_ranking(
    target: np.ndarray, scores: np.ndarray, threshold: float, prior: float
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Evaluate raw prevalence, comparable-prior AP and fixed-budget top precision.

    Args:
        target: Observed binary outcomes for the same seven-day horizon.
        scores: Frozen model probabilities.
        threshold: Operating point chosen on prior validation users.
        prior: Training positive fraction used for prior-standardized AP.

    Returns:
        Summary metrics and decile reliability evidence for this candidate universe.
    """
    require_contract(
        bool(
            np.isfinite(scores).all()
            and np.min(scores) >= 0
            and np.max(scores) <= 1
            and 0 < target.sum() < len(target)
        ),
        "Need aligned finite probabilities and both outcome classes",
    )
    metrics = probability_metrics(target, scores, threshold)
    rate = float(target.mean())
    bins = reliability(target, scores)
    weight = np.where(target == 1, prior / rate, (1 - prior) / (1 - rate))
    k = max(1, int(np.ceil(len(scores) * 0.01)))
    boundary = np.partition(scores, len(scores) - k)[-k]
    above, ties = scores > boundary, scores == boundary
    expected = target[above].sum() + (k - above.sum()) * target[ties].mean()
    fixed = scores >= 0.5
    default_hits = int(target[fixed].sum())
    metrics.update(
        default_half_alerts=int(fixed.sum()),
        default_half_recall=default_hits / int(target.sum()),
        default_half_f1=2 * default_hits / (int(fixed.sum()) + int(target.sum())),
        mean_probability=float(scores.mean()),
        calibration_gap=float(scores.mean() - rate),
        ece10=sum(row["rows"] * abs(row["predicted"] - row["observed"]) for row in bins)
        / len(target),
        brier_skill=float(1 - metrics["brier_score"] / (rate * (1 - rate))),
        ap_lift=metrics["average_precision"] / rate,
        ap_at_train_prior=float(
            average_precision_score(target, scores, sample_weight=weight)
        ),
        top_one_percent_precision=float(expected / k),
        top_one_percent_recall=float(expected / target.sum()),
    )
    return metrics, bins


def _replicates(
    target: np.ndarray, scores: np.ndarray, users: np.ndarray, draws: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Compute tie-exact weighted AP and Brier for identical cluster draws.

    Args:
        target: Both-class outcomes.
        scores: Aligned scores with possible ties.
        users: Consecutive user codes in input order.
        draws: Bootstrap multiplicities by replicate and user.

    Returns:
        Paired AP and Brier samples. A one-class AP replicate is undefined.
    """
    order = np.argsort(-scores, kind="stable")
    negative_scores = -scores[order]
    positive = target[order] == 1
    values, groups = np.unique(negative_scores[positive], return_inverse=True)
    ends = np.searchsorted(negative_scores, values, side="right")
    starts = np.r_[0, ends[:-1]]
    ranked_users = users[order]
    buyers = ranked_users[positive]
    ranked_users = ranked_users[: ends[-1]]
    counts = np.bincount(users)
    errors = np.bincount(users, weights=np.square(scores - target))
    brier = (draws @ errors) / (draws @ counts)
    ap = np.full(len(draws), np.nan)
    for i, weights in enumerate(draws):
        hits = np.bincount(groups, weights=weights[buyers], minlength=len(values))
        total = np.cumsum(np.add.reduceat(weights[ranked_users], starts))
        if 0 < hits.sum() < weights @ counts:
            precision = np.divide(
                np.cumsum(hits), total, out=np.zeros_like(hits), where=total > 0
            )
            ap[i] = np.dot(hits, precision) / hits.sum()
    return ap, brier


def paired_intervals(
    target: np.ndarray,
    probabilities: dict[str, np.ndarray],
    users: pd.Series,
    reference: str,
) -> dict[str, dict[str, float]]:
    """Pair resamples across models, preserving all rows of each sampled user.

    Args:
        target: Seven-day outcomes shared by every contender.
        probabilities: Frozen calibrated or raw probabilities by contender.
        users: One ID per row on this one cutoff.
        reference: Comparator present in probabilities.

    Returns:
        Point differences and two-sided 95% intervals; extra one-sided AP bounds
        control three validation challenges with a Bonferroni correction.
    """
    codes, unique = pd.factorize(users, sort=True)
    count = len(unique)
    rng = np.random.default_rng(SEED)
    draws = np.stack(
        [
            np.bincount(rng.integers(0, count, count), minlength=count)
            for _ in range(REPEATS)
        ]
    ).astype(np.int32)
    estimates = {
        key: _replicates(target, scores, codes, draws)
        for key, scores in probabilities.items()
    }
    result = {}
    for key, (ap, brier) in estimates.items():
        ap_diff = ap - estimates[reference][0]
        bs_diff = brier - estimates[reference][1]
        result[key] = {
            "ap_delta": float(
                average_precision_score(target, probabilities[key])
                - average_precision_score(target, probabilities[reference])
            ),
            "ap_lo": float(np.nanquantile(ap_diff, 0.025)),
            "ap_hi": float(np.nanquantile(ap_diff, 0.975)),
            "ap_lower_three_challenges": float(np.nanquantile(ap_diff, 0.05 / 3)),
            "brier_delta": float(
                np.mean(
                    np.square(probabilities[key] - target)
                    - np.square(probabilities[reference] - target)
                )
            ),
            "brier_lo": float(np.quantile(bs_diff, 0.025)),
            "brier_hi": float(np.quantile(bs_diff, 0.975)),
        }
    return result


def leave_one_day_out(
    days: pd.DataFrame, probabilities: dict[str, np.ndarray], prior: float
) -> list[dict[str, Any]]:
    """Re-evaluate frozen rankings after omitting each outcome date in turn.

    Args:
        days: Seven actual same-pair daily purchase flags on identical candidates.
        probabilities: Frozen seven-day scores shared across label sensitivities.
        prior: Fixed training prevalence for comparing ranking across outcomes.

    Returns:
        Six-day positive support and raw and common-prior AP for each omitted date.
    """
    require_contract(days.shape[1] == 7, "Expected seven individual outcome dates")
    frequency = days.sum(axis=1).to_numpy()
    rows = []
    for name in days.columns:
        target = (frequency - days[name].to_numpy(dtype=int)) > 0
        rate = float(target.mean())
        require_contract(0 < rate < 1, "Sensitivity needs both outcome classes")
        weight = np.where(target, prior / rate, (1 - prior) / (1 - rate))
        for model, scores in probabilities.items():
            rows.append(
                {
                    "omitted_date": name,
                    "strategy": model,
                    "rows": len(target),
                    "positives": int(target.sum()),
                    "positive_rate": rate,
                    "average_precision": float(average_precision_score(target, scores)),
                    "ap_at_train_prior": float(
                        average_precision_score(target, scores, sample_weight=weight)
                    ),
                }
            )
    return rows
