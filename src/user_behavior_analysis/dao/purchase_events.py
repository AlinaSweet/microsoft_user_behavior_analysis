"""Validate portable CSV input and materialize its hourly multiplicities."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from datetime import datetime
from datetime import time
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from user_behavior_analysis.service.validation import SOURCE_COLUMNS


@dataclass(frozen=True)
class EventHistory:
    """Describe normalized hourly data and the caller's complete observation interval.

    Attributes:
        parquet: Temporary hourly Parquet owned by the open_events context.
        start: First fully observed midnight, inclusive.
        end: First unobserved midnight, exclusive.
    """

    parquet: Path
    start: datetime
    end: datetime


def midnight(day: date) -> datetime:
    """Convert an explicit source-calendar date to naive midnight.

    Args:
        day: Business date in the same calendar as the source CSV.

    Returns:
        Midnight without timezone conversion.
    """
    if isinstance(day, datetime) or not isinstance(day, date):
        raise ValueError("Use a date without a time or timezone")
    return datetime.combine(day, time.min)


def _write_hourly(source: Path, log: EventHistory) -> None:
    """Validate identifiers, hours and codes before grouping identical records.

    Args:
        source: Unchanged raw project-format CSV.
        log: Temporary destination and declared observation interval.
    """
    with duckdb.connect(config={"threads": 2}) as db:
        raw = db.read_csv(str(source), header=True, all_varchar=True)
        if set(raw.columns) != set(SOURCE_COLUMNS) or len(raw.columns) != 5:
            raise ValueError("Expected the five source CSV fields")
        raw.create_view("raw_events")
        db.execute("""
            CREATE TABLE parsed AS SELECT user_id, item_id,
              item_category AS category_id,
              TRY_STRPTIME(time, '%Y-%m-%d %H') AS event_time, behavior_type,
              regexp_full_match(time, '[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}') AS hour_ok
            FROM raw_events
        """)
        invalid = db.execute(
            """
            SELECT count(*) FROM parsed WHERE NOT coalesce(
              hour_ok AND event_time >= ? AND event_time < ?
              AND behavior_type IN ('1','2','3','4')
              AND regexp_full_match(user_id, '[^[:space:][:cntrl:]]+')
              AND regexp_full_match(item_id, '[^[:space:][:cntrl:]]+')
              AND regexp_full_match(category_id, '[^[:space:][:cntrl:]]+'), false)
        """,
            [log.start, log.end],
        ).fetchone()
        if invalid and invalid[0]:
            raise ValueError(f"{invalid[0]} invalid or out-of-coverage event rows")
        db.sql("""
            SELECT user_id, item_id, category_id, event_time,
              behavior_type::UTINYINT AS behavior_type, count(*) AS raw_count
            FROM parsed GROUP BY ALL
        """).write_parquet(str(log.parquet), compression="zstd")


@contextmanager
def open_events(source: Path, start: date, end: date) -> Iterator[EventHistory]:
    """Open one read-only supplied CSV and retain a temporary normalized snapshot.

    Args:
        source: CSV with time, user_id, item_id, item_category and behavior_type.
        start: Inclusive first day covered by the extract.
        end: Exclusive first day outside observation, including quiet hours.

    Yields:
        Reusable normalized event source valid inside the calling context.

    Raises:
        ValueError: Invalid format, interval or row. Nothing is silently dropped.
        FileNotFoundError: The supplied CSV does not exist.
    """
    source = source.expanduser().resolve(strict=True)
    first, last = midnight(start), midnight(end)
    if last - first < timedelta(days=7):
        raise ValueError("Need at least seven complete observed days")
    with TemporaryDirectory(prefix="purchase-events-") as directory:
        log = EventHistory(Path(directory) / "hourly.parquet", first, last)
        _write_hourly(source, log)
        yield log
