"""Share a single strictly historical feature query between review and inference."""

from datetime import date
from datetime import datetime
from datetime import timedelta
from importlib.resources import files

import duckdb
import pandas as pd

from user_behavior_analysis.dao.purchase_events import EventHistory
from user_behavior_analysis.dao.purchase_events import midnight
from user_behavior_analysis.service.feature_funnels import funnel_features

WEEK = timedelta(days=7)


def register_prior_candidates(db: duckdb.DuckDBPyConnection) -> None:
    """Expose the canonical sixteen history-only ratios as a connection-local view.

    Args:
        db: Snapshot connection providing week_history and user_funnel.
    """
    query = files("user_behavior_analysis").joinpath(
        "assets/purchase/prior_features.sql"
    )
    db.execute("CREATE TEMP VIEW prior_candidates AS " + query.read_text("utf-8"))


def _snapshot(log: EventHistory, anchor: datetime, labeled: bool) -> pd.DataFrame:
    """Build candidates before optionally attaching mature purchase outcomes.

    Args:
        log: Open and validated hourly source.
        anchor: Exclusive upper bound for every model feature.
        labeled: Require a complete future week and attach its purchase indicator.

    Returns:
        One row for each historical user-item pair in deterministic key order.
    """
    if (
        anchor - WEEK < log.start
        or anchor + (WEEK if labeled else timedelta()) > log.end
    ):
        raise ValueError("Incomplete observation window for the requested cutoff")
    with duckdb.connect(config={"threads": 2}) as db:
        db.read_parquet(str(log.parquet)).create_view("all_keys")
        db.execute(
            "CREATE TEMP TABLE history AS SELECT *,event_time::DATE AS event_date "
            + "FROM all_keys WHERE event_time >= ? AND event_time < ?",
            [anchor - WEEK, anchor],
        )
        ambiguous = db.execute(
            "SELECT 1 FROM history GROUP BY item_id "
            + "HAVING count(DISTINCT category_id)>1 LIMIT 1"
        ).fetchone()
        if ambiguous:
            raise ValueError("A historical item has conflicting categories")
        db.execute("CREATE TEMP VIEW week_history AS SELECT * FROM history")
        funnel_features(db, {"start_7": anchor - WEEK})
        register_prior_candidates(db)
        query = "SELECT $anchor::TIMESTAMP AS as_of_time, p.user_id, p.item_id, "
        query += "p.latest AS pair_source_max_event_time, "
        query += "p.* EXCLUDE (user_id,item_id,category_id,latest)"
        parameters = {"anchor": anchor}
        if labeled:
            sources = """
                , $anchor::TIMESTAMP AS label_start,
                $end::TIMESTAMP AS label_end_exclusive,
                (b.item_id IS NOT NULL)::TINYINT AS target FROM prior_candidates p
                LEFT JOIN (SELECT DISTINCT user_id,item_id FROM all_keys
                  WHERE behavior_type=4 AND event_time >= $anchor AND event_time < $end
                ) b USING(user_id,item_id)
            """
            parameters["end"] = anchor + WEEK
        else:
            sources = " FROM prior_candidates p"
        return db.execute(
            query + sources + " ORDER BY p.user_id,p.item_id", parameters
        ).df()


def build_features(log: EventHistory, cutoff: date) -> pd.DataFrame:
    """Compute deployable prior features even when no future labels are available.

    Args:
        log: Dataset returned by open_events.
        cutoff: First unobserved day for this prediction.

    Returns:
        Identity, latest historical hour and sixteen numerical feature columns.
    """
    return _snapshot(log, midnight(cutoff), False)


def build_samples(log: EventHistory, cutoff: date) -> pd.DataFrame:
    """Add binary seven-day purchase outcomes to a historical candidate snapshot.

    Args:
        log: Dataset returned by open_events with complete follow-up coverage.
        cutoff: Start of the prediction horizon.

    Returns:
        Historical features with separate target and explicit label boundaries.
    """
    return _snapshot(log, midnight(cutoff), True)
