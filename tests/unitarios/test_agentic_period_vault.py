"""Los períodos sobre un vault: la tarea de período, el tick y el archivo, sin git."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from conftest import AHORA, tarea_de_periodo
from tuku import agentic, agentic_core, init, period
from tuku.cli import EXITO, main

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent

CADENCES = """\
---
type: Cadences
description: "Lo que vuelve en personal."
---

## Avisar al colegio

**Cuándo:** al entrar en fin de semana
**Emite:** pendiente con fecha
**Texto:** avisar al colegio que no despacho
"""

FRI = datetime(2026, 10, 9, 8, 30)
SAT = datetime(2026, 10, 10, 8, 30)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    (v / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    return v


def snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def run(vault: Path, now: datetime, *args: str) -> int:
    return main([*args, "--vault", str(vault)], now=now)


def ahora_period(vault: Path) -> str | None:
    return period.read((vault / "AHORA.md").read_text("utf-8"))


def tasks_of(vault: Path) -> list[agentic_core.Task]:
    return agentic_core.parse_tasks((vault / agentic_core.TASKS_FILE).read_text("utf-8"))


def test_the_chain_runs_from_a_friday_decision_to_the_saturday_tick(vault: Path) -> None:
    tarea_de_periodo(vault, "fin de semana", "2026-10-10")
    [task] = tasks_of(vault)
    assert (task.due, task.period, task.state) == ("2026-10-10", "fin de semana", "abierta")
    assert ahora_period(vault) is None

    assert agentic.day_in_vault(vault, now=SAT).ok
    assert ahora_period(vault) == "fin de semana"
    assert [t.detail for t in tasks_of(vault)] == []
    log = (vault / agentic_core.LOG_FILE).read_text("utf-8")
    assert "período: fin de semana desde 2026-10-10" in log
    assert "tarea cerrada: iniciar fin de semana (período: fin de semana). aplicada" in log
    # las vistas rehechas y el archivo siguen sanos con `period` en el frontmatter
    assert main(["doctor", "--vault", str(vault)], now=SAT) == EXITO

    before = snapshot(vault)
    assert agentic.day_in_vault(vault, now=datetime(2026, 10, 10, 21, 0)).ok
    assert snapshot(vault) == before


def test_the_period_survives_archiving_and_other_commands(vault: Path) -> None:
    tarea_de_periodo(vault, "fin de semana", "2026-10-09")
    agentic.day_in_vault(vault, now=FRI)
    assert ahora_period(vault) == "fin de semana"
    run(vault, FRI, "entry", "create", "--body", "Armé los pedidos.", "--scope", "personal")
    # tres semanas después: el día de arriba ya salió de la ventana y se archivó
    later = datetime(2026, 10, 31, 8, 30)  # a Saturday
    agentic.day_in_vault(vault, now=later)
    assert any((vault / "reportes" / "bitacoras").glob("*.md"))
    assert ahora_period(vault) == "fin de semana"
