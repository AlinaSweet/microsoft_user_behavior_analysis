"""Run a complete purchase-model example using only deterministic synthetic events."""

import csv
import json
from datetime import date
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib  # type: ignore[import-untyped]

from user_behavior_analysis.api.purchase import build_features
from user_behavior_analysis.api.purchase import build_samples
from user_behavior_analysis.api.purchase import open_events
from user_behavior_analysis.api.purchase import predict
from user_behavior_analysis.api.purchase import train

START = date(2025, 1, 1)


def write_demo_csv(path: Path) -> None:
    """Write a synthetic four-week log with uneven repeat-item preferences.

    Args:
        path: New CSV destination in the caller's temporary directory.
    """
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            ["time", "user_id", "item_id", "item_category", "behavior_type"]
        )
        for day in range(28):
            stamp = (START + timedelta(days=day)).isoformat()
            for user in range(80):
                for item in range(4):
                    values = [str(user), str(item), str(item % 2)]
                    writer.writerow([stamp + " 08", *values, "1"])
                    if item == user % 4 and (user + day) % 3 == 0:
                        writer.writerow([stamp + " 12", *values, "3"])
                    if (item == user % 4 and (user + day) % 4 == 0) or (
                        (user * 13 + item * 7 + day) % 41 == 0
                    ):
                        writer.writerow([stamp + " 19", *values, "4"])


def main() -> int:
    """Train, persist and score an unlabeled cutoff from the example file.

    Returns:
        Zero after reporting aggregate, synthetic results.
    """
    with TemporaryDirectory(prefix="purchase-example-") as scratch:
        folder = Path(scratch)
        csv_path = folder / "events.csv"
        write_demo_csv(csv_path)
        with open_events(csv_path, START, date(2025, 1, 29)) as log:
            training = build_samples(log, date(2025, 1, 8))
            validation = build_samples(log, date(2025, 1, 15))
            model = train(training, validation)
            artifact = folder / "purchase.joblib"
            joblib.dump(model, artifact)
            candidates = build_features(log, date(2025, 1, 29))
            scored = predict(joblib.load(artifact), candidates)
        print(
            json.dumps(
                {
                    "synthetic": True,
                    "candidates": len(scored),
                    "selected": int(scored["selected"].sum()),
                    "threshold": model.threshold,
                },
                sort_keys=True,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
