"""Bundle the verified dashboard for local reading without an HTTP server."""

import argparse
import json
import posixpath
import re
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED
from zipfile import ZipFile

from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.service.dashboard_publication import build_site


def _snapshots(directory: Path) -> str:
    """Serialize JSON as an external local script with no network fallback.

    Args:
        directory: Verified site root or its model subdirectory.

    Returns:
        A mapping of relative JSON names and a response adapter.
    """
    records = {}
    for path in sorted(directory.rglob("*.json")):
        relative = path.relative_to(directory)
        if relative.parts[0] not in {"model", "delivery"}:
            records[relative.as_posix()] = json.loads(path.read_bytes())
    encoded = json.dumps(
        records, ensure_ascii=True, allow_nan=False, separators=(",", ":")
    )
    return (
        '"use strict";\nconst savedViews = '
        + encoded
        + ";\nasync function offlineRead(path) {\n"
        + '  const key = path.startsWith("./") ? path.slice(2) : path;\n'
        + "  const ok = Object.prototype.hasOwnProperty.call(savedViews, key);\n"
        + "  return {ok, json: async () => savedViews[key]};\n"
        + "}\n"
    )


def _local_html(path: Path) -> str:
    """Make navigation use actual filenames for the file protocol.

    Args:
        path: Generated entry page.

    Returns:
        The same HTML with explicit file paths instead of route directories.
    """
    content = path.read_text(encoding="utf-8")
    for route in ("../", "../model/", "../delivery/", "./model/", "./delivery/"):
        content = content.replace(f'href="{route}"', f'href="{route}index.html"')
    return content.replace("GitHub 在线版", "离线版")


def _verify_links(staged: Path) -> None:
    """Check that internal navigation and attachments resolve to local files.

    Args:
        staged: Newly created dashboard archive.

    Raises:
        ValueError: A page, asset or a link destination is missing.
    """
    entries = {"index.html", "delivery/index.html", "model/index.html"}
    with ZipFile(staged) as archive:
        names = set(archive.namelist())
        if not entries.issubset(names):
            raise ValueError("Incomplete dashboard archive")
        for page in sorted(entries):
            html = archive.read(page).decode("utf-8")
            for link in re.findall(r'(?:href|src)="([^"]+)"', html):
                if link.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                target = link.split("#", 1)[0]
                joined = posixpath.join(posixpath.dirname(page), target)
                if target.endswith("/") or posixpath.normpath(joined) not in names:
                    raise ValueError(f"Missing offline link in {page}: {target}")


def offline(output: Path) -> None:
    """Stage a complete offline ZIP, refusing to replace an existing file.

    Args:
        output: New ZIP path outside the disposable site directory.

    Raises:
        FileExistsError: The destination is already in use.
        ValueError: An unsupported path or a changed loader would break the reader.
    """
    destination = output.resolve()
    site = PROJECT_ROOT / "_site"
    if destination.suffix != ".zip" or destination.is_relative_to(site):
        raise ValueError("Choose a .zip destination outside _site")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    build_site(PROJECT_ROOT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / "dashboards.zip"
        with ZipFile(staged, "w", ZIP_DEFLATED) as archive:
            for file in sorted(site.rglob("*")):
                if not file.is_file() or file.suffix in {"", ".json"}:
                    continue
                name = file.relative_to(site).as_posix()
                if name in ("archive.js", "model/model.js"):
                    source = file.read_text(encoding="utf-8")
                    if "await fetch(" not in source:
                        raise ValueError("Unexpected dashboard loader")
                    local = source.replace("await fetch(", "await offlineRead(")
                    local = local.replace("GitHub 在线版", "离线版")
                    archive.writestr(name, _snapshots(file.parent) + local)
                elif file.suffix == ".html":
                    archive.writestr(name, _local_html(file))
                else:
                    archive.write(file, name)
        _verify_links(staged)
        with staged.open("rb") as packed, output.open("xb") as target:
            target.write(packed.read())


def main() -> None:
    """Build both dashboards and all public delivery attachments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    offline(parser.parse_args().output)


if __name__ == "__main__":
    main()
