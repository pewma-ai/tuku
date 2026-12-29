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
CHANGELOG = (
    "# Changelog\n\nIntro.\n\n## [0.1.0] - sin publicar\n\n"
    "Primera versión.\n\n### Agregado\n\n- Vault.\n"
)


def _next(declared: str, entry: str) -> str:
    changelog = f"## [{declared}] - sin publicar\n\n{entry}\n\n## [0.1.0] - 2026-12-29\n"
    pyproject = f'version = "{declared}.dev0"\n'
    return str(publicar.release(pyproject, changelog, "2026-12-30")[2])


def test_a_release_drops_dev_and_then_opens_the_next_version() -> None:
    pyproject, changelog, version = publicar.release(PYPROJECT, CHANGELOG, "2026-12-30")
    assert version == "0.1.0"
    assert 'version = "0.1.0"' in pyproject
    assert "## [0.1.0] - 2026-12-30" in changelog
    assert publicar.entry(changelog, version).startswith("Primera versión.")

    pyproject, changelog, version = publicar.reopen(pyproject, changelog)
    assert version == "0.1.1.dev0"
    assert 'version = "0.1.1.dev0"' in pyproject
    assert changelog.index("## [0.1.1] - sin publicar") < changelog.index("## [0.1.0]")


@pytest.mark.parametrize(
    ("declared", "entry", "version"),
    [
        ("0.1.1", "### Corregido\n\n- Falla.", "0.1.1"),
        ("0.1.1", "### Corregido\n\n- Falla.\n\n### Agregado\n\n- Función.", "0.2.0"),
        ("0.1.1", "### Cambiado\n\n- Otra forma.", "0.2.0"),
        ("0.2.0", "### Seguridad\n\n- Falla.", "0.2.0"),
        ("1.0.0", "### Agregado\n\n- Función.", "1.0.0"),
    ],
    ids=["fix", "fix and addition", "change", "opened higher", "raised by hand"],
)
def test_the_sections_of_the_entry_give_the_number(
    declared: str, entry: str, version: str
) -> None:
    assert _next(declared, entry) == version


@pytest.mark.parametrize(
    "entry",
    ["Sin secciones.", "### Mejoras\n\n- Algo.", "- Suelto.\n\n### Agregado\n\n- Algo."],
    ids=["no section", "unknown section", "change outside a section"],
)
def test_a_change_outside_the_known_sections_is_refused(entry: str) -> None:
    with pytest.raises(publicar.NotPublishable):
        _next("0.1.1", entry)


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
