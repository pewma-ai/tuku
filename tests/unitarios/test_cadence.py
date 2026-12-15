"""Cadencias de calendario: la gramática de `Cuándo`, sus fechas y la emisión idempotente."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import cadence, context, init, todo
from tuku.cli import EXITO, main

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
HOY = AHORA.date()  # miércoles 2026-08-12


def schedule(text: str) -> cadence.Schedule:
    result = cadence.parse_when(text)
    assert isinstance(result, cadence.Schedule), result
    return result


def due_dates(text: str, low: date, high: date) -> list[str]:
    return [o.due.isoformat() for o in schedule(text).occurrences(low, high)]


def test_monthly_day_falls_on_each_month() -> None:
    assert due_dates("el día 10 de cada mes", date(2026, 8, 12), date(2026, 11, 1)) == [
        "2026-09-10",
        "2026-10-10",
    ]


def test_day_past_month_end_falls_on_its_last_day() -> None:
    dates = due_dates("el día 31 de cada mes", date(2027, 2, 1), date(2027, 4, 30))
    assert dates == ["2027-02-28", "2027-03-31", "2027-04-30"]
    assert due_dates("el día 31 de cada mes", date(2028, 2, 1), date(2028, 2, 29)) == [
        "2028-02-29"
    ]


def test_listed_months_repeat_every_year() -> None:
    text = "el día 10 de abril, junio, septiembre y noviembre"
    assert due_dates(text, date(2026, 8, 12), date(2027, 6, 30)) == [
        "2026-09-10",
        "2026-11-10",
        "2027-04-10",
        "2027-06-10",
    ]


def test_one_month_is_annual() -> None:
    assert due_dates("el día 26 de octubre", date(2026, 8, 12), date(2028, 1, 1)) == [
        "2026-10-26",
        "2027-10-26",
    ]


def test_month_range_may_wrap_the_year() -> None:
    text = "el día 5 de cada mes, de noviembre a febrero"
    assert due_dates(text, date(2026, 10, 1), date(2027, 3, 31)) == [
        "2026-11-05",
        "2026-12-05",
        "2027-01-05",
        "2027-02-05",
    ]


def test_weekly_falls_on_the_weekday() -> None:
    assert due_dates("cada jueves", date(2026, 8, 12), date(2026, 8, 27)) == [
        "2026-08-13",
        "2026-08-20",
        "2026-08-27",
    ]
    assert due_dates("cada miércoles", date(2026, 8, 12), date(2026, 8, 12)) == ["2026-08-12"]


def test_window_across_month_end_opens_at_the_start_and_is_due_at_the_end() -> None:
    found = schedule("del día 31 al día 4 de cada mes").occurrences(
        date(2026, 8, 12), date(2026, 9, 29)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in found] == [
        ("2026-08-31", "2026-09-04")
    ]
    short = schedule("del día 31 al día 4 de cada mes").occurrences(
        date(2027, 2, 1), date(2027, 2, 28)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in short] == [
        ("2027-02-28", "2027-03-04")
    ]


def test_window_inside_a_month() -> None:
    found = schedule("del día 5 al día 10 de cada mes").occurrences(
        date(2026, 8, 7), date(2026, 8, 31)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in found] == [
        ("2026-08-05", "2026-08-10")
    ]


def test_event_is_not_calendar_and_garbage_is_explained() -> None:
    assert cadence.parse_when("al entrar en descanso, el jueves") is None
    explanation = cadence.parse_when("cuando se pueda")
    assert isinstance(explanation, str) and "no entiendo" in explanation
    bad_day = cadence.parse_when("el día 32 de cada mes")
    assert isinstance(bad_day, str) and "1 a 31" in bad_day


CADENCES = """\
## Gastos comunes

**Cuándo:** el día 10 de cada mes
**Emite:** pendiente con fecha
**Texto:** pagar los gastos comunes

### Historia
- 2026-08-09: se paga el mismo día.

## Pasaje de bus

