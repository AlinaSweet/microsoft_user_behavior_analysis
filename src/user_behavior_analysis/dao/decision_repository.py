"""Read fingerprinted, chronologically aligned inputs for policy replay."""

from pathlib import Path
from typing import Any

import duckdb
import pandas as pd
import pyarrow.parquet as pq  # type: ignore[import-untyped]

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.dao.traditional_repository import load_temporal_plan
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.service.wide_audit import file_record
from user_behavior_analysis.service.wide_contracts import require_contract

KEYS = ["as_of_time", "user_id", "item_id"]
OUTCOME_KEYS = KEYS + ["target"]
MODEL_COLUMNS = {
    "traditional": ["logistic_regression_tuned", "xgboost_tuned", "lightgbm_tuned"],
    "deep": ["gru_base", "lstm_base", "din_base"],
    "ensemble": ["stacking"],
}


def _named_file(records: list[dict[str, Any]], name: str) -> Path:
    """Look up and verify exactly one canonical file in a registered group.

    Args:
        records: File fingerprints from an approved catalog.
        name: Expected basename or two-component suffix.

    Returns:
        Existing project-local file with matching bytes.
    """
    entries = [record for record in records if record["path"].endswith("/" + name)]
    require_contract(len(entries) == 1, "Missing or ambiguous artifact: " + name)
    return verify_registered_file(entries[0])


def _metadata(settings: dict[str, Any], anchor: str) -> pd.DataFrame:
    """Join candidate metadata to its historical, same-cutoff user features.

    Args:
        settings: Project-contained source catalog paths.
        anchor: One approved historical prediction cutoff.

    Returns:
        Candidate category, deterministic rule inputs, and group descriptors.
    """
    catalog = read_json_object(project_output_path(settings["feature_catalog"]))
    snapshot = next(
        entry for entry in catalog["snapshots"] if entry["anchor"] == anchor
    )
    pairs = pd.read_parquet(
        _named_file(snapshot["files"], "pair_features.parquet"),
        columns=KEYS
        + [
            "category_id",
            "pair_cart_key_count_7d",
            "pair_fav_key_count_7d",
            "source_max_event_time",
        ],
    )
    users = pd.read_parquet(
        _named_file(snapshot["files"], "user_features.parquet"),
        columns=KEYS[:2]
        + ["user_activity_level_7d", "user_rf_segment", "user_event_count_7d"],
    )
    require_contract(
        bool(
            pairs["as_of_time"].eq(pd.Timestamp(anchor)).all()
            and pairs["source_max_event_time"].lt(pd.Timestamp(anchor)).all()
        ),
        "Policy rule inputs must precede the cutoff",
    )
    return pairs.merge(users, how="left", on=KEYS[:2], validate="many_to_one")


def _daily_outcomes(
    settings: dict[str, Any], anchor: str, candidates: pd.DataFrame
) -> pd.DataFrame:
    """Attach the actual purchase dates of existing historical candidate pairs.

    Args:
        settings: Approved complete-record base catalog path.
        anchor: Start of the held-out seven-day outcome window.
        candidates: Candidate keys to which each day is joined.

    Returns:
        One boolean column per outcome date and the unchanged candidate row order.
    """
    manifest = read_json_object(project_output_path(settings["base_catalog"]))
    path = _named_file(manifest["files"], "key_hour/data.parquet")
    start = pd.Timestamp(anchor)
    with duckdb.connect() as connection:
        events = connection.execute(
            "SELECT DISTINCT user_id, item_id, CAST(event_time AS DATE) AS day "
            + "FROM read_parquet(?) WHERE behavior_type=4 "
            + "AND event_time >= ? AND event_time < ?",
            [str(path), start, start + pd.Timedelta(days=7)],
        ).df()
    flags = pd.DataFrame(index=candidates.index)
    keys = pd.MultiIndex.from_frame(candidates[KEYS[1:]])
    for day in pd.date_range(start, periods=7):
        purchased = events.loc[events["day"] == day, KEYS[1:]]
        flags[day.date().isoformat()] = keys.isin(pd.MultiIndex.from_frame(purchased))
    require_contract(
        bool(flags.any(axis=1).eq(candidates["target"]).all()),
        "Daily purchases do not reconcile with the seven-day labels",
    )
    return flags


def _model_scores(
    settings: dict[str, Any], source: dict[str, Any], labels: Any, prefix: str
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Check every test key and load each model's validation-frozen threshold.

    Args:
        settings: Relative catalog paths for all frozen score families.
        source: Exact sampling catalog fingerprint consumed by those families.
        labels: Arrow table with canonical chronological keys and target.
        prefix: Traditional, deep, or ensemble catalog family.

    Returns:
        Aligned probability columns and the matching thresholds.
    """
    catalog = read_json_object(project_output_path(settings[prefix + "_catalog"]))
    require_contract(
        catalog["status"] == "passed" and catalog["source_sampling_catalog"] == source,
        "Model scores came from a different sample",
    )
    names = MODEL_COLUMNS[prefix]
    predictions = pq.read_table(
        verify_registered_file(catalog["test_predictions"]),
        columns=OUTCOME_KEYS + names,
    )
    require_contract(
        predictions.select(OUTCOME_KEYS).equals(labels), "Test keys differ"
    )
    comparison = _named_file(catalog["reports"], "model_comparison.csv")
    scores = pd.read_csv(comparison, float_precision="round_trip")
    scores = scores.loc[scores["split"] == "test"].copy()
    if prefix == "traditional":
        scores["name"] = scores["family"] + "_" + scores["variant"]
    if prefix == "ensemble":
        scores["name"] = scores["model"]
    thresholds = scores.set_index("name")["threshold"]
    return predictions.select(names).to_pandas(), {
        name: float(thresholds.loc[name]) for name in names
    }


def read_decision_replay(
    settings: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, float], str]:
    """Read the full replay with metadata, outcomes and frozen model scores.

    Args:
        settings: Approved stage 3.5 source catalog paths.

    Returns:
        Candidate frame, day outcomes, decision thresholds and test cutoff.
    """
    sampling = project_output_path(settings["sampling_catalog"])
    plan = load_temporal_plan(sampling)
    anchor = plan.anchors["test"]
    labels = pq.read_table(
        verify_registered_file(plan.partitions["test"]["file"]), columns=OUTCOME_KEYS
    )
    candidates = labels.to_pandas()
    group = _metadata(settings, anchor)
    candidates = candidates.merge(group, on=KEYS, how="left", validate="one_to_one")
    require_contract(
        candidates[KEYS].equals(labels.select(KEYS).to_pandas())
        and candidates[group.columns.difference(KEYS)].notna().all().all(),
        "Past feature keys or candidate groups are incomplete",
    )
    train = pd.read_parquet(
        verify_registered_file(plan.partitions["train"]["file"]), columns=KEYS[1:]
    )
    candidates["seen_user"] = candidates["user_id"].isin(train["user_id"])
    item_support = train.groupby("item_id")["user_id"].nunique()
    candidates["train_item_users"] = candidates["item_id"].map(item_support).fillna(0)
    thresholds: dict[str, float] = {}
    sampling_record = file_record(sampling)
    for prefix in MODEL_COLUMNS:
        scores, options = _model_scores(settings, sampling_record, labels, prefix)
        candidates[scores.columns] = scores
        thresholds.update(options)
    return candidates, _daily_outcomes(settings, anchor, candidates), thresholds, anchor
