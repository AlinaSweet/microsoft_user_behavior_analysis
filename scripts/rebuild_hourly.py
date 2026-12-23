"""Rebuild hour-of-first-view conversion for all frozen dashboard selections."""

import argparse
import json
from pathlib import Path

from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.models.dashboard_models import DashboardFilter
from user_behavior_analysis.service.dashboard_publication import MANIFEST
from user_behavior_analysis.service.interactive_eda import query_dashboard


def main() -> None:
    """Reconcile each recalculated funnel with the saved weekly aggregates.

    Raises:
        ValueError: A baseline population or funnel total changed.
        FileExistsError: The requested evidence file already exists.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = project_output_path(parser.parse_args().output)
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((PROJECT_ROOT / MANIFEST).read_text(encoding="utf-8"))
    hours = {}
    for view in manifest["views"]:
        source = project_output_path(view["path"])
        previous = json.loads(source.read_text(encoding="utf-8"))
        actual = query_dashboard(DashboardFilter(**view["filters"]))
        counts = actual["funnel"]
        rows = counts.pop("by_hour")
        if counts != previous["funnel"] or actual["overview"] != previous["overview"]:
            raise ValueError("Funnel or coverage changed for " + view["label"])
        hours[view["sha256"]] = rows
        print(view["label"], len(rows), flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(hours, stream, separators=(",", ":"))
        stream.write("\n")


if __name__ == "__main__":
    main()
