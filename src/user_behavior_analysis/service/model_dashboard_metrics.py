"""Prepare compact model diagnostics from natural held-out candidates."""

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss  # type: ignore[import-untyped]

from user_behavior_analysis.service.validation_metrics import prediction_metrics

COHORTS = {
    "high_value_proxy": "高价值代理",
    "potential_proxy": "潜力代理",
    "at_risk_proxy": "风险代理",
    "dormant_proxy": "沉睡代理",
    "activity_1": "低活跃",
    "activity_2": "中活跃",
    "activity_3": "高活跃",
    "unseen": "训练未见用户",
    "seen": "训练已见用户",
}
MODELS = {
    "stacking": "Stacking",
    "lightgbm_tuned": "LightGBM",
    "xgboost_tuned": "XGBoost",
    "logistic_regression_tuned": "逻辑回归",
    "gru_base": "GRU",
    "lstm_base": "LSTM",
    "din_base": "DIN",
}
K_VALUES = (5, 10, 20, 30, 50)


def _rank_curves(target: np.ndarray, probability: np.ndarray) -> dict[str, Any]:
    """Compute curves using exact tie groups and select representative plot points.

    Args:
        target: Binary outcomes sorted by decreasing probability.
        probability: Decreasing frozen model scores.

    Returns:
        Exact AUC/AP and compact ROC/PR points, where both classes exist.
    """
    positive = int(target.sum())
    negative = len(target) - positive
    if not positive or not negative:
        return {"roc_auc": None, "average_precision": None, "roc": [], "pr": []}
    last = np.r_[np.flatnonzero(probability[:-1] != probability[1:]), len(target) - 1]
    true = np.r_[0, np.cumsum(target)[last]]
    size = np.r_[0, last + 1]
    tpr = true / positive
    fpr = (size - true) / negative
    precision = np.divide(true, size, out=np.ones(len(size)), where=size > 0)
    rates = np.r_[np.geomspace(0.00001, 0.1, 15), np.linspace(0.1, 1, 27)]
    indexes = np.unique(
        np.clip(np.r_[0, np.searchsorted(fpr, rates), len(size) - 1], 0, len(size) - 1)
    )
    return {
        "roc_auc": float(np.trapezoid(tpr, fpr)),
        "average_precision": float(np.sum(np.diff(tpr) * precision[1:])),
        "roc": np.column_stack((fpr[indexes], tpr[indexes])).round(7).tolist(),
        "pr": np.column_stack((tpr[indexes], precision[indexes])).round(7).tolist(),
    }


def _threshold_grid(probability: np.ndarray, threshold: float) -> np.ndarray:
    """Cover both standard and rare-event operating thresholds.

    Args:
        probability: Decreasing probabilities across filtered candidates.
        threshold: The model's validation-frozen operating point.

    Returns:
        Unique ascending grid with the frozen threshold included.
    """
    return np.unique(
        np.r_[
            np.quantile(probability, [0.05, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99, 0.999]),
            np.arange(1, 10) / 10,
            threshold,
        ]
    )


def _calibration(probability: np.ndarray, target: np.ndarray) -> list[list[float]]:
    """Compare mean score and purchase rate in up to ten disjoint score bins.

    Args:
        probability: Decreasing scores for one scope and model.
        target: Aligned binary outcome for the selected time window.

    Returns:
        Score center, observed rate and support in ascending score order.
    """
    bounds = np.unique(np.quantile(probability, np.arange(1, 10) / 10))
    bins = np.searchsorted(bounds, probability, side="right")
    counts = np.bincount(bins, minlength=len(bounds) + 1)
    mean = np.bincount(bins, weights=probability, minlength=len(counts))
    hits = np.bincount(bins, weights=target, minlength=len(counts))
    return [
        [round(float(mean[i] / n), 7), round(float(hits[i] / n), 7), int(n)]
        for i, n in enumerate(counts)
        if n
    ]


