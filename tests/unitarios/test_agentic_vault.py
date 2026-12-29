"""Los agentes sobre un vault: el tick, la bitácora y la emisión a mano, sin git."""

from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import agentic, agentic_core, init, todo
from tuku.cli import EXITO, main

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent

CADENCES = """\
---
type: Cadences
description: "Lo que vuelve en personal."
---

## Gastos comunes

**Cuándo:** el día 10 de cada mes
**Emite:** pendiente con fecha
**Texto:** pagar los gastos comunes
"""


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    (v / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    return v


def snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def pending_bodies(vault: Path) -> list[tuple[str, str]]:
    return [
        (f.cuerpo, f.vence) for f in todo.filas((vault / "PENDIENTES.md").read_text("utf-8"))
    ]


def log_of(vault: Path) -> str:
    return (vault / agentic_core.LOG_FILE).read_text("utf-8")


def tasks_of(vault: Path) -> list[agentic_core.Task]:
    return agentic_core.parse_tasks((vault / agentic_core.TASKS_FILE).read_text("utf-8"))


def write_tasks(vault: Path, *rows: str) -> None:
    text = agentic_core.EMPTY_TASKS + "\n".join(rows) + "\n"
    (vault / agentic_core.TASKS_FILE).write_text(text, encoding="utf-8")


def test_init_seeds_the_corner_and_the_doctor_accepts_it(vault: Path) -> None:
    assert (vault / "tuku" / "agents" / "TAREAS.md").is_file()
    assert (vault / "tuku" / "agents" / "BITACORA.md").is_file()
    assert main(["doctor", "--vault", str(vault)], now=AHORA) == EXITO


def test_the_tick_opens_the_pending_logs_it_and_leaves_no_trace_the_second_time(
    vault: Path,
) -> None:
    now = datetime(2026, 9, 5, 6, 0)
    result = agentic.day_in_vault(vault, now=now)
    assert result.ok and "día 2026-09-05 procesado" in result.mensaje
    assert pending_bodies(vault) == []
    log = log_of(vault)
    assert "**Último día procesado:** 2026-09-05" in log
    assert main(["doctor", "--vault", str(vault)], now=now) == EXITO
    before = snapshot(vault)
    again = agentic.day_in_vault(vault, now=datetime(2026, 9, 5, 18, 40))
    assert again.ok and "ya estaba al día" in again.mensaje
    assert snapshot(vault) == before


def test_the_tick_works_in_a_vault_without_the_corner_and_creates_it(vault: Path) -> None:
    for name in ("TAREAS.md", "BITACORA.md"):
        (vault / "tuku" / "agents" / name).unlink()
    assert agentic.day_in_vault(vault, now=datetime(2026, 9, 5, 6, 0)).ok
    assert agentic_core.log_cursor(log_of(vault)) == date(2026, 9, 5)
    assert tasks_of(vault) == []


def test_the_tick_reads_day_starts_from_the_book(vault: Path) -> None:
    book = vault / "LIBRO-DE-ESTILO.md"
    book.write_text(book.read_text("utf-8").replace('"06:00"', '"08:00"'), encoding="utf-8")
    assert "no empieza" in agentic.day_in_vault(vault, now=datetime(2026, 9, 5, 7, 59)).mensaje
    assert "procesado" in agentic.day_in_vault(vault, now=datetime(2026, 9, 5, 8, 0)).mensaje


def test_cadence_emit_by_hand_logs_only_when_log_exists(
    vault: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(["agents", "cadences", "--vault", str(vault)], now=datetime(2026, 9, 5, 6, 30))
    assert code == EXITO
    assert "pendientes abiertos: pagar los gastos comunes" in capsys.readouterr().out
    assert "abrí el pendiente «pagar los gastos comunes»" in log_of(vault)
    # A mano no mueve el cursor del tick.
    assert agentic_core.log_cursor(log_of(vault)) is None
    # Without the log file, emitting by hand does not create it.
    v2 = init.init(tmp_path / "v2", home=RAIZ_REPO, now=AHORA)
    (v2 / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    (v2 / agentic_core.LOG_FILE).unlink()
    assert agentic.emit_in_vault(v2, now=datetime(2026, 9, 5, 6, 30)).ok
    assert not (v2 / agentic_core.LOG_FILE).exists()
    assert pending_bodies(v2) == [("pagar los gastos comunes", "2026-09-10")]


def test_the_retired_subcommands_are_gone(capsys) -> None:  # type: ignore[no-untyped-def]
    retiradas = (
        ["task", "list"],
        ["learn", "--body", "x"],
        ["log", "--body", "x", "--ask"],
        ["report"],
    )
    for retired in retiradas:
        with pytest.raises(SystemExit) as out:
            main(["agents", *retired])
        assert out.value.code != EXITO
    assert "task" not in capsys.readouterr().out


def test_log_by_hand_writes_one_line_and_does_not_repeat_it(vault: Path) -> None:
    now = datetime(2026, 9, 5, 7, 0)
    args = ["agents", "log", "--body", "no pude abrir el portal", "--vault", str(vault)]
    assert main(args, now=now) == EXITO
    assert main(args, now=now) == EXITO
    log = log_of(vault)
    assert log.count("no pude abrir el portal") == 1
    assert "- (07:00) no pude abrir el portal" in log


def test_due_groups_filters_and_returns_json_without_writing(vault: Path) -> None:
    write_tasks(
        vault,
        "| abierta | 2026-08-12 06:00 | conserje | 2 | revisar cadencias |",
        "| abierta | 2026-08-11 | asistente | 1 | registrar hito |",
        "| en curso | 2026-08-11 | reportero | 0 | ya tomada |",
        "| abierta | 2026-08-13 | escribiente | 0 | futura |",
    )
    before = snapshot(vault)
    result = agentic.due_in_vault(vault, now=AHORA)
    assert result.ok
    assert result.mensaje == (
        "asistente:\n"
        "- 2026-08-11: registrar hito\n"
        "conserje:\n"
        "- 2026-08-12 06:00: revisar cadencias"
    )
    filtered = agentic.due_in_vault(vault, now=AHORA, agente="conserje", json=True)
    assert filtered.ok
    assert json.loads(filtered.mensaje) == [
        {
            "agente": "conserje",
            "tareas": [
                {
                    "vence": "2026-08-12 06:00",
                    "skill": "",
                    "detalle": "revisar cadencias",
                    "intentos": 2,
                }
            ],
        }
    ]
    assert agentic.due_in_vault(vault, now=AHORA, agente="escribiente").mensaje == (
        "sin tareas vencidas."
    )
    assert snapshot(vault) == before


def test_take_and_release_apply_only_real_changes(vault: Path) -> None:
    write_tasks(
        vault,
        "| abierta | 2026-08-12 06:00 | conserje | 0 | revisar cadencias |",
        "| abierta | 2026-08-11 | asistente | 0 | de otro agente |",
        "| en curso | 2026-08-11 | conserje | 0 | ya tomada |",
    )
    taken = agentic.take_in_vault(vault, level="conserje", now=AHORA)
    assert taken.ok and taken.mensaje == "conserje: 1 tarea(s) en curso."
    assert [(t.detail, t.state) for t in tasks_of(vault)] == [
        ("revisar cadencias", "en curso"),
        ("de otro agente", "abierta"),
        ("ya tomada", "en curso"),
    ]
    before = snapshot(vault)
    repeated = agentic.take_in_vault(vault, level="conserje", now=AHORA)
    assert repeated.ok and repeated.mensaje == "sin tareas vencidas que tomar."
    assert snapshot(vault) == before

    released = agentic.release_in_vault(vault, level="conserje")
    assert released.ok and released.mensaje == "conserje: 2 tarea(s) devueltas a abierta."
    assert [(t.detail, t.state) for t in tasks_of(vault)] == [
        ("revisar cadencias", "abierta"),
        ("de otro agente", "abierta"),
        ("ya tomada", "abierta"),
    ]
    before = snapshot(vault)
    repeated = agentic.release_in_vault(vault, level="conserje")
    assert repeated.ok and repeated.mensaje == "sin tareas en curso que liberar."
    assert snapshot(vault) == before


@pytest.mark.parametrize("flag", ["--agent", "--agente"])
def test_due_take_and_release_commands(
    flag: str, vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_tasks(vault, "| abierta | 2026-08-12 06:00 | conserje | 4 | revisar |")
    assert (
        main(
            [
                "agents",
                "due",
                flag,
                "conserje",
                "--json",
                "--vault",
                str(vault),
            ],
            now=AHORA,
        )
        == EXITO
    )
    assert json.loads(capsys.readouterr().out) == [
        {
            "agente": "conserje",
            "tareas": [
                {"vence": "2026-08-12 06:00", "skill": "", "detalle": "revisar", "intentos": 4}
            ],
        }
    ]
    assert main(["agents", "take", "conserje", "--vault", str(vault)], now=AHORA) == EXITO
    assert capsys.readouterr().out == "conserje: 1 tarea(s) en curso.\n"
    assert [t.state for t in tasks_of(vault)] == ["en curso"]
    assert main(["agents", "release", "conserje", "--vault", str(vault)], now=AHORA) == EXITO
    assert capsys.readouterr().out == "conserje: 1 tarea(s) devueltas a abierta.\n"
    assert [t.state for t in tasks_of(vault)] == ["abierta"]


def test_a_tick_keeps_the_old_agent_logs_that_something_still_links(vault: Path) -> None:
    logs = vault / "tuku" / "agents" / "conserje" / "bitacora"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / "2026-06-01-ronda.md").write_text("[antes](2026-05-01-ronda.md)\n", "utf-8")
    (logs / "2026-05-01-ronda.md").write_text("ronda\n", "utf-8")
    (logs / "2026-04-01-ronda.md").write_text("[otra](2026-03-01-ronda.md)\n", "utf-8")
    (logs / "2026-03-01-ronda.md").write_text("ronda\n", "utf-8")
    (vault / agentic_core.LOG_FILE).write_text(
        f"{agentic_core.EMPTY_LOG}\n## 2026-08-05\n\n"
        "- (08:40) borré de la pizarra ([bitácora](conserje/bitacora/2026-06-01-ronda.md))\n",
        "utf-8",
    )

    agentic.day_in_vault(vault, now=datetime(2026, 8, 10, 8, 0))

    assert sorted(p.name for p in logs.glob("2026-*.md")) == [
        "2026-05-01-ronda.md",
        "2026-06-01-ronda.md",
    ]


def test_a_task_under_a_former_agent_name_belongs_to_the_new_one() -> None:
    (row,) = agentic_core.parse_tasks("| abierta | 2026-08-13 | escriba | 0 | futura |\n")
    assert row.level == "escribiente"
