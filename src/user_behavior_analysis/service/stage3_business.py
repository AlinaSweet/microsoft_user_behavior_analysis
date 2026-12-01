"""Run the business replay and export bounded aggregates for the model dashboard."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.common.utils import write_json
from user_behavior_analysis.dao.decision_repository import read_decision_replay
from user_behavior_analysis.service.business_simulation import business_projection
from user_behavior_analysis.service.business_simulation import compare_policies
from user_behavior_analysis.service.model_dashboard_explanations import (
    dashboard_explanations,
)
from user_behavior_analysis.service.model_dashboard_metrics import dashboard_views
from user_behavior_analysis.service.wide_audit import file_record


def _compact(path: Path, data: dict[str, Any]) -> None:
    """Save bounded public aggregate data on one line for portable hashing.

    Args:
        path: New file inside the output directory.
        data: No-identifier aggregation with JSON-native finite values.
    """
    path.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n",
        encoding="utf-8",
    )


def run_stage3_business(settings: dict[str, Any]) -> None:
    """Verify sources, replay the test policies and publish the aggregate evidence.

    Args:
        settings: Reproduction configuration, including a new output directory.
    """
    output = project_output_path(settings["report_dir"])
    if output.exists():
        raise FileExistsError("Choose a new business report directory")
    planning = business_projection(settings)
    frame, days, thresholds, anchor = read_decision_replay(settings)
    summary = {
        "status": "passed",
        "evidence": "organic historical ranking replay",
        "cutoff": anchor,
        "label_days": list(days),
        "history_rule": "cart key count, favorite key count, recency, item ID",
        "replay": compare_policies(frame, settings["seed"]),
        "planning": planning,
        "sources": {
            name: file_record(project_output_path(value))
            for name, value in settings.items()
            if name.endswith("_catalog")
        },
    }
    print(f"Business replay passed for {len(frame):,} candidates", flush=True)
    explanations = dashboard_explanations(settings, frame)
    manifest, views = dashboard_views(frame, days, thresholds)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".business-") as directory:
        staging = Path(directory) / "results"
        staging.mkdir()
        write_json(staging / "audit.json", summary)
        (staging / "views").mkdir()
        for name, data in views.items():
            rel = "views/" + name + ".json"
            _compact(staging / rel, data)
            manifest["scopes"][name].update(
                {
                    "file": rel,
                    "sha256": file_record(staging / rel)["sha256"],
                }
            )
        manifest.update(
            {
                "cutoff": anchor,
                "explanations": explanations,
                "replay": summary["replay"],
                "planning": planning,
            }
        )
        write_json(staging / "dashboard.json", manifest)
        staging.rename(output)
