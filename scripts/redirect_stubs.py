#!/usr/bin/env python3
"""Replace every rendered page with a stub that forwards to hk25.km-scale.org.

Run by Quarto as a post-render hook (see ``post-render`` in ``_quarto.yml``).
The GitHub Pages site keeps the same URL paths, so a page at ``<site>/X`` is
forwarded to ``https://hk25.km-scale.org/planning/X``.

Pages that the GitHub site still served from before the restructuring, but
that have no source any more, are written as stubs too (``LEGACY_PAGES``).
"""

from __future__ import annotations

import html
import json
import os
import sys
from pathlib import Path

TARGET_BASE = "https://hk25.km-scale.org/planning/"

# Old GitHub Pages paths without a source file: path on the site -> path below
# TARGET_BASE. Only written if the render did not produce the same file.
LEGACY_PAGES: dict[str, str] = {
    "planning/index.html": "index.html",
    "planning/Hosts/index.html": "Hosts/index.html",
    "planning/hosting/index.html": "hosting/index.html",
    "planning/hosting/logistics/agenda_template.html": "hosting/logistics/agenda_template.html",
    "planning/hosting/logistics/index.html": "hosting/logistics/index.html",
    "planning/hosting/technical/data_request.html": "hosting/technical/data_request.html",
    "planning/hosting/technical/index.html": "hosting/technical/index.html",
    "planning/hosting/time_line.html": "hosting/time_line.html",
    "talks/processing_needs/index.html": "talks/technical/processing_needs/index.html",
    "talks/python_packages/index.html": "talks/technical/python_packages/index.html",
    "talks/storage-requirements/index.html": "talks/technical/storage-requirements/index.html",
    "talks/storing_data/index.html": "talks/technical/storing_data/index.html",
    "talks/useful_datasets/index.html": "talks/technical/useful_datasets/index.html",
}

SKIPPED_DIRS = frozenset({"site_libs"})


def target_for(path_below_base: str) -> str:
    """Return the hk25.km-scale.org URL for a page path below TARGET_BASE."""
    if path_below_base == "index.html":
        return TARGET_BASE
    if path_below_base.endswith("/index.html"):
        return TARGET_BASE + path_below_base[: -len("index.html")]
    return TARGET_BASE + path_below_base


def stub_html(target: str) -> str:
    """Build a forwarding page. The URL fragment is kept by the script."""
    href = html.escape(target, quote=True)
    # Keep the value from closing the <script> element.
    js_target = json.dumps(target).replace("<", "\\u003c").replace(">", "\\u003e")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to hk25.km-scale.org</title>
<link rel="canonical" href="{href}">
<meta http-equiv="refresh" content="0; url={href}">
<script>
window.location.replace({js_target} + window.location.hash);
</script>
</head>
<body>
<p>This page has moved to <a href="{href}">{href}</a>.</p>
</body>
</html>
"""


def _write_stub(page: Path, target: str) -> None:
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(stub_html(target), encoding="utf-8")


def write_stubs(output_dir: Path) -> int:
    """Turn every rendered page into a stub, and add the legacy pages.

    Returns the number of stubs written. Raises ``FileNotFoundError`` if the
    output directory does not exist.
    """
    if not output_dir.is_dir():
        raise FileNotFoundError(f"output directory not found: {output_dir}")

    # Legacy paths always win: a stale file left in the output dir from an
    # earlier render must not be forwarded by its own (wrong) path.
    rendered = [
        page
        for page in output_dir.rglob("*.html")
        if not SKIPPED_DIRS.intersection(page.relative_to(output_dir).parts)
        and page.relative_to(output_dir).as_posix() not in LEGACY_PAGES
    ]
    written = 0
    for legacy_path, below_base in LEGACY_PAGES.items():
        _write_stub(output_dir / legacy_path, target_for(below_base))
        written += 1
    for page in rendered:
        rel = page.relative_to(output_dir).as_posix()
        _write_stub(page, target_for(rel))
        written += 1
    return written


def main() -> int:
    output_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "docs"))
    try:
        count = write_stubs(output_dir)
    except OSError as err:
        print(f"redirect_stubs: failed in {output_dir}: {err}", file=sys.stderr)
        return 1
    print(f"redirect_stubs: wrote {count} forwarding pages to {TARGET_BASE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
