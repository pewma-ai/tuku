"""Do the relations between the vault's files still hold with this code?

These travel with every vault, under `tuku/tests/`, and `tuku doctor` runs them. They work
on a throwaway vault seeded from the pristine template, never on the author's files.
"""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import pytest

from tuku import cli
from tuku.init import init

NOW = datetime(2026, 8, 12, 9, 0)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init(tmp_path / "v", now=NOW)
    # The original also carries the code: the throwaway vault only needs the content.
    for part in ("src", "docs", "tests", "pyproject.toml", "uv.lock"):
        target = v / "tuku" / part
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink(missing_ok=True)
    return v


def tuku(vault: Path, *argv: str) -> None:
    assert cli.main([*argv, "--vault", str(vault)], now=NOW) == 0, argv


def text(vault: Path, relative: str) -> str:
    return (vault / relative).read_text(encoding="utf-8")


def snapshot(vault: Path) -> dict[str, bytes]:
    return {p.relative_to(vault).as_posix(): p.read_bytes() for p in vault.rglob("*.md")}


def test_a_new_vault_is_healthy(vault: Path) -> None:
    tuku(vault, "doctor")


def test_a_record_reaches_the_logbook(vault: Path) -> None:
    tuku(vault, "entry", "create", "--body", "Ordené la bodega.")

    assert "Ordené la bodega." in text(vault, "AHORA.md")
    assert "Ordené la bodega." in text(vault, "reportes/bitacoras/2026.md")


def test_a_pending_shows_in_its_views_until_closed(vault: Path) -> None:
    tuku(vault, "scope", "create", "casa")
    tuku(
        vault,
        "todo",
        "open",
        "--body",
        "pagar la luz",
        "--scope",
        "casa",
        "--due",
        "2026-08-14",
    )
    for view in ("PENDIENTES.md", "AHORA.md", "ambitos/RESUMEN-AMBITOS.md"):
        assert "pagar la luz" in text(vault, view), view

    tuku(vault, "todo", "close", "pagar la luz")

    assert "pagar la luz" not in text(vault, "PENDIENTES.md")
    assert "pagar la luz" in text(vault, "AHORA.md")  # the record of its closing
    tuku(vault, "doctor")


def test_renaming_keeps_every_link_alive(vault: Path) -> None:
    tuku(vault, "scope", "create", "casa")
    tuku(vault, "entry", "create", "--body", "Pinté el living.", "--scope", "casa")
    tuku(vault, "note", "create", "Colores", "--body", "Blanco hueso.", "--scope", "casa")
    tuku(vault, "regenerate", "index")
    assert "colores.md" in text(vault, "notas/index.md")

    tuku(vault, "scope", "rename", "casa", "hogar")

    assert (vault / "ambitos" / "hogar" / "hogar.md").is_file()
    assert "[hogar]" in text(vault, "AHORA.md")
    tuku(vault, "doctor", "link")
    tuku(vault, "doctor", "scope")


def test_regenerating_twice_changes_nothing(vault: Path) -> None:
    tuku(vault, "scope", "create", "casa")
    tuku(vault, "todo", "open", "--body", "regar", "--scope", "casa")
    tuku(vault, "regenerate")
    before = snapshot(vault)

    tuku(vault, "regenerate")

    assert snapshot(vault) == before
