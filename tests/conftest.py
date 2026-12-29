"""Configuración global y hooks de pytest para la suite de Tuku."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from tuku.agentic_core import Task

RAIZ_REPO = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(RAIZ_REPO / "tests" / "tutorial" / "scripts"))


@pytest.fixture(autouse=True)
def _tuku_home_aislado(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ningún test lee ni escribe el `~/.tuku` de la máquina."""
    monkeypatch.setenv("TUKU_HOME", str(tmp_path_factory.mktemp("tuku-home")))
    monkeypatch.delenv("TUKU_VAULT", raising=False)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--unittests",
        "--unit",
        action="store_true",
        default=False,
        help="Ejecutar únicamente los tests unitarios (tests/unitarios/ y tests/vault/)",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    for item in items:
        item_path = str(getattr(item, "path", getattr(item, "fspath", "")))
        if "tests/unitarios" in item_path or "tests/vault" in item_path:
            item.add_marker(pytest.mark.unitario)
            item.add_marker(pytest.mark.unit)

    if config.getoption("--unittests") or config.getoption("--unit"):
        seleccionados: list[pytest.Item] = []
        deseleccionados: list[pytest.Item] = []
        for item in items:
            if item.get_closest_marker("unitario") is not None:
                seleccionados.append(item)
            else:
                deseleccionados.append(item)

        config.hook.pytest_deselected(items=deseleccionados)
        items[:] = seleccionados


#: El instante que los tests le dan a los casos de uso: miércoles 12 de agosto de 2026, 09:00.
AHORA = datetime(2026, 8, 12, 9, 0)


def resolver_el_libro(vault: Path) -> None:
    """Postpones what the stylebook still asks the author, so `context` has no notice."""
    libro = vault / "LIBRO-DE-ESTILO.md"
    texto = libro.read_text(encoding="utf-8")
    libro.write_text(texto.replace("(falta:", "(más adelante, 2026-08-12:"), encoding="utf-8")


def tarea_de_periodo(vault: Path, nombre: str, vence: str, detalle: str | None = None) -> None:
    """Agrega a mano, como el agente, una tarea de período en `tuku/agents/TAREAS.md`."""
    from tuku import agentic_core, period

    ruta = vault / agentic_core.TASKS_FILE
    detalle = period.with_field(detalle or f"iniciar {nombre}", nombre)
    fila = agentic_core.Task("abierta", vence.split()[0], "conserje", 0, detalle).line()
    ruta.write_text(ruta.read_text("utf-8").rstrip("\n") + "\n" + fila + "\n", encoding="utf-8")


def seed(tmp_path: Path, now: datetime | None = AHORA) -> Path:
    """A new vault in `tmp_path / "v"`, seeded from the checkout's template."""
    from tuku import init

    return init.init(tmp_path / "v", home=RAIZ_REPO, now=now)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    return seed(tmp_path)


def cli(vault: Path, *argv: str, now: datetime = AHORA) -> int:
    from tuku.cli import main

    return main([*argv, "--vault", str(vault)], now=now)


def write_files(root: Path, files: dict[str, str]) -> Path:
    for relative, content in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def read(vault: Path, *parts: str) -> str:
    return vault.joinpath(*parts).read_text(encoding="utf-8")


def bytes_snapshot(vault: Path) -> dict[str, bytes]:
    return {str(p.relative_to(vault)): p.read_bytes() for p in vault.rglob("*") if p.is_file()}


def md_snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def tasks_of(vault: Path) -> list[Task]:
    """The rows of `tuku/agents/TAREAS.md`."""
    from tuku import agentic_core

    text = (vault / agentic_core.TASKS_FILE).read_text("utf-8")
    return agentic_core.parse_tasks(text)


def write_tasks(vault: Path, *rows: str) -> None:
    from tuku import agentic_core

    text = agentic_core.EMPTY_TASKS + "".join(f"{row}\n" for row in rows)
    (vault / agentic_core.TASKS_FILE).write_text(text, encoding="utf-8")
