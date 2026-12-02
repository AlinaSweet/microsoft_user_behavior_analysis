"""Reassess the purchase models across rolling cutoffs and calibration policies."""

import argparse
from pathlib import Path

from user_behavior_analysis.service.stage3_ranking_review import run_ranking_review


def main() -> int:
    """Produce the ranking and calibration review from registered local models.

    Returns:
        Zero when all original-cutoff parity and time-boundary checks pass.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, default=Path("configs/stage3_business.json")
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run_ranking_review(args.config, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
