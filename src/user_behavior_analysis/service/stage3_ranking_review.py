"""Reassess temporal ranking and natural-rate calibration with frozen models."""

import tempfile
from datetime import date
from datetime import timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits  # type: ignore[import-untyped]

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.common.utils import sha256_file
from user_behavior_analysis.common.utils import write_json
from user_behavior_analysis.dao.decision_repository import daily_outcomes
from user_behavior_analysis.dao.ranking_repository import check_reference
from user_behavior_analysis.dao.ranking_repository import rebuild_cutoff
from user_behavior_analysis.dao.ranking_repository import verify_base
from user_behavior_analysis.dao.traditional_repository import load_temporal_plan
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.service.ranking_metrics import REPEATS
from user_behavior_analysis.service.ranking_metrics import SEED
from user_behavior_analysis.service.ranking_metrics import evaluate_ranking
from user_behavior_analysis.service.ranking_metrics import leave_one_day_out
from user_behavior_analysis.service.ranking_metrics import paired_intervals
from user_behavior_analysis.service.ranking_policy import calibrated
from user_behavior_analysis.service.ranking_policy import control_scores
from user_behavior_analysis.service.ranking_policy import freeze_policy
from user_behavior_analysis.service.rolling_models import fixed_models
from user_behavior_analysis.service.rolling_models import replay_errors
from user_behavior_analysis.service.rolling_models import score_published
from user_behavior_analysis.service.wide_audit import file_record
from user_behavior_analysis.service.wide_contracts import require_contract


def _record(
    frame: pd.DataFrame,
    scores: np.ndarray,
    fields: dict[str, Any],
    policy: dict[str, Any],
    tables: dict[str, list[dict[str, Any]]],
) -> None:
    """Collect identically defined ranking, threshold and reliability diagnostics.

    Args:
        frame: Full candidate universe at a historical origin.
        scores: Prediction vector aligned to its keys.
        fields: Cutoff, score name, calibration and frozen threshold.
        policy: Original train prior and validation-only decisions.
        tables: Destination aggregate rows and reliability bins.
    """
    metrics, bins = evaluate_ranking(
        frame["target"].to_numpy(), scores, fields["threshold"], policy["train_prior"]
    )
    tables["metrics"].append({**fields, "stage": "rolling", **metrics})
    tables["reliability"].extend({**fields, **row} for row in bins)


def _one_cutoff(
    frame: pd.DataFrame,
    folder: Path,
    run: dict[str, Any],
    policy: dict[str, Any],
    tables: dict[str, list[dict[str, Any]]],
) -> dict[str, float]:
    """Score every strategy and model, then measure paired comparisons.

    Args:
        frame: Key-sorted rebuilt samples.
        folder: Private temporary files for this date.
        run: Verified plan, frozen estimators and catalog locations.
        policy: Choices persisted before opening any test outcome.
        tables: Shared aggregate destinations across origins.

    Returns:
        Seven original-cutoff replay errors when reference probabilities exist.
    """
    plan = run["plan"]
    raw = control_scores(run["bundle"], frame[list(plan.features)].to_numpy(np.float32))
    preferred = {}
    for key, values in raw.items():
        choice = policy["options"][key]
        for kind, scores in (
            ("raw", values),
            ("sigmoid", calibrated(values, choice["sigmoid"])),
        ):
            _record(
                frame,
                scores,
                {
                    "cutoff": folder.name,
                    "strategy": key,
                    "mapping": kind,
                    "threshold": choice["mappings"][kind]["threshold"],
                },
                policy,
                tables,
            )
            if kind == choice["chosen_mapping"]:
                preferred[key] = scores
    published = score_published(
        run["config"], run["models"], plan.features, folder, frame
    )
    for key, scores in published.items():
        _record(
            frame,
            scores,
            {
                "cutoff": folder.name,
                "strategy": key,
                "mapping": "published",
                "threshold": run["models"]["thresholds"][key],
            },
            policy,
            tables,
        )
    for ref, comparison in (
        ("natural", preferred),
        (
            "xgboost_tuned",
            {
                name: published[name]
                for name in ("xgboost_tuned", "lightgbm_tuned", "stacking")
            },
        ),
    ):
        paired = paired_intervals(
            frame["target"].to_numpy(), comparison, frame["user_id"], ref
        )
        tables["uncertainty"].extend(
            {"cutoff": folder.name, "reference": ref, "strategy": key, **values}
            for key, values in paired.items()
        )
    if folder.name == plan.anchors["test"]:
        days = daily_outcomes(run["config"], folder.name, frame)
        tables["day_sensitivity"].extend(
            leave_one_day_out(days, {**preferred, **published}, policy["train_prior"])
        )
        return replay_errors(run["models"], frame, published)
    return {}


