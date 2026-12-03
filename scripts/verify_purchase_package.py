"""Build the release wheel and run its installed example outside the checkout."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    """Exercise the packaged code and SQL resources with the locked environment.

    Returns:
        Zero after a fresh wheel installation completes the label-free demo.
    """
    root = Path(__file__).resolve().parents[1]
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
