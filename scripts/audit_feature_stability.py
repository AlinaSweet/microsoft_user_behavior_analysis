"""Reconcile frozen input coverage and label associations across mature cutoffs."""

import argparse
from typing import Any

import numpy as np
import pandas as pd

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.common.utils import write_json
from user_behavior_analysis.dao.validation_repository import iter_sample_frames
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.service.wide_audit import file_record
from user_behavior_analysis.service.wide_contracts import require_contract

SUPPORT_FLAGS = {"svd": "pair_svd_available", "cooccurrence": "pair_cooc_graph_known"}
METADATA = [
    "target",
    "user_activity_level_7d",
    "user_lifecycle_state",
    *SUPPORT_FLAGS.values(),
]


def _training_bins(
    parts: list[dict[str, Any]], names: list[str]
) -> dict[str, np.ndarray | dict[str, int]]:
    """Freeze training-only bins using row-order-independent user-item hashes.

    Args:
        parts: Verified training candidate partitions in canonical order.
        names: Frozen numeric source features in dictionary order.

    Returns:
        Per-feature numeric edges or frequent categories for contingency tables.
    """
    frames = []
    keys = ["user_id", "item_id"]
    for frame in iter_sample_frames(parts, keys + names):
        hashes = pd.util.hash_pandas_object(
            frame[keys].astype("string[python]"), index=False
        )
        frames.append(frame.loc[hashes.mod(11).eq(0), names])
    sample = pd.concat(frames)
    bins: dict[str, np.ndarray | dict[str, int]] = {}
    for name in names:
        column = sample[name]
        if not pd.api.types.is_numeric_dtype(column):
            ranking = sorted(
                (-count, str(value)) for value, count in column.value_counts().items()
            )
            bins[name] = {value: index for index, (_, value) in enumerate(ranking[:32])}
            continue
        values = column.to_numpy(dtype=np.float64, na_value=np.nan)
        finite = values[np.isfinite(values)]
        bounds = (
            np.quantile(finite, np.arange(1, 10) / 10) if len(finite) else np.array([])
        )
        bins[name] = np.unique(bounds[bounds < finite.max()]) if len(finite) else bounds
    return bins


def _cohorts(frame: pd.DataFrame) -> dict[str, np.ndarray]:
    """Apply identical pre-cutoff user cohorts to every mature snapshot.

    Args:
        frame: Natural candidates with historical activity and first observation.

    Returns:
        Masks for all candidates, activity levels and new versus known observations.
    """
    new = frame["user_lifecycle_state"].eq("new_observed")
    return {
        "all": np.ones(len(frame), dtype=bool),
        **{
            f"activity_{value}": frame["user_activity_level_7d"].eq(value).to_numpy()
            for value in (1, 2, 3)
        },
        "new_observed": new.to_numpy(),
        "earlier_observed": ~new.to_numpy(),
    }


def _add(
    state: dict[str, Any],
    values: np.ndarray,
    outcome: np.ndarray,
    covered: np.ndarray,
    bounds: np.ndarray | dict[str, int],
) -> None:
    """Accumulate raw coverage and complete-case two-class moments and bins.

    Args:
        state: One feature and cohort's mutable sufficient statistics.
        values: Raw selected feature values in the cohort.
        outcome: The mature observed outcome of each row.
        covered: Feature support eligibility for each row.
        bounds: Fixed training cut points or categorical vocabulary.
    """
    categorical = isinstance(bounds, dict)
    usable = covered & (pd.notna(values) if categorical else np.isfinite(values))
    state["rows"] += len(values)
    state["covered"] += int(covered.sum())
    state["hist_rows"] += int(usable.sum())
    for label in (0, 1):
        current = values[usable & (outcome == label)]
        state["counts"][label] += len(current)
        if isinstance(bounds, dict):
            positions = np.fromiter(
                (bounds.get(str(x), len(bounds)) for x in current), dtype=np.int64
            )
        else:
            state["sum"][label] += current.sum()
            state["sum2"][label] += (current**2).sum()
            positions = np.searchsorted(bounds, current, side="left")
        state["bins"][label] += np.bincount(positions, minlength=len(bounds) + 1)


def _measures(state: dict[str, Any]) -> dict[str, Any]:
    """Compute distribution, Pearson and binned mutual information estimates.

    Args:
        state: Cohort coverage and sufficient statistics over complete candidates.

    Returns:
        Supported estimates with finite-value, class and coverage denominators.
    """
    n = state["hist_rows"]
    counts, values = state["counts"], state["sum"]
    mean = float(values.sum() / n) if n and not state["categorical"] else None
    variance = (
        max(0.0, float(state["sum2"].sum() / n - mean**2)) if mean is not None else None
    )
    rho, information = None, None
    if min(counts) >= 20 and variance and mean is not None:
        p = counts[1] / n
        covariance = values[1] / n - mean * p
        rho = float(np.clip(covariance / np.sqrt(variance * p * (1 - p)), -1, 1))
    if min(counts) >= 20 and np.count_nonzero(state["bins"].sum(axis=0)) > 1:
        joint = state["bins"] / n
        independent = np.outer(joint.sum(axis=1), joint.sum(axis=0))
        observed = joint > 0
        information = float(
            np.sum(joint[observed] * np.log(joint[observed] / independent[observed]))
        )
    return {
        "rows": state["rows"],
        "feature_covered_rows": state["covered"],
        "finite_covered_rows": n,
        "covered_positives": int(counts[1]),
        "coverage": state["covered"] / state["rows"] if state["rows"] else None,
        "mean": mean,
        "std": float(np.sqrt(variance)) if variance is not None else None,
        "pearson": rho,
        "binned_mi_nats": information,
    }


