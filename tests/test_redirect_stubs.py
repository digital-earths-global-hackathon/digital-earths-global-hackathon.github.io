"""Tests for scripts/redirect_stubs.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "redirect_stubs.py"


def _load_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("redirect_stubs", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rs = _load_module()


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("index.html", "https://hk25.km-scale.org/planning/"),
        ("hosting/index.html", "https://hk25.km-scale.org/planning/hosting/"),
        (
            "hosting/time_line.html",
            "https://hk25.km-scale.org/planning/hosting/time_line.html",
        ),
        ("Hosts/index.html", "https://hk25.km-scale.org/planning/Hosts/"),
    ],
)
def test_target_for(path: str, expected: str) -> None:
    assert rs.target_for(path) == expected


def test_stub_contains_target_and_keeps_fragment() -> None:
    target = "https://hk25.km-scale.org/planning/hosting/time_line.html"
    page = rs.stub_html(target)
    assert f'href="{target}"' in page
    assert f'content="0; url={target}"' in page
    assert "window.location.hash" in page


def test_stub_escapes_html_attribute() -> None:
    page = rs.stub_html('https://example.org/"><script>x</script>')
    assert '"><script>' not in page
    assert "&quot;&gt;" in page


def test_write_stubs_rewrites_pages_and_skips_site_libs(tmp_path: Path) -> None:
    out = tmp_path / "docs"
    (out / "hosting").mkdir(parents=True)
    (out / "site_libs").mkdir()
    (out / "index.html").write_text("<html>home</html>", encoding="utf-8")
    (out / "hosting" / "time_line.html").write_text("<html>tl</html>", encoding="utf-8")
    (out / "site_libs" / "lib.html").write_text("keep", encoding="utf-8")
    (out / "styles.css").write_text("body {}", encoding="utf-8")

    written = rs.write_stubs(out)

    assert (out / "index.html").read_text(encoding="utf-8") == rs.stub_html(
        rs.TARGET_BASE
    )
    assert "hosting/time_line.html" in (out / "hosting" / "time_line.html").read_text(
        encoding="utf-8"
    )
    assert (out / "site_libs" / "lib.html").read_text(encoding="utf-8") == "keep"
    assert (out / "styles.css").read_text(encoding="utf-8") == "body {}"
    # 2 rendered pages plus all legacy pages that were missing
    assert written == 2 + len(rs.LEGACY_PAGES)


def test_write_stubs_writes_legacy_pages(tmp_path: Path) -> None:
    out = tmp_path / "docs"
    out.mkdir()
    (out / "index.html").write_text("<html/>", encoding="utf-8")

    rs.write_stubs(out)

    legacy = out / "talks" / "processing_needs" / "index.html"
    assert legacy.read_text(encoding="utf-8") == rs.stub_html(
        rs.target_for("talks/technical/processing_needs/index.html")
    )


def test_write_stubs_legacy_path_wins_over_stale_file(tmp_path: Path) -> None:
    out = tmp_path / "docs"
    (out / "planning").mkdir(parents=True)
    stale = out / "planning" / "hosting" / "time_line.html"
    stale.parent.mkdir(parents=True)
    stale.write_text("<html>stale</html>", encoding="utf-8")

    rs.write_stubs(out)

    assert stale.read_text(encoding="utf-8") == rs.stub_html(
        rs.target_for("hosting/time_line.html")
    )


def test_write_stubs_missing_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        rs.write_stubs(tmp_path / "absent")


def test_main_reports_error_and_returns_nonzero(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("QUARTO_PROJECT_OUTPUT_DIR", str(tmp_path / "absent"))
    assert rs.main() == 1
    assert "absent" in capsys.readouterr().err
