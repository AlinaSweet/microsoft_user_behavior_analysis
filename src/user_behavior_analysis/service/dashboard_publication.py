"""Build a dependency-free GitHub Pages artifact from verified saved aggregates."""

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from user_behavior_analysis.service.ranking_publication import RANKING_REPORT
from user_behavior_analysis.service.ranking_publication import public_review

MANIFEST = "outputs/reports/dashboard_publication_20261117/manifest.json"
ASSETS = "src/user_behavior_analysis/assets/eda"
MODEL_ASSETS = "src/user_behavior_analysis/assets/model"
MODEL_REPORT = "outputs/reports/stage3_business_v1"
DELIVERY_FILES = (
    "index.html",
    "project_report.pdf",
    "project_brief.pdf",
    "project_brief.docx",
    "project_briefing.pdf",
    "project_briefing.pptx",
    "technical_talk.pdf",
    "technical_talk.pptx",
)


def _verify_model_view(
    models: set[str], dates: set[str], data: dict[str, Any], rows: int
) -> None:
    """Reconcile documented model/date coverage and confusion counts.

    Args:
        models: Expected frozen model names.
        dates: Expected observation window names.
        data: One public, aggregate scope payload.
        rows: Registered common candidate count.
    """
    if models != set(data):
        raise ValueError("Published model scope has missing or unknown scores")
    for periods in data.values():
        if dates != set(periods):
            raise ValueError("Published model scope has inconsistent date windows")
        for period in periods.values():
            counts = period["confusion"]
            if (
                len(counts) != 4
                or any(
                    not isinstance(item, int) or isinstance(item, bool) or item < 0
                    for item in counts
                )
                or sum(counts) != rows
                or period["rows"] != rows
                or sum(counts[2:]) != period["positives"]
            ):
                raise ValueError("Published model counts do not reconcile")


def _model_publication(
    root: Path, report: str
) -> tuple[dict[str, Any], dict[str, bytes]]:
    """Validate every aggregate before including model reports in Pages.

    Args:
        root: Project root containing the versioned model dashboard.
        report: Repository-relative directory carrying the manifest and scopes.

    Returns:
        Public selector metadata and an allowlist of checked aggregate bytes.
    """
    folder = _contained(root, report)
    manifest_bytes = (folder / "dashboard.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    data = {"dashboard.json": manifest_bytes}
    dates = {"week", *manifest["dates"]}
    models = set(manifest["models"])
    if len(dates) != 8 or not models or "all__all" not in manifest["scopes"]:
        raise ValueError("Model dashboard is missing its public default")
    for name, scope in manifest["scopes"].items():
        cohort, category = name.split("__")
        if cohort not in manifest["cohorts"] or category not in manifest["categories"]:
            raise ValueError("Unknown model dashboard filter")
        relative = "views/" + name + ".json"
        if scope["file"] != relative:
            raise ValueError("Unexpected model dashboard path")
        raw = _contained(folder, relative).read_bytes()
        if len(raw) > 1024 * 1024 or hashlib.sha256(raw).hexdigest() != scope["sha256"]:
            raise ValueError(
                "Published model snapshot fingerprint changed or is oversized"
            )
        _verify_model_view(models, dates, json.loads(raw), scope["rows"])
        data[relative] = raw
    if manifest["scopes"]["all__all"]["rows"] != manifest["replay"]["candidate_rows"]:
        raise ValueError(
            "Business replay and model dashboard used different candidates"
        )
    return manifest, data


def _contained(root: Path, relative: str) -> Path:
    """Resolve a repository-relative source without traversing outside the tree.

    Args:
        root: Resolved repository or isolated test root.
        relative: Manifest-owned relative file name.

    Returns:
        Verified contained source path.

    Raises:
        ValueError: A source is absolute or escapes the repository.
    """
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root):
        raise ValueError("Public source must stay within the repository")
    return path


def _write_model_publication(
    root: Path, model_dir: Path, publication: tuple[dict[str, Any], dict[str, bytes]]
) -> dict[str, Any]:
    """Write the already checked dashboard and return its public entry point.

    Args:
        root: Repository containing the versioned model interface assets.
        model_dir: New subdirectory of the public site.
        publication: Verified manifest and allowed aggregate files.

    Returns:
        Route and source metadata for the cross-dashboard navigation.
    """
    metadata, files = publication
    (model_dir / "views").mkdir(parents=True)
    for filename in ("index.html", "model.css", "model.js"):
        (model_dir / filename).write_bytes(
            (root / MODEL_ASSETS / filename).read_bytes()
        )
    for filename, content in files.items():
        (model_dir / filename).write_bytes(content)
    return {
        "path": "model/",
        "scopes": len(metadata["scopes"]),
        "cutoff": metadata["cutoff"],
    }


def _write_delivery(root: Path, delivery: Path) -> None:
    """Copy only the public report and the two presentation formats into Pages.

    Args:
        root: Checkout containing the versioned documents.
        delivery: New directory inside the static publication.
    """
    delivery.mkdir()
    for filename in DELIVERY_FILES:
        source = _contained(root, "docs/stage4/" + filename)
        shutil.copyfile(source, delivery / filename)
    dictionary = _contained(root, "outputs/reports/stage2/feature_dictionary.xlsx")
    shutil.copyfile(dictionary, delivery / dictionary.name)