def _operating(
    probability: np.ndarray, target: np.ndarray, threshold: float
) -> dict[str, Any]:
    """Compute frozen metrics and threshold sensitivity in one sorted profile.

    Args:
        probability: Decreasing model scores for the selected scope.
        target: Outcome in the same order.
        threshold: Model threshold previously chosen on chronological validation.

    Returns:
        Counts, probability error, and threshold, ranking and calibration traces.
    """
    size = len(target)
    positive = int(target.sum())
    grid = _threshold_grid(probability, threshold)
    selected = np.searchsorted(-probability, -grid, side="right")
    tp = np.r_[0, np.cumsum(target)][selected]
    precision = np.divide(tp, selected, out=np.zeros(len(grid)), where=selected > 0)
    recall = tp / max(positive, 1)
    f1 = np.divide(
        2 * tp,
        selected + positive,
        out=np.zeros(len(grid)),
        where=selected + positive > 0,
    )
    index = int(np.searchsorted(grid, threshold))
    true = int(tp[index])
    predicted = int(selected[index])
    tn = size - positive - predicted + true
    return {
        "rows": size,
        "positives": positive,
        "accuracy": (true + tn) / size,
        "precision": float(precision[index]),
        "recall": float(recall[index]) if positive else None,
        "f1": float(f1[index]),
        "log_loss": float(log_loss(target, probability, labels=[0, 1])),
        "threshold": threshold,
        "confusion": [tn, predicted - true, positive - true, true],
        "sensitivity": np.column_stack((grid, precision, recall, f1)).round(8).tolist(),
        "calibration": _calibration(probability, target),
        **_rank_curves(target, probability),
    }


@dataclass(frozen=True)
class _RankedUsers:
    """User and rank arrays shared by every outcome window."""

    order: np.ndarray
    code: np.ndarray
    counts: np.ndarray
    offset: np.ndarray
    rank: np.ndarray


def _user_ranking(frame: pd.DataFrame, probability: np.ndarray) -> _RankedUsers:
    """Sort a scoped candidate list once with ascending item ID for ties.

    Args:
        frame: Candidate keys in canonical order.
        probability: Aligned scores of one frozen model.

    Returns:
        Sorted positions, user codes, counts and one-based ranks.
    """
    user, _ = pd.factorize(frame["user_id"], sort=True)
    order = np.lexsort((frame["item_id"].to_numpy(), -probability, user))
    code = user[order]
    counts = np.bincount(code)
    offset = np.cumsum(counts) - counts
    rank = np.arange(len(order)) - offset[code] + 1
    return _RankedUsers(order, code, counts, offset, rank)


def _recommendation(
    ranking: _RankedUsers, target: np.ndarray
) -> list[list[float | None]]:
    """Compute macro Top-K metrics with explicit eligible user denominators.

    Args:
        ranking: Candidate ranks for the same filtered user lists.
        target: Outcome vector for the selected outcome period.

    Returns:
        K, precision, recall, MAP, all users and users with an eligible hit.
    """
    code, counts, rank = ranking.code, ranking.counts, ranking.rank
    y = target[ranking.order]
    relevant = np.bincount(code, weights=y)
    cumulative = np.r_[0, np.cumsum(y)]
    precision_at_hit = (cumulative[1:] - cumulative[ranking.offset[code]]) / rank * y
    valid = relevant > 0
    results: list[list[float | None]] = []
    users = len(counts)
    for k in K_VALUES:
        selected = rank <= k
        hits = np.bincount(code[selected], weights=y[selected], minlength=users)
        ap = np.bincount(
            code[selected], weights=precision_at_hit[selected], minlength=users
        )
        results.append(
            [
                k,
                round(float(np.mean(hits / np.minimum(counts, k))), 7),
                (
                    round(float(np.mean(hits[valid] / relevant[valid])), 7)
                    if valid.any()
                    else None
                ),
                (
                    round(float(np.mean(ap[valid] / np.minimum(relevant[valid], k))), 7)
                    if valid.any()
                    else None
                ),
                users,
                int(valid.sum()),
            ]
        )
    return results


def _masks(frame: pd.DataFrame) -> dict[str, pd.Series]:
    """Define pre-outcome RF, activity and training support groups.

    Args:
        frame: Full joined test metadata.

    Returns:
        Named masks for comparable candidate scopes.
    """
    return {
        **{name: frame["user_rf_segment"].eq(name) for name in list(COHORTS)[:4]},
        **{f"activity_{i}": frame["user_activity_level_7d"].eq(i) for i in (1, 2, 3)},
        "unseen": ~frame["seen_user"],
        "seen": frame["seen_user"],
    }


