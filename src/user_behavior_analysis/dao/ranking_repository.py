"""Rebuild the historical candidate features and mature outcomes at shifted cutoffs."""

from dataclasses import replace
from datetime import datetime
from datetime import timedelta
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.dao.feature_repository import export_relation
from user_behavior_analysis.dao.feature_repository import feature_connection
from user_behavior_analysis.dao.feature_repository import load_feature_settings
from user_behavior_analysis.dao.feature_repository import require_result_row
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.models.traditional_models import TemporalPlan
from user_behavior_analysis.service.feature_funnels import funnel_features
from user_behavior_analysis.service.feature_sequences import export_sequence_inputs
from user_behavior_analysis.service.feature_snapshots import create_history_view
from user_behavior_analysis.service.purchase_features import register_prior_candidates
from user_behavior_analysis.service.wide_contracts import identifier
from user_behavior_analysis.service.wide_contracts import require_contract


def verify_base(path: Path) -> dict[str, Any]:
    """Validate the observed hourly keys against their registered source.

    Args:
        path: Current complete-record base catalog.

    Returns:
        Verified hourly file fingerprint and observed time bounds.
    """
    base = read_json_object(path)
    records = [r for r in base["files"] if r["path"].endswith("/key_hour/data.parquet")]
    require_contract(len(records) == 1, "Expected one hourly source")
    source = verify_registered_file(records[0])
    with duckdb.connect() as db:
        first, last = require_result_row(
            db.execute(
                "SELECT min(event_time), max(event_time) FROM read_parquet(?)",
                [str(source)],
            ).fetchone()
        )
    return {
        "file": records[0],
        "start": first.isoformat(),
        "end_exclusive": (last + timedelta(hours=1)).isoformat(),
    }


def rebuild_cutoff(
    base: dict[str, Any], cutoff: str, scratch: Path, sequences: bool
) -> dict[str, Any]:
    """Generate only the inputs used by the frozen classifiers at a mature origin.

    Args:
        base: Verified hourly artifact and inclusive/exclusive observation bounds.
        cutoff: Midnight prediction date with seven complete days on each side.
        scratch: Isolated temporary work directory inside the checkout.
        sequences: Also export the registered 30-day sequence representation.

    Returns:
        Cutoff, window bounds, candidate support and observed first purchase dates.
    """
    anchor = datetime.fromisoformat(cutoff)
    end = anchor + timedelta(days=7)
    start = anchor - timedelta(days=7)
    require_contract(
        datetime.fromisoformat(base["start"]) <= start
        and end <= datetime.fromisoformat(base["end_exclusive"]),
        "Incomplete feature or label window",
    )
    settings = replace(
        load_feature_settings(
            Path("configs/feature_system.json"), require_sources=False
        ),
        output_dir=scratch,
        base_dir=project_output_path(base["file"]["path"]).parents[1],
    )
    folder = scratch / "snapshots" / cutoff
    with feature_connection(settings) as connection:
        history = create_history_view(connection, settings, cutoff)
        require_contract(
            datetime.fromisoformat(history["last_event_time"]) < anchor,
            "Future event in feature history",
        )
        connection.execute(
            "CREATE TABLE week_history AS SELECT * FROM history WHERE event_time >= ?",
            [start],
        )
        funnel_features(connection, history["parameters"])
        register_prior_candidates(connection)
        query = project_output_path("sql/review/temporal_candidates.sql").read_text(
            encoding="utf-8"
        )
        candidates = folder / "candidates.parquet"
        connection.execute("SET preserve_insertion_order = true")
        export_relation(connection, query, candidates, {"anchor": anchor, "end": end})
        if sequences:
            export_sequence_inputs(connection, settings, cutoff, history["parameters"])
        connection.read_parquet(str(candidates)).create_view("candidates")
        rows, unique, users, positive, latest = require_result_row(
            connection.execute(
                "SELECT count(*), count(DISTINCT (user_id,item_id)),"
                + " count(DISTINCT user_id),"
                + " sum(target), max(latest) FROM candidates"
            ).fetchone()
        )
        require_contract(
            rows == unique and 0 < positive < rows and latest < anchor,
            "Invalid candidate support or feature time",
        )
        days = dict(
            connection.execute(
                "SELECT CAST(first_purchase AS VARCHAR),count(*) FROM candidates "
                + "WHERE target=1 GROUP BY first_purchase ORDER BY first_purchase"
            ).fetchall()
        )
    return {
        "cutoff": cutoff,
        "label_end_exclusive": end.date().isoformat(),
        "rows": rows,
        "users": users,
        "positives": positive,
        "positive_rate": positive / rows,
        "latest_history_event": latest.isoformat(),
        "first_purchase_counts": days,
    }


def check_reference(plan: TemporalPlan, split: str, candidates: Path) -> None:
    """Compare every key, label and model input with the corresponding official split.

    Args:
        plan: Verified original sample contract and input order.
        split: Registered temporal split to replay.
        candidates: Reconstructed local file sorted by user and item.
    """
    path = verify_registered_file(plan.partitions[split]["file"])
    compare = [
        "a.target IS DISTINCT FROM b.target",
        "a.latest IS DISTINCT FROM b.pair_source_max_event_time",
    ]
    for field in plan.features:
        col = identifier(field)
        compare.append(f"a.{col}::FLOAT IS DISTINCT FROM b.{col}::FLOAT")
    with duckdb.connect() as db:
        mismatch = require_result_row(
            db.execute(
                "SELECT count(*) FROM read_parquet(?) a FULL JOIN read_parquet(?) b "
                + "USING (user_id,item_id) WHERE a.user_id IS NULL "
                + "OR b.user_id IS NULL OR "
                + " OR ".join(compare),
                [str(candidates), str(path)],
            ).fetchone()
        )[0]
    require_contract(mismatch == 0, f"{split}: {mismatch} rebuilt rows differ")


def validation_users(plan: TemporalPlan) -> pd.Series:
    """Read validation user IDs in the canonical partition order.

    Args:
        plan: Registered natural time partition.

    Returns:
        One historical user ID aligned with each validation candidate.
    """
    path = verify_registered_file(plan.partitions["validation"]["file"])
    return pd.read_parquet(path, columns=["user_id"])["user_id"]