def _hourly_views(root: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Verify the hour-of-first-view sidecar before publishing its rates.

    Args:
        root: Checkout containing the saved views.
        manifest: Metadata and digest for the full set of hourly results.

    Returns:
        First-view counts keyed by the associated snapshot fingerprint.

    Raises:
        ValueError: The file hash or registered set of views disagrees.
    """
    if "hourly_sha256" not in manifest:
        return {}
    raw = _contained(root, str(Path(MANIFEST).with_name("hourly.json"))).read_bytes()
    rows: dict[str, Any] = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != manifest["hourly_sha256"] or set(rows) != {
        view["sha256"] for view in manifest["views"]
    }:
        raise ValueError("Hourly publication evidence changed")
    return rows


def _join_hours(funnel: dict[str, Any], rows: list[dict[str, int]]) -> None:
    """Reconcile unique time bins with the stored full seven-day totals.

    Args:
        funnel: Destination funnel from a verified aggregate.
        rows: Hourly pairs and purchases for this filter.

    Raises:
        ValueError: An hour is repeated, invalid, or totals do not match.
    """
    bins = {(row["weekday"], row["hour"]) for row in rows}
    if len(bins) != len(rows) or any(
        day not in range(7) or hour not in range(24) for day, hour in bins
    ):
        raise ValueError("Invalid or repeated hour")
    if not all(0 <= r["buyers"] <= r["inclusive"] <= r["views"] for r in rows):
        raise ValueError("Invalid hourly purchase count")
    expected = {
        "views": funnel["stage_counts"][0],
        "buyers": funnel["pv_to_buy_strict"],
        "inclusive": funnel["pv_to_buy_same_hour_candidates"],
    }
    if any(sum(r[k] for r in rows) != value for k, value in expected.items()):
        raise ValueError("Hourly conversion counts disagree with the funnel")
    funnel["by_hour"] = rows


def _verify_snapshots(
    root: Path, manifest: dict[str, Any], hours: dict[str, Any]
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Check the daily, behavior and mature first-view populations.

    Args:
        root: Current repository.
        manifest: Versioned list of public snapshots.
        hours: Conversion cohorts by snapshot digest.

    Returns:
        Validated snapshot metadata and corresponding payloads.
    """
    verified = []
    for view in manifest["views"]:
        raw = _contained(root, view["path"]).read_bytes()
        if len(raw) > 10 * 1024 * 1024:
            raise ValueError("Split large public aggregates before publication")
        if hashlib.sha256(raw).hexdigest() != view["sha256"]:
            raise ValueError("Published snapshot fingerprint changed")
        payload = json.loads(raw)
        if payload["filters"] != view["filters"]:
            raise ValueError("Published filters differ from snapshot metadata")
        records = payload["overview"]["records"]
        if (
            any(
                sum(row["records"] for row in payload[key]) != records
                for key in ("daily", "behaviors")
            )
            or records != view["records"]
        ):
            raise ValueError("Published aggregates do not reconcile")
        if "funnel" in payload:
            _join_hours(payload["funnel"], hours[view["sha256"]])
        verified.append((view, payload))
    return verified


def build_site(
    root: Path, model_report: str = MODEL_REPORT, ranking_report: str = RANKING_REPORT
) -> dict[str, Any]:
    """Publish only allowlisted assets and hash-checked aggregate snapshots.

    Args:
        root: Project root; generated files are confined to its _site directory.
        model_report: Relative location of frozen or recreated model aggregates.
        ranking_report: Relative location of the matching temporal review.

    Returns:
        Public view manifest used by the browser.

    Raises:
        ValueError: A snapshot changed, is oversized or disagrees with its filters.
        FileNotFoundError: Required published assets or snapshots are unavailable.
    """
    root = root.resolve()
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    hours = _hourly_views(root, manifest)
    verified = _verify_snapshots(root, manifest, hours)
    model = None
    if (root / MODEL_ASSETS).is_dir():
        model = _model_publication(root, model_report)
        model[1]["ranking.json"] = public_review(
            _contained(root, ranking_report), model[0]
        )
    target = root / "_site"
    if target.is_symlink() or (target / "data").is_symlink():
        raise ValueError("Public build directories must not be symbolic links")
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(exist_ok=True)
    (target / "data").mkdir(exist_ok=True)
    for filename in ("dashboard.css", "dashboard.js", "archive.js"):
        (target / filename).write_bytes((root / ASSETS / filename).read_bytes())
    html = (root / ASSETS / "dashboard.html").read_text(encoding="utf-8")
    html = html.replace('href="/dashboard.css"', 'href="./dashboard.css"')
    html = html.replace(
        '<script src="/dashboard.js"></script>',
        '<script src="./archive.js"></script><script src="./dashboard.js"></script>',
    )
    if model:
        html = html.replace(
            "</header>",
            '<p><a style="color:inherit" href="./model/">购买预测模型评估</a> · '
            + '<a style="color:inherit" href="./delivery/">项目汇报与技术分享</a></p></header>',
        )
    (target / "index.html").write_text(html, encoding="utf-8")
    public_views = []
    for index, (view, payload) in enumerate(verified):
        filename = "data/view_" + str(index).zfill(2) + ".json"
        (target / filename).write_text(
            json.dumps(
                payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ),
            encoding="utf-8",
        )
        public_views.append(
            {"label": view["label"], "path": filename, "filters": view["filters"]}
        )
    public = {
        "version": manifest["version"],
        "views": public_views,
        "source_sha256": manifest["source_sha256"],
        "source_categories": manifest["source_categories"],
    }
    if model:
        public["model"] = _write_model_publication(root, target / "model", model)
        _write_delivery(root, target / "delivery")
    (target / "manifest.json").write_text(
        json.dumps(public, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (target / ".nojekyll").touch()
    return public
