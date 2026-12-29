"""The version edits of a release (`.github/publicar.py`)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[2] / ".github" / "publicar.py"
_SPEC = importlib.util.spec_from_file_location("publicar", _SCRIPT)
assert _SPEC and _SPEC.loader
publicar = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(publicar)

PYPROJECT = '[project]\nversion = "0.1.0.dev0"\n'
CHANGELOG = "# Changelog\n\nIntro.\n\n## [0.1.0] - sin publicar\n\nPrimera versión.\n"


def test_a_release_drops_dev_and_then_opens_the_next_version() -> None:
    pyproject, changelog, version = publicar.release(PYPROJECT, CHANGELOG, "2026-12-30")
    assert version == "0.1.0"
    assert 'version = "0.1.0"' in pyproject
    assert "## [0.1.0] - 2026-12-30" in changelog
    assert publicar.entry(changelog, version) == "Primera versión."

    pyproject, changelog, version = publicar.reopen(pyproject, changelog)
    assert version == "0.2.0.dev0"
    assert 'version = "0.2.0.dev0"' in pyproject
    assert changelog.index("## [0.2.0] - sin publicar") < changelog.index("## [0.1.0]")


@pytest.mark.parametrize(
    ("pyproject", "changelog"),
    [
        ('version = "0.1.0"\n', CHANGELOG),
        (PYPROJECT, "# Changelog\n\n## [0.0.9] - 2026-01-01\n\nOtra.\n"),
        (PYPROJECT, "# Changelog\n\n## [0.1.0] - sin publicar\n\n"),
    ],
    ids=["not a dev version", "no entry", "empty entry"],
)
def test_a_release_is_refused(pyproject: str, changelog: str) -> None:
    with pytest.raises(publicar.NotPublishable):
        publicar.release(pyproject, changelog, "2026-12-30")


@pytest.mark.parametrize("following", ["0.1.0", "0.0.9", "1.0"])
def test_the_next_version_must_be_greater(following: str) -> None:
    with pytest.raises(publicar.NotPublishable):
        publicar.reopen('version = "0.1.0"\n', CHANGELOG, following)
