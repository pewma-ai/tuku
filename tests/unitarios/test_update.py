"""Actualizar: original anterior, vault y original nuevo."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from tuku import _dist, install, update
from tuku.update import Action

NOW = datetime(2026, 8, 10, 7, 50)


@pytest.mark.parametrize(
    ("old", "mine", "new", "expected"),
    [
        (b"a", b"a", b"b", Action.REPLACE),
        (b"a", b"mio", b"a", Action.KEEP),
        (b"a", b"mio", b"b", Action.MERGE),
        (b"a", b"a", None, Action.REMOVE),
        (b"a", b"mio", None, Action.MERGE),
        (b"a", None, b"b", Action.MERGE),
        (None, None, b"b", Action.ADD),
        (None, b"mio", b"b", Action.MERGE),
        (b"a", b"b", b"b", None),
    ],
)
def test_classify(
    old: bytes | None, mine: bytes | None, new: bytes | None, expected: Action | None
) -> None:
    assert update.classify("tuku/docs/x.md", old, mine, new) == expected


def test_a_modified_doctor_is_restored() -> None:
    assert update.classify(update.DOCTOR, b"a", b"mio", b"a") is Action.REPLACE


def _append(path: Path, line: str) -> None:
    path.write_text(path.read_text("utf-8") + line, encoding="utf-8")


def test_update_replaces_keeps_and_leaves_the_clash_to_merge(tmp_path: Path) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    install.install(vault, package=old, now=NOW)
    _append(vault / "LIBRO-DE-ESTILO.md", "regla del autor\n")
    _append(vault / "AGENTS.md", "del autor\n")
    _append(vault / "tuku" / "agents" / "PIZARRA.md", "aviso del autor\n")
    for rel in ("AGENTS.md", "tuku/docs/brief.md", "tuku/agents/PIZARRA.md"):
        _append(new / rel, "de TUKU 2.0\n")

    text, backup = update.update(vault, write=True, now=NOW, package=new)

    assert backup is not None and "1 por fusionar" in text
    assert "de TUKU 2.0" in (vault / "tuku" / "docs" / "brief.md").read_text("utf-8")
    assert "regla del autor" in (vault / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    assert (vault / "AGENTS.md").read_text("utf-8").endswith("del autor\n")
    assert "de TUKU 2.0" in (backup / "conflictos" / "AGENTS.md.nuevo").read_text("utf-8")
    assert (backup / "conflictos" / "AGENTS.md.original").is_file()
    assert "de TUKU 2.0" not in (vault / "tuku" / "agents" / "PIZARRA.md").read_text("utf-8")
    assert 'version = "2.0"' in (vault / "tuku" / "pyproject.toml").read_text("utf-8")


def test_without_apply_the_vault_stays_as_it_is(tmp_path: Path) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    install.install(vault, package=old, now=NOW)

    _, backup = update.update(vault, write=False, now=NOW, package=new)

    assert backup is None
    assert 'version = "1.0"' in (vault / "tuku" / "pyproject.toml").read_text("utf-8")