def _run(config: dict[str, Any], output: Path, scratch: Path) -> None:
    """Persist the validation decision first, then run the observed mature origins.

    Args:
        config: Registered upstream catalog paths.
        output: New aggregate staging directory on the report filesystem.
        scratch: Disposable directory for candidate and prediction files.
    """
    sampling = project_output_path(config["sampling_catalog"])
    plan = load_temporal_plan(sampling)
    policy, bundle, valid = freeze_policy(plan, sampling)
    write_json(output / "validation_selection.json", policy)
    print("Frozen validation choice:", policy["winner"], flush=True)
    tables: dict[str, list[dict[str, Any]]] = {
        "metrics": valid,
        "reliability": [],
        "uncertainty": [],
        "day_sensitivity": [],
    }
    run = {
        "plan": plan,
        "config": config,
        "bundle": bundle,
        "models": fixed_models(config, plan),
    }
    base = verify_base(Path(config["base_catalog"]))
    first = date.fromisoformat(plan.anchors["test"])
    end = date.fromisoformat(base["end_exclusive"][:10])
    snapshots = []
    differences = {}
    known = {value: key for key, value in plan.anchors.items()}
    cutoffs = [plan.anchors["train"], plan.anchors["validation"]] + [
        (first + timedelta(days=i)).isoformat() for i in range((end - first).days - 6)
    ]
    for cutoff in cutoffs:
        evaluate = cutoff >= plan.anchors["test"]
        record = rebuild_cutoff(base, cutoff, scratch, evaluate)
        folder = scratch / "snapshots" / cutoff
        candidates = folder / "candidates.parquet"
        if cutoff in known:
            check_reference(plan, known[cutoff], candidates)
        if evaluate:
            frame = pd.read_parquet(candidates)
            differences.update(_one_cutoff(frame, folder, run, policy, tables))
            del frame
        snapshots.append(record)
        print("Reviewed", cutoff, record["rows"], record["positives"], flush=True)
    require_contract(len(differences) == 7, "Original seven-model replay missing")
    for key, rows in tables.items():
        pd.DataFrame(rows).to_csv(
            output / (key + ".csv"), index=False, lineterminator="\n"
        )
    write_json(
        output / "audit.json",
        {
            "status": "passed",
            "aggregate_sha256": {
                f.name: sha256_file(f) for f in sorted(output.iterdir())
            },
            "catalogs": {
                k: file_record(project_output_path(config[k]))
                for k in (
                    "sampling_catalog",
                    "traditional_catalog",
                    "deep_catalog",
                    "ensemble_catalog",
                    "base_catalog",
                )
            },
            "hourly_source": base,
            "snapshots": snapshots,
            "original_partitions_verified": plan.anchors,
            "original_model_max_abs_error": differences,
            "paired_user_bootstrap": {
                "repeats": REPEATS,
                "seed": SEED,
                "confidence": 0.95,
            },
            "test_origins": [c for c in cutoffs if c >= plan.anchors["test"]],
            "test_window_days": 7,
            "adjacent_test_window_shared_days": 6,
        },
    )


def run_ranking_review(config_path: Path, output: Path) -> None:
    """Build a portable aggregate review in a previously unused destination.

    Args:
        config_path: Stage 3.5 configuration pointing at matching 3.1–3.4 inputs.
        output: New project-confined report directory.
    """
    destination = project_output_path(output)
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    cache = project_output_path(".cache")
    cache.mkdir(exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=cache) as scratch,
        tempfile.TemporaryDirectory(dir=destination.parent) as staged,
        threadpool_limits(limits=2, user_api="blas"),
    ):
        report = Path(staged) / "report"
        report.mkdir()
        _run(read_json_object(config_path), report, Path(scratch))
        report.rename(destination)
