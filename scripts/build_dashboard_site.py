"""Build GitHub Pages from checked public aggregates without local data."""

import argparse
import json
from pathlib import Path

from user_behavior_analysis.service.dashboard_publication import MODEL_REPORT
from user_behavior_analysis.service.dashboard_publication import build_site
from user_behavior_analysis.service.ranking_publication import RANKING_REPORT


def main() -> None:
    """Build the published or locally reproduced version of both dashboards."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-report", default=MODEL_REPORT)
    parser.add_argument("--ranking-report", default=RANKING_REPORT)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    print(
        json.dumps(
            build_site(root, args.model_report, args.ranking_report), ensure_ascii=False
        )
    )


if __name__ == "__main__":
    main()
