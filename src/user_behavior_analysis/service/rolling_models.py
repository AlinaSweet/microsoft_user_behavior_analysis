"""Replay the seven published classifiers at each mature rolling prediction origin."""

import subprocess
import sys
from pathlib import Path
from typing import Any

import joblib  # type: ignore[import-untyped]
import numpy as np
import pandas as pd
import torch

from user_behavior_analysis.common.utils import project_output_path
from user_behavior_analysis.dao.decision_repository import MODEL_COLUMNS
from user_behavior_analysis.dao.sequence_repository import SequenceSource
from user_behavior_analysis.dao.sequence_repository import encode_split
from user_behavior_analysis.dao.wide_repository import read_json_object
from user_behavior_analysis.dao.wide_repository import verify_registered_file
from user_behavior_analysis.models.traditional_models import LabeledMatrix
from user_behavior_analysis.models.traditional_models import TemporalPlan
from user_behavior_analysis.service.sequence_training import probabilities
from user_behavior_analysis.service.stage3_deep import restore_network
from user_behavior_analysis.service.stage3_ensemble import ensemble_scores
from user_behavior_analysis.service.wide_audit import file_record
from user_behavior_analysis.service.wide_contracts import require_contract


def fixed_models(config: dict[str, Any], plan: TemporalPlan) -> dict[str, Any]:
    """Verify inputs and recover learned weights, thresholds and method settings.

    Args:
        config: Catalog paths used by the historical business replay.
        plan: Reviewed natural temporal sample contract.

    Returns:
        Verified local estimators, inference budgets, thresholds and lineage.
    """
    catalogs = {
        name: read_json_object(Path(config[name + "_catalog"]))
        for name in MODEL_COLUMNS
    }
    for catalog in catalogs.values():
        require_contract(
            catalog["status"] == "passed"
            and catalog["source_sampling_catalog"] == plan.source,
            "Registered model from a different data version",
        )
    deep, ensemble = catalogs["deep"], catalogs["ensemble"]
    conventional = file_record(project_output_path(config["traditional_catalog"]))
    require_contract(
        deep["traditional_catalog"]
        == ensemble["source_traditional_catalog"]
        == conventional
        and ensemble["source_deep_catalog"]
        == file_record(project_output_path(config["deep_catalog"]))
        and deep["stack_plan"]["validation_used"] is False,
        "Frozen model lineage mismatch",
    )
    checkpoints = torch.load(
        verify_registered_file(deep["models"]), map_location="cpu", weights_only=True
    )
    member = torch.load(
        verify_registered_file(deep["stack_member"]),
        map_location="cpu",
        weights_only=True,
    )
    require_contract(
        checkpoints["vocabulary"] == member["vocabulary"],
        "Training vocabularies differ",
    )
    networks = {key: checkpoints["models"][key] for key in MODEL_COLUMNS["deep"]}
    networks["din_train_only"] = member["model"]
    audit = next(row for row in deep["reports"] if row["path"].endswith("/audit.json"))
    budget = read_json_object(verify_registered_file(audit))["budget"]
    thresholds = {}
    for family, names in MODEL_COLUMNS.items():
        record = next(
            r
            for r in catalogs[family]["reports"]
            if r["path"].endswith("/validation_selection.json")
        )
        decision = read_json_object(verify_registered_file(record))
        lookup = decision["validation" if family == "ensemble" else "models"]
        for name in names:
            metrics = (
                lookup[name]["metrics"] if family == "traditional" else lookup[name]
            )
            thresholds[name] = metrics["threshold"]
    return {
        "vocab": checkpoints["vocabulary"],
        "networks": networks,
        "budget": budget,
        "preprocess": joblib.load(verify_registered_file(deep["preprocess"])),
        "stacking": joblib.load(verify_registered_file(ensemble["meta_model"])),
        "thresholds": thresholds,
        "catalogs": catalogs,
    }


def score_published(
    config: dict[str, Any],
    models: dict[str, Any],
    features: tuple[str, ...],
    folder: Path,
    frame: pd.DataFrame,
) -> dict[str, np.ndarray]:
    """Apply unchanged weights to newly built candidate and sequence histories.

    Args:
        config: Registered catalog locations.
        models: Verified fitted model state.
        features: Frozen numeric schema.
        folder: Date-named scratch directory for this cutoff.
        frame: Rebuilt, ordered candidate keys, outcomes and scalar features.

    Returns:
        All seven aligned probability vectors, with no refitting at the cutoff.
    """
    tree_path = folder / "trees.npz"
    subprocess.run(
        [
            sys.executable,
            str(project_output_path("scripts/score_stage3_traditional.py")),
            config["sampling_catalog"],
            config["traditional_catalog"],
            "rolling",
            str(tree_path),
            "--candidates",
            str(folder / "candidates.parquet"),
        ],
        check=True,
    )
    with np.load(tree_path, allow_pickle=False) as archive:
        scores = {name: archive[name] for name in archive.files}
    histories = pd.read_parquet(folder / "user_sequences.parquet")
    require_contract(
        bool(histories["source_max_event_time"].lt(pd.Timestamp(folder.name)).all()),
        "Sequence reaches or follows the prediction cutoff",
    )
    source = SequenceSource(
        LabeledMatrix(
            frame[list(features)].to_numpy(np.float32), frame["target"].to_numpy()
        ),
        frame[["user_id", "item_id"]],
        frame["category_id"],
        histories,
        {"cutoff": folder.name},
    )
    budget = models["budget"]
    torch.set_num_threads(budget["threads"])
    encoded = encode_split(
        source, models["vocab"], models["preprocess"], budget["sequence_length"]
    )
    for name, weights in models["networks"].items():
        network = restore_network(weights, models["vocab"], len(features))
        scores[name] = probabilities(
            network, encoded, budget["batch_rows"], weights["offset"]
        )
    scores["stacking"] = ensemble_scores(models["stacking"], scores)["stacking"]
    return {key: scores[key] for names in MODEL_COLUMNS.values() for key in names}


def replay_errors(
    models: dict[str, Any], frame: pd.DataFrame, scores: dict[str, np.ndarray]
) -> dict[str, float]:
    """Check the original cutoff's reproduced probabilities against the three catalogs.

    Args:
        models: Verified traditional, deep and ensemble catalogs.
        frame: Candidate order and target used in rolling inference.
        scores: Recomputed seven model predictions on the original held-out date.

    Returns:
        Largest absolute difference per model, checked on every registered row.
    """
    keys = ["user_id", "item_id"]
    expected = pd.MultiIndex.from_frame(frame[keys])
    errors = {}
    for family, names in MODEL_COLUMNS.items():
        path = verify_registered_file(models["catalogs"][family]["test_predictions"])
        recorded = pd.read_parquet(path, columns=keys + ["target"] + names).set_index(
            keys
        )
        require_contract(
            recorded.index.is_unique
            and expected.is_unique
            and len(recorded) == len(expected),
            "Ambiguous original candidate keys",
        )
        recorded = recorded.reindex(expected)
        require_contract(
            np.array_equal(recorded["target"].to_numpy(), frame["target"].to_numpy()),
            "Candidate keys or targets differ from the original predictions",
        )
        for name in names:
            errors[name] = float(
                np.max(np.abs(recorded[name].to_numpy() - scores[name]))
            )
    require_contract(
        max(errors.values()) < 5e-7, f"Model score replay mismatch: {errors}"
    )
    return errors