def _snapshot(
    snapshot: dict[str, Any],
    features: dict[str, str],
    bins: dict[str, np.ndarray | dict[str, int]],
) -> list[dict[str, Any]]:
    """Stream a complete cutoff and reconcile counts against approved samples.

    Args:
        snapshot: Mature sample file fingerprints and expected row/label counts.
        features: Stable feature-to-family mapping frozen by prior selection.
        bins: Training-only numeric bin definitions.

    Returns:
        One aggregate record per frozen feature and observed cohort.
    """
    columns = list(dict.fromkeys(METADATA + list(features)))
    cells: dict[tuple[str, str], dict[str, Any]] = {}
    rows = 0
    positives = 0
    for frame in iter_sample_frames(snapshot["sample_parts"], columns):
        outcome = frame["target"].to_numpy()
        require_contract(bool(np.isin(outcome, [0, 1]).all()), "Mature target expected")
        rows += len(frame)
        positives += int(outcome.sum())
        values = {
            name: (
                frame[name].astype(object).to_numpy()
                if isinstance(rule, dict)
                else frame[name].to_numpy(dtype=np.float64, na_value=np.nan)
            )
            for name, rule in bins.items()
        }
        support = {
            group: frame[field].eq(1).to_numpy()
            for group, field in SUPPORT_FLAGS.items()
        }
        for cohort, mask in _cohorts(frame).items():
            labels = outcome[mask]
            coverage = {group: flag[mask] for group, flag in support.items()}
            default = np.ones(len(labels), dtype=bool)
            for name, group in features.items():
                key = (cohort, name)
                if key not in cells:
                    cells[key] = {
                        "rows": 0,
                        "covered": 0,
                        "hist_rows": 0,
                        "categorical": isinstance(bins[name], dict),
                        "counts": np.zeros(2, dtype=np.int64),
                        "sum": np.zeros(2),
                        "sum2": np.zeros(2),
                        "bins": np.zeros((2, len(bins[name]) + 1), dtype=np.int64),
                    }
                _add(
                    cells[key],
                    values[name][mask],
                    labels,
                    coverage.get(group, default),
                    bins[name],
                )
    require_contract(
        (rows, positives) == (snapshot["rows"], snapshot["positives"]),
        "Stability audit changed the approved cohort size or outcomes",
    )
    return [
        {
            "anchor": snapshot["anchor"],
            "cohort": cohort,
            "feature": name,
            "family": features[name],
            **_measures(state),
        }
        for (cohort, name), state in cells.items()
    ]


def main() -> None:
    """Run the frozen-feature stability audit in a new project-local directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--samples", default="outputs/reports/feature_validation_20261114/samples.json"
    )
    parser.add_argument(
        "--selection",
        default="outputs/reports/feature_validation_20261114/selection.json",
    )
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = project_output_path(args.output)
    if output.exists():
        raise FileExistsError("Choose a new stability audit directory")
    samples = project_output_path(args.samples)
    selection = project_output_path(args.selection)
    settings = read_json_object(selection)
    manifest = read_json_object(samples)
    require_contract(
        settings["status"] == manifest["status"] == "passed"
        and settings["fit_anchor"] == manifest["splits"]["train"],
        "Select the approved training feature list",
    )
    snapshots = [
        snapshot for snapshot in manifest["snapshots"] if snapshot["target_available"]
    ]
    for snapshot in snapshots:
        for part in snapshot["sample_parts"]:
            verify_registered_file(part)
    features = {
        name: group
        for group, group_names in settings["selected_groups"].items()
        for name in group_names
    }
    train = next(row for row in snapshots if row["anchor"] == settings["fit_anchor"])
    bins = _training_bins(train["sample_parts"], list(features))
    evidence = []
    for snapshot in snapshots:
        evidence.extend(_snapshot(snapshot, features, bins))
        print("Confirmed feature evidence: " + snapshot["anchor"], flush=True)
    output.mkdir(parents=True)
    pd.DataFrame(evidence).to_csv(
        output / "feature_stability.csv",
        index=False,
        float_format="%.9g",
        lineterminator="\n",
    )
    write_json(
        output / "audit.json",
        {
            "status": "passed",
            "feature_count": len(features),
            "evaluated_rows": sum(value["rows"] for value in snapshots),
            "snapshots": [
                {
                    "anchor": value["anchor"],
                    "rows": value["rows"],
                    "positives": value["positives"],
                }
                for value in snapshots
            ],
            "statistics": len(evidence),
            "unsupported_mi": sum(row["binned_mi_nats"] is None for row in evidence),
            "unsupported_pearson": sum(row["pearson"] is None for row in evidence),
            "categorical_features": [
                name for name, rule in bins.items() if isinstance(rule, dict)
            ],
            "minimum_covered_per_class": 20,
            "bin_fit_anchor": train["anchor"],
            "training_bin_key_hash_modulus": 11,
            "sources": [file_record(samples), file_record(selection)],
        },
    )


if __name__ == "__main__":
    main()
