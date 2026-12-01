"""Replay the two business policies and export model dashboard evidence."""

import argparse
from pathlib import Path

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.service.stage3_business import run_stage3_business


def main() -> None:
    """Execute 3.5 from a project-contained configuration."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, default=Path("configs/stage3_business.json")
    )
    args = parser.parse_args()
    run_stage3_business(read_json_object(project_output_path(str(args.config))))


if __name__ == "__main__":
    main()