**Cuándo:** al entrar en descanso
**Emite:** pendiente con fecha
**Texto:** comprar el pasaje de bus
"""


def test_parse_reads_fields_and_stops_at_subheadings() -> None:
    first, second = cadence.parse(CADENCES, "ambitos/personal/CADENCIAS.md", "personal")
    assert (first.name, first.when, first.emits, first.text, first.scope) == (
        "Gastos comunes",
        "el día 10 de cada mes",
        "pendiente con fecha",
        "pagar los gastos comunes",
        "personal",
    )
    assert first.emitted_until is None
    assert second.when == "al entrar en descanso"


def test_cursor_is_added_after_the_last_field_and_then_replaced() -> None:
    once = cadence.with_cursor(CADENCES, "Gastos comunes", date(2026, 8, 19))
    assert (
        "**Texto:** pagar los gastos comunes\n**Emitida hasta:** 2026-08-19\n\n### Historia"
        in once
    )
    twice = cadence.with_cursor(once, "Gastos comunes", date(2026, 8, 26))
    assert twice.count("Emitida hasta") == 1 and "2026-08-26" in twice
    assert cadence.parse(twice, "x", None)[0].emitted_until == date(2026, 8, 26)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    (v / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    return v


def pending_bodies(vault: Path) -> list[tuple[str, str]]:
    return [
        (f.cuerpo, f.vence) for f in todo.filas((vault / "PENDIENTES.md").read_text("utf-8"))
    ]


def test_emit_opens_what_falls_in_the_window_and_leaves_a_cursor(vault: Path) -> None:
    # Hoy es el 12; la ventana de 7 días llega al 19 y el día 10 de agosto ya pasó.
    assert cadence.emit_in_vault(vault, now=AHORA).ok
    assert pending_bodies(vault) == []
    later = datetime(2026, 9, 3, 6, 0)
    result = cadence.emit_in_vault(vault, now=later)
    assert result.ok and "pagar los gastos comunes (2026-09-10)" in result.mensaje
    assert pending_bodies(vault) == [("pagar los gastos comunes", "2026-09-10")]
    text = (vault / "ambitos/personal/CADENCIAS.md").read_text("utf-8")
    assert "**Emitida hasta:** 2026-09-10" in text


def test_emit_twice_leaves_no_trace(vault: Path) -> None:
    later = datetime(2026, 9, 5, 6, 0)
    cadence.emit_in_vault(vault, now=later)
    before = {p: p.read_text("utf-8") for p in vault.rglob("*.md")}
    again = cadence.emit_in_vault(vault, now=later)
    assert again.ok and again.mensaje == "sin cadencias que emitir."
    assert {p: p.read_text("utf-8") for p in vault.rglob("*.md")} == before


def test_a_closed_pending_is_not_emitted_again(vault: Path) -> None:
    day = datetime(2026, 9, 5, 6, 0)
    cadence.emit_in_vault(vault, now=day)
    todo.cerrar_en_vault(vault, body="pagar los gastos comunes", now=day)
    cadence.emit_in_vault(vault, now=datetime(2026, 9, 6, 6, 0))
    assert pending_bodies(vault) == []


def test_the_next_occurrence_waits_while_the_previous_pending_is_open(vault: Path) -> None:
    cadence.emit_in_vault(vault, now=datetime(2026, 9, 5, 6, 0))
    result = cadence.emit_in_vault(vault, now=datetime(2026, 10, 5, 6, 0))
    assert result.ok and "esperan al pendiente anterior" in result.mensaje
    assert pending_bodies(vault) == [("pagar los gastos comunes", "2026-09-10")]
    text = (vault / "ambitos/personal/CADENCIAS.md").read_text("utf-8")
    assert "**Emitida hasta:** 2026-10-04" not in text
    # Reemplazar lo decide el agente: cierra el viejo y la cadencia sigue.
    todo.cerrar_en_vault(
        vault, body="pagar los gastos comunes", now=datetime(2026, 10, 5, 6, 0)
    )
    cadence.emit_in_vault(vault, now=datetime(2026, 10, 5, 6, 0))
    assert pending_bodies(vault) == [("pagar los gastos comunes", "2026-10-10")]


def test_event_and_unreadable_cadences_are_not_emitted_and_warn(vault: Path) -> None:
    (vault / "ambitos" / "personal" / "CADENCIAS.md").write_text(
        CADENCES + "\n## Rara\n\n**Cuándo:** cuando se pueda\n**Emite:** pendiente con fecha\n"
        "**Texto:** algo\n",
        encoding="utf-8",
    )
    result = cadence.emit_in_vault(vault, now=datetime(2026, 9, 5, 6, 0))
    assert result.ok and any("no entiendo" in aviso for aviso in result.avisos)
    assert [b for b, _ in pending_bodies(vault)] == ["pagar los gastos comunes"]


def test_hasta_ends_a_temporary_cadence(vault: Path) -> None:
    text = CADENCES.replace(
        "**Texto:** pagar los gastos comunes",
        "**Texto:** pagar los gastos comunes\n**Hasta:** 2026-09-01",
    )
    (vault / "ambitos" / "personal" / "CADENCIAS.md").write_text(text, encoding="utf-8")
    cadence.emit_in_vault(vault, now=datetime(2026, 9, 5, 6, 0))
    assert pending_bodies(vault) == []


def test_context_cadence_lists_the_assistants_and_skips_archived_scopes(vault: Path) -> None:
    (vault / "agents" / "CADENCIAS_AGENTES.md").write_text(
        "## Plan del período\n\n**Cuándo:** cada viernes\n**Emite:** tarea\n", encoding="utf-8"
    )
    archived = vault / "ambitos" / "ARCHIVADOS" / "viejo"
    archived.mkdir(parents=True)
    (archived / "CADENCIAS.md").write_text(
        CADENCES.replace("Gastos", "Viejos"), encoding="utf-8"
    )
    result = context.del_vault(vault, "cadence", now=AHORA)
    assert result.ok
    assert (
        "## Plan del período" in result.mensaje
        and "origen: agents/CADENCIAS_AGENTES.md" in result.mensaje
    )
    assert "## Gastos comunes" in result.mensaje
    assert "Viejos" not in result.mensaje


def test_the_command_runs_by_hand_and_is_named_in_the_cli(vault: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    code = main(
        ["assistant", "cadence", "emit", "--vault", str(vault)], now=datetime(2026, 9, 5, 6, 0)
    )
    assert code == EXITO
    assert "pendientes abiertos: pagar los gastos comunes" in capsys.readouterr().out
