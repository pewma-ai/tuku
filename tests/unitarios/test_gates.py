"""Los filtros sin LLM: qué dejan para un agente y qué resuelven solos."""

import shutil
from datetime import datetime
from pathlib import Path

import pytest

from tuku import agentic_core, gates
from tuku.cli import main

NOW = datetime(2026, 8, 12, 9, 0)
TEMPLATE = Path(__file__).parents[2] / "template" / "vanilla"


@pytest.fixture
def vault(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("TUKU_NOW", "2026-08-12 09:00")
    shutil.copytree(TEMPLATE, tmp_path / "v")
    return tmp_path / "v"


def gate(vault: Path, skill: str) -> str:
    result = gates.gate_in_vault(vault, skill=skill, now=NOW)
    assert result.ok
    return result.mensaje


def write_tasks(vault: Path, *rows: str) -> None:
    text = agentic_core.EMPTY_TASKS + "".join(f"{r}\n" for r in rows)
    (vault / agentic_core.TASKS_FILE).write_text(text, "utf-8")


def record(vault: Path, body: str, day: str) -> None:
    with pytest.MonkeyPatch.context() as env:
        env.setenv("TUKU_NOW", f"{day} 10:00")
        assert main(["entry", "create", "--body", body, "--vault", str(vault)]) == 0


def test_consolidar_speaks_with_three_records_of_a_scope_or_two_alike(vault: Path) -> None:
    record(vault, "compré cuadernos", "2026-08-11")
    record(vault, "vendí dos resmas", "2026-08-11")
    assert gate(vault, "consolidar") == ""
    record(vault, "llegó el proveedor", "2026-08-11")
    assert "3 registros" in gate(vault, "consolidar")


def test_radar_is_silent_the_day_it_ran_and_when_nothing_happened(vault: Path) -> None:
    (vault / "reportes/radar").mkdir(parents=True, exist_ok=True)
    (vault / "reportes/radar/2026-08-10-radar.md").write_text("x", "utf-8")
    assert gate(vault, "radar") == ""
    record(vault, "llegó el proveedor", "2026-08-11")
    assert "1 registros" in gate(vault, "radar")
    (vault / "reportes/radar/2026-08-12-radar.md").write_text("x", "utf-8")
    assert gate(vault, "radar") == ""


def test_ronda_reports_the_new_period_once(vault: Path) -> None:
    assert main(["agents", "stylebook", "set-periods", "turno", "--vault", str(vault)]) == 0
    write_tasks(
        vault,
        "| abierta | 2026-08-12 06:00 | conserje | 0 | | iniciar turno (período: turno) |",
        "| abierta | 2026-08-19 06:00 | conserje | 0 | | iniciar turno (período: turno) |",
        "| abierta | 2026-08-12 06:00 | estratega | 0 | `radar` | |",
    )
    assert "empezó el período «turno»" in gate(vault, "ronda-del-dia")
    # Said again the same day: the worker does not repeat the same finding.
    assert "empezó el período «turno»" in gate(vault, "ronda-del-dia")


def test_revisar_cadencias_writes_the_rows_and_leaves_what_has_no_date(vault: Path) -> None:
    write_tasks(vault)
    assert gate(vault, "revisar-cadencias") == ""
    rows = agentic_core.parse_tasks((vault / agentic_core.TASKS_FILE).read_text("utf-8"))
    assert {"`ronda-del-dia`", "`limpiar`", "`radar`"} <= {t.skill for t in rows}
    scope = next((vault / "ambitos").glob("*/"))
    (scope / "CADENCIAS.md").write_text(
        "# Cadencias\n\n## 1. Pasajes\n**Cuándo:** si viajo\n**Emite:** pendiente con fecha\n"
        "**Texto:** comprar pasajes\n",
        "utf-8",
    )
    assert "«1. Pasajes», evaluar hoy 2026-08-12: si viajo" in gate(vault, "revisar-cadencias")
