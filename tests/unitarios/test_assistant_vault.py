"""El asistente sobre un vault: el tick, las tareas y la emisión a mano, sin git."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import assistant, assistant_core, init, todo
from tuku.cli import EXITO, RECHAZO, main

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
    return (vault / assistant_core.LOG_FILE).read_text("utf-8")


def tasks_of(vault: Path) -> list[assistant_core.Task]:
    return assistant_core.parse_tasks((vault / assistant_core.TASKS_FILE).read_text("utf-8"))


def test_init_seeds_the_corner_and_the_doctor_accepts_it(vault: Path) -> None:
    assert (vault / "agents" / "TAREAS.md").is_file()
    assert (vault / "agents" / "BITACORA.md").is_file()
    assert main(["doctor", "--vault", str(vault)], now=AHORA) == EXITO


def test_the_tick_opens_the_pending_logs_it_and_leaves_no_trace_the_second_time(
    vault: Path,
) -> None:
    now = datetime(2026, 9, 5, 6, 0)
    result = assistant.day_in_vault(vault, now=now)
    assert result.ok and "pagar los gastos comunes (2026-09-10)" in result.mensaje
    assert pending_bodies(vault) == [("pagar los gastos comunes", "2026-09-10")]
    log = log_of(vault)
    assert "**Último día procesado:** 2026-09-05" in log
    assert "## 2026-09-05" in log and "abrí el pendiente «pagar los gastos comunes»" in log
    before = snapshot(vault)
    again = assistant.day_in_vault(vault, now=datetime(2026, 9, 5, 18, 40))
    assert again.ok and "ya estaba al día" in again.mensaje
    assert snapshot(vault) == before


def test_the_tick_works_in_a_vault_without_the_corner_and_creates_it(vault: Path) -> None:
    for name in ("TAREAS.md", "BITACORA.md"):
        (vault / "agents" / name).unlink()
    assert assistant.day_in_vault(vault, now=datetime(2026, 9, 5, 6, 0)).ok
    assert assistant_core.log_cursor(log_of(vault)) == date(2026, 9, 5)
    assert tasks_of(vault) == []


def test_the_tick_reads_day_starts_from_the_book(vault: Path) -> None:
    book = vault / "LIBRO-DE-ESTILO.md"
    book.write_text(book.read_text("utf-8").replace('"06:00"', '"08:00"'), encoding="utf-8")
    assert (
        "no empieza" in assistant.day_in_vault(vault, now=datetime(2026, 9, 5, 7, 59)).mensaje
    )
    assert "procesado" in assistant.day_in_vault(vault, now=datetime(2026, 9, 5, 8, 0)).mensaje


def test_cadence_emit_by_hand_logs_only_when_log_exists(
    vault: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(
        ["agents", "cadence", "emit", "--vault", str(vault)], now=datetime(2026, 9, 5, 6, 30)
    )
    assert code == EXITO
    assert "pendientes abiertos: pagar los gastos comunes" in capsys.readouterr().out
    assert "abrí el pendiente «pagar los gastos comunes»" in log_of(vault)
    # A mano no mueve el cursor del tick.
    assert assistant_core.log_cursor(log_of(vault)) is None
    # Without the log file, emitting by hand does not create it.
    v2 = init.init(tmp_path / "v2", home=RAIZ_REPO, now=AHORA)
    (v2 / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    (v2 / assistant_core.LOG_FILE).unlink()
    assert assistant.emit_in_vault(v2, now=datetime(2026, 9, 5, 6, 30)).ok
    assert not (v2 / assistant_core.LOG_FILE).exists()
    assert pending_bodies(v2) == [("pagar los gastos comunes", "2026-09-10")]


def test_the_tasks_by_the_cli(vault: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 9, 5, 7, 0)
    base = ["--vault", str(vault)]
    assert main(["agents", "task", "next", *base], now=now) == RECHAZO
    out = capsys.readouterr()
    assert "sin tareas" in out.out and out.err == ""
    opened = ["agents", "task", "open", "--body", "revisar enlaces rotos", *base]
    assert main(opened, now=now) == EXITO
    assert main(opened, now=now) == EXITO
    assert [t.detail for t in tasks_of(vault)] == ["revisar enlaces rotos"]
    assert main(["agents", "task", "list", *base], now=now) == EXITO
    assert "abierta, vence 2026-09-05, conserje" in capsys.readouterr().out
    assert main(["agents", "task", "next", *base], now=now) == EXITO
    assert "conserje: revisar enlaces rotos" in capsys.readouterr().out
    closed = [
        "agents",
        "task",
        "close",
        "revisar enlaces rotos",
        "--reason",
        "sin rotos",
        *base,
    ]
    assert main(closed, now=now) == EXITO
    assert tasks_of(vault) == []
    assert "tarea cerrada: revisar enlaces rotos. sin rotos" in log_of(vault)
    assert main(["agents", "task", "close", "inexistente", *base], now=now) == RECHAZO
    assert "no hay una tarea" in capsys.readouterr().err


def test_a_task_due_later_is_not_next_and_a_level_is_kept(vault: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    now = datetime(2026, 9, 5, 7, 0)
    base = ["--vault", str(vault)]
    args = ["agents", "task", "open", "--body", "redactar el cierre", *base]
    assert main([*args, "--due", "2026-09-07", "--level", "contralor"], now=now) == EXITO
    assert main(["agents", "task", "next", *base], now=now) == RECHAZO
    assert main(["agents", "task", "next", *base], now=datetime(2026, 9, 7, 7, 0)) == EXITO
    assert "contralor: redactar el cierre" in capsys.readouterr().out


def test_log_by_hand_marks_what_needs_the_author(vault: Path) -> None:
    now = datetime(2026, 9, 5, 7, 0)
    base = ["--vault", str(vault)]
    assert (
        main(["agents", "log", "--body", "no pude abrir el portal", "--ask", *base], now=now)
        == EXITO
    )
    assert (
        main(["agents", "log", "--body", "no pude abrir el portal", "--ask", *base], now=now)
        == EXITO
    )
    log = log_of(vault)
    assert log.count("no pude abrir el portal") == 1
    assert "- [ ] (07:00) no pude abrir el portal" in log
