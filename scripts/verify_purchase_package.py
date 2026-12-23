"""Build the release wheel and run its installed example outside the checkout."""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _export_release(wheel: Path, documents: Path, destination: Path) -> None:
    """Assemble the verified wheel and public documents with SHA-256 checksums.

    Args:
        wheel: Wheel installed and exercised by the verification example.
        documents: Versioned project report and presentation directory.
        destination: New directory for the complete downloadable set.
    """
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Choose a new release directory")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as scratch:
        staging = Path(scratch) / "release"
        staging.mkdir()
        names = (
            "project_report.pdf",
            "project_brief.pdf",
            "project_brief.docx",
            "project_briefing.pptx",
            "project_briefing.pdf",
            "technical_talk.pptx",
            "technical_talk.pdf",
        )
        root = documents.parents[1]
        files = [
            wheel,
            root / "outputs/reports/stage2/feature_dictionary.xlsx",
            root / "requirements-api.txt",
            *(documents / name for name in names),
        ]
        checksums = []
        for source in sorted(files, key=lambda file: file.name):
            copied = shutil.copyfile(source, staging / source.name)
            with copied.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            checksums.append(f"{digest}  {source.name}")
        (staging / "SHA256SUMS").write_text(
            "\n".join(checksums) + "\n", encoding="ascii", newline="\n"
        )
        staging.rename(destination)


def main() -> int:
    """Exercise the packaged code and SQL resources with the locked environment.

    Returns:
        Zero after a fresh wheel installation completes the label-free demo.
    """
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-dir", type=Path)
    options = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="purchase-wheel-") as directory:
        scratch = Path(directory)
        site = scratch / "site"
        pip = [sys.executable, "-m", "pip", "--disable-pip-version-check"]
        subprocess.run(
            [
                *pip,
                "wheel",
                "--no-index",
                "--no-deps",
                "--no-build-isolation",
                "--wheel-dir",
                str(scratch),
                str(root),
            ],
            cwd=scratch,
            check=True,
        )
        (wheel,) = scratch.glob("*.whl")
        subprocess.run(
            [
                *pip,
                "install",
                "--no-index",
                "--no-deps",
                "--target",
                str(site),
                str(wheel),
            ],
            cwd=scratch,
            check=True,
        )
        sample = root / "examples/purchase_workflow.py"
        command = (
            "import pathlib,runpy,sys; import user_behavior_analysis as pkg; "
            + "installed = pathlib.Path(pkg.__file__).resolve(); "
            + "assert installed.is_relative_to(pathlib.Path(sys.argv[1])); "
            + "runpy.run_path(sys.argv[2],run_name='__main__')"
        )
        subprocess.run(
            [sys.executable, "-c", command, str(site.resolve()), str(sample)],
            env={**os.environ, "PYTHONPATH": str(site), "PYTHONNOUSERSITE": "1"},
            cwd=scratch,
            check=True,
        )
        if options.release_dir is not None:
            _export_release(wheel, root / "docs/stage4", options.release_dir.absolute())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
