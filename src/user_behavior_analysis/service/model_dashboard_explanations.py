"""Summarize additive attributions for public plots without entity identifiers."""

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import pandas as pd

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.dao.traditional_repository import load_temporal_plan
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.service.ensemble_traditional import (
    export_traditional_scores,
)
from user_behavior_analysis.service.validation_metrics import explanation_rows
from user_behavior_analysis.service.wide_contracts import require_contract

FEATURE_LABELS = {
    "pair_user_key_share_7d": "用户历史记录中该商品占比",
    "pair_extra_same_key_share_7d": "该用户商品对的重复记录占比",
    "category_purchase_record_share_7d": "类目购买记录占比",
    "user_extra_same_key_share_7d": "用户重复记录占比",
    "pair_active_day_share_7d": "该用户商品对的活跃天数占比",
    "user_funnel_pv_to_cart_rate_7d": "用户浏览到加购比率",
    "user_funnel_fav_to_buy_rate_7d": "用户收藏到购买比率",
    "item_purchase_record_share_7d": "商品购买记录占比",
    "item_same_window_purchase_coverage_7d": "商品同期购买覆盖",
    "user_purchase_record_share_7d": "用户购买记录占比",
    "pair_purchase_record_share_7d": "该用户商品对的购买记录占比",
    "user_category_purchase_record_share_7d": "用户对该类目的购买记录占比",
    "user_active_day_share_7d": "用户活跃天数占比",
    "item_active_day_share_7d": "商品活跃天数占比",
    "user_top_category_key_share_7d": "用户最常交互类目占比",
    "user_category_key_share_7d": "用户对该类目的记录占比",
}


def _aggregate_reports(settings: dict[str, Any]) -> dict[str, Any]:
    """Read the existing DIN and LR explanations from fingerprinted 3.4 reports.

    Args:
        settings: Exact ensemble catalog path.

    Returns:
        DIN grouped absolute attribution and standardized coefficient evidence.
    """
    catalog = read_json_object(project_output_path(settings["ensemble_catalog"]))
    reports = {Path(entry["path"]).name: entry for entry in catalog["reports"]}
    return {
        stem: pd.read_csv(verify_registered_file(reports[stem + ".csv"])).to_dict(
            "records"
        )
        for stem in ("din_shap", "logistic_coefficients")
    }


def _local_cases(
    frame: pd.DataFrame, shap: np.ndarray, bias: np.ndarray, labels: list[str]
) -> list[dict[str, Any]]:
    """Select representative examples with attributions and no identity fields.

    Args:
        frame: Historical case cohort indicators, aligned with attributions.
        shap: TreeSHAP logit contributions.
        bias: TreeSHAP base margin for each case.
        labels: Display names in model column order.

    Returns:
        At most one representative example per supported group.
    """
    slices = (
        (
            "高价值已见用户",
            frame["seen_user"] & frame["user_rf_segment"].eq("high_value_proxy"),
        ),
        ("训练未见用户", ~frame["seen_user"]),
        ("风险代理用户", frame["user_rf_segment"].eq("at_risk_proxy")),
    )
    output = []
    for name, mask in slices:
        rows = np.flatnonzero(mask.to_numpy())
        if rows.size == 0:
            output.append({"label": name, "available": False})
            continue
        row = rows[len(rows) // 2]
        contribution = shap[row]
        ordering = np.argsort(-np.abs(contribution), kind="stable")
        output.append(
            {
                "label": name,
                "available": True,
                "base_margin": round(float(bias[row]), 7),
                "margin": round(float(bias[row] + np.sum(contribution)), 7),
                "terms": [
                    [labels[i], round(float(contribution[i]), 7)] for i in ordering
                ],
            }
        )
    return output


def dashboard_explanations(
    settings: dict[str, Any], frame: pd.DataFrame
) -> dict[str, Any]:
    """Prepare TreeSHAP plots and reuse the exact 3.4 interpretation sample.

    Args:
        settings: Fingerprinted sampling, traditional, and ensemble catalogs.
        frame: Complete chronologically aligned candidate metadata.

    Returns:
        Distributions using within-case feature percentiles and anonymized examples.
    """
    config = read_json_object(Path("configs/stage3_advanced.json"))
    sampling = project_output_path(settings["sampling_catalog"])
    traditional = project_output_path(settings["traditional_catalog"])
    case_plan = (config["shap_cases"], config["seed"] + 4)
    with TemporaryDirectory() as directory:
        path = Path(directory) / "xgboost.npz"
        export_traditional_scores(sampling, traditional, "test", path, case_plan)
        with np.load(path, allow_pickle=False) as archive:
            values: np.ndarray = archive["xgb_values"]
            shap: np.ndarray = archive["xgb_shap"]
            bias: np.ndarray = archive["xgb_bias"]
            residual = float(archive["xgb_shap_error"])
    require_contract(
        bool(np.all(np.isfinite(bias + np.sum(shap, axis=1)))),
        "Expected finite attributions",
    )
    labels = [
        FEATURE_LABELS.get(name, name) for name in load_temporal_plan(sampling).features
    ]
    ranks = pd.DataFrame(values).rank(pct=True).to_numpy()
    ordering = np.argsort(-np.mean(np.abs(shap), axis=0), kind="stable")
    cases = frame.iloc[explanation_rows(frame["target"].to_numpy(), *case_plan)]
    signed = np.mean(shap, axis=0)
    return {
        "tree_cases": len(shap),
        "max_additive_error": residual,
        "beeswarm": [
            {
                "label": labels[i],
                "points": np.column_stack((np.take(shap, i, axis=1), ranks[:, i]))
                .round(6)
                .tolist(),
            }
            for i in ordering[:10]
        ],
        "direction": {
            "positive": [
                [labels[i], float(signed[i])]
                for i in np.argsort(-signed)
                if signed[i] > 0
            ][:10],
            "negative": [
                [labels[i], float(signed[i])]
                for i in np.argsort(signed)
                if signed[i] < 0
            ][:5],
        },
        "local": _local_cases(cases, shap, bias, labels),
        **_aggregate_reports(settings),
    }