def _slices(
    frame: pd.DataFrame, model: str, threshold: float
) -> dict[str, list[dict[str, Any]]]:
    """Calculate directly comparable group and category diagnostic rows.

    Args:
        frame: All held-out candidates and aligned historical metadata.
        model: Frozen score column to examine.
        threshold: Model's validation operating point.

    Returns:
        User cohorts and product strata with natural support, AUC and recall.
    """
    support = frame["train_item_users"]
    product = {
        "训练未见商品": support.eq(0),
        "训练已见商品": support.gt(0),
        "长尾商品 · 1–2 位训练用户": support.between(1, 2),
        "腰部商品 · 3–19 位训练用户": support.between(3, 19),
        "热门商品 · 20 位以上训练用户": support.ge(20),
    }
    categories = frame["category_id"].value_counts().head(5).index
    product.update(
        {f"类目 {value}": frame["category_id"].eq(value) for value in categories}
    )
    result = {}
    for section, groups in (
        ("users", {COHORTS[key]: value for key, value in _masks(frame).items()}),
        ("products", product),
    ):
        rows = []
        for label, mask in groups.items():
            data = frame.loc[mask, ["target", model]]
            if data.empty:
                continue
            scores = prediction_metrics(
                data["target"].to_numpy(), data[model].to_numpy(), threshold
            )
            rows.append(
                {
                    "label": label,
                    **{
                        key: scores[key]
                        for key in ("rows", "positives", "roc_auc", "recall")
                    },
                }
            )
        result[section] = rows
    return result


def _profile(
    frame: pd.DataFrame, days: pd.DataFrame, model: str, threshold: float
) -> dict[str, Any]:
    """Evaluate the same frozen ranking against full-week and per-day labels.

    Args:
        frame: Scoped rows including weekly target and probabilities.
        days: Aligned individual day labels.
        model: One registered model.
        threshold: Exact validation threshold.

    Returns:
        Full diagnostic profiles, Top-K, and error descriptors across dates.
    """
    probability = frame[model].to_numpy(dtype=np.float64)
    order = np.argsort(-probability, kind="stable")
    ranking = _user_ranking(frame, probability)
    y = frame["target"].to_numpy()
    result = {}
    featured = [
        "user_event_count_7d",
        "pair_cart_key_count_7d",
        "pair_fav_key_count_7d",
        "user_category_count",
    ]
    for label, outcome in (
        ("week", y),
        *[(name, days[name].to_numpy()) for name in days],
    ):
        outcome = outcome.astype(np.int64)
        aggregate = _operating(probability[order], outcome[order], threshold)
        aggregate["top_k"] = _recommendation(ranking, outcome)
        decisions = probability >= threshold
        by_error = {
            "全部": np.ones(len(outcome), dtype=bool),
            "误报": decisions & (outcome == 0),
            "漏报": ~decisions & (outcome == 1),
        }
        aggregate["errors"] = [
            (
                [
                    name,
                    int(mask.sum()),
                    *[
                        round(float(item), 4)
                        for item in frame.loc[mask, featured].mean()
                    ],
                ]
                if mask.any()
                else [name, 0, *([None] * len(featured))]
            )
            for name, mask in by_error.items()
        ]
        result[str(label)] = aggregate
    return result


def dashboard_views(
    frame: pd.DataFrame, days: pd.DataFrame, thresholds: dict[str, float]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Generate linkable dashboard filters with bounded, aggregate payloads.

    Args:
        frame: Test candidates with frozen scores and historical metadata.
        days: Seven observable outcome days.
        thresholds: Exact thresholds selected previously on validation.

    Returns:
        Manifest of selectors and masked diagnostics with no event-level data.
    """
    # Compute the breadth of the full history before filtering a category.
    frame = frame.assign(
        user_category_count=frame.groupby("user_id")["category_id"].transform("nunique")
    )
    categories = sorted(frame["category_id"].value_counts().head(3).index.tolist())
    by_category = {str(value): frame["category_id"].eq(value) for value in categories}
    by_category["other"] = ~frame["category_id"].isin(categories)
    full = pd.Series(True, index=frame.index)
    views = {}
    scopes = {}
    for cohort, cohort_mask in {"all": full, **_masks(frame)}.items():
        for category, category_mask in {"all": full, **by_category}.items():
            mask = cohort_mask & category_mask
            if not mask.any():
                continue
            key = cohort + "__" + category
            scopes[key] = {"rows": int(mask.sum()), "file": key + ".json"}
            candidate = frame.loc[mask]
            outcomes = days.loc[mask]
            views[key] = {
                model: _profile(candidate, outcomes, model, threshold)
                for model, threshold in thresholds.items()
            }
    return {
        "cohorts": {"all": "全部用户", **COHORTS},
        "categories": {
            "all": "全部类目",
            **{str(value): "类目 " + str(value) for value in categories},
            "other": "其他类目合计",
        },
        "dates": list(days),
        "models": MODELS,
        "scopes": scopes,
        "segments": {
            model: _slices(frame, model, threshold)
            for model, threshold in thresholds.items()
        },
    }, views
