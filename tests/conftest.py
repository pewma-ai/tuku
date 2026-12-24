"""Configuración global y hooks de pytest para la suite de TUKU."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent / "tutorial" / "scripts"))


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
    """Deletes the `#todo:` lines of the vault's stylebook, as the install interview does."""
    libro = vault / "LIBRO-DE-ESTILO.md"
    texto = libro.read_text(encoding="utf-8")
    libro.write_text(
        "\n".join(x for x in texto.splitlines() if not x.startswith("#todo:")) + "\n",
        encoding="utf-8",
    )


def tarea_de_periodo(vault: Path, nombre: str, vence: str, detalle: str | None = None) -> None:
    """Agrega a mano, como el agente, una tarea de período en `tuku/agents/TAREAS.md`."""
    from tuku import agentic_core, period

    ruta = vault / agentic_core.TASKS_FILE
    detalle = period.with_field(detalle or f"iniciar {nombre}", nombre)
    fila = agentic_core.Task("abierta", vence.split()[0], "conserje", 0, detalle).line()
    ruta.write_text(ruta.read_text("utf-8").rstrip("\n") + "\n" + fila + "\n", encoding="utf-8")
