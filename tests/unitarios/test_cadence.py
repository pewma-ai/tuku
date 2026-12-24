"""Cadencias de calendario: la gramática de `Cuándo`, sus fechas y la emisión idempotente."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import cadence, context, init, todo

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
HOY = AHORA.date()  # miércoles 2026-08-12


def schedule(text: str) -> cadence.Schedule:
    result = cadence.parse_when(text)
    assert isinstance(result, cadence.Schedule), result
    return result


def due_dates(text: str, low: date, high: date) -> list[str]:
    return [o.due.isoformat() for o in schedule(text).occurrences(low, high)]


def test_calendar_schedules_produce_expected_due_dates() -> None:
    assert due_dates("el día 10 de cada mes", date(2026, 8, 12), date(2026, 11, 1)) == [
        "2026-09-10",
        "2026-10-10",
    ]
    assert due_dates("el día 31 de cada mes", date(2027, 2, 1), date(2027, 4, 30)) == [
        "2027-02-28",
        "2027-03-31",
        "2027-04-30",
    ]
    assert due_dates("el día 31 de cada mes", date(2028, 2, 1), date(2028, 2, 29)) == [
        "2028-02-29"
    ]
    assert due_dates(
        "el día 10 de abril, junio, septiembre y noviembre",
        date(2026, 8, 12),
        date(2027, 6, 30),
    ) == ["2026-09-10", "2026-11-10", "2027-04-10", "2027-06-10"]
    assert due_dates("el día 26 de octubre", date(2026, 8, 12), date(2028, 1, 1)) == [
        "2026-10-26",
        "2027-10-26",
    ]
    assert due_dates(
        "el día 5 de cada mes, de noviembre a febrero", date(2026, 10, 1), date(2027, 3, 31)
    ) == ["2026-11-05", "2026-12-05", "2027-01-05", "2027-02-05"]
    assert due_dates("cada jueves", date(2026, 8, 12), date(2026, 8, 27)) == [
        "2026-08-13",
        "2026-08-20",
        "2026-08-27",
    ]
    assert due_dates("cada miércoles", date(2026, 8, 12), date(2026, 8, 12)) == ["2026-08-12"]


def test_window_schedules_open_at_start_and_are_due_at_end() -> None:
    across = schedule("del día 31 al día 4 de cada mes").occurrences(
        date(2026, 8, 12), date(2026, 9, 29)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in across] == [
        ("2026-08-31", "2026-09-04")
    ]
    short = schedule("del día 31 al día 4 de cada mes").occurrences(
        date(2027, 2, 1), date(2027, 2, 28)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in short] == [
        ("2027-02-28", "2027-03-04")
    ]
    inside = schedule("del día 5 al día 10 de cada mes").occurrences(
        date(2026, 8, 7), date(2026, 8, 31)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in inside] == [
        ("2026-08-05", "2026-08-10")
    ]
    seasonal = schedule("del día 1 al día 4 de cada mes, de marzo a diciembre").occurrences(
        date(2026, 1, 1), date(2026, 4, 10)
    )
    assert [(o.start.isoformat(), o.due.isoformat()) for o in seasonal] == [
        ("2026-03-01", "2026-03-04"),
        ("2026-04-01", "2026-04-04"),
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


def test_parse_reads_fields_and_cursor_is_added_and_replaced() -> None:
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


def test_emit_opens_in_window_is_idempotent_and_skips_closed(vault: Path) -> None:
    # Hoy es el 12; la ventana de 7 días llega al 19 y el día 10 de agosto ya pasó.
    assert cadence.emit_in_vault(vault, now=AHORA).ok
    assert pending_bodies(vault) == []
    later = datetime(2026, 9, 3, 6, 0)
    result = cadence.emit_in_vault(vault, now=later)
    assert result.ok and "pagar los gastos comunes (2026-09-10)" in result.mensaje
    assert pending_bodies(vault) == [("pagar los gastos comunes", "2026-09-10")]
    text = (vault / "ambitos/personal/CADENCIAS.md").read_text("utf-8")
    assert "**Emitida hasta:** 2026-09-10" in text
    before = {p: p.read_text("utf-8") for p in vault.rglob("*.md")}
    again = cadence.emit_in_vault(vault, now=later)
    assert again.ok and again.mensaje.startswith("sin cadencias automáticas que emitir.")
    assert {p: p.read_text("utf-8") for p in vault.rglob("*.md")} == before
    todo.cerrar_en_vault(vault, body="pagar los gastos comunes", now=later)
    cadence.emit_in_vault(vault, now=datetime(2026, 9, 6, 6, 0))
    assert pending_bodies(vault) == []


def test_the_next_occurrence_waits_while_the_previous_pending_is_open(vault: Path) -> None:
    cadence.emit_in_vault(vault, now=datetime(2026, 9, 5, 6, 0))
    # On the due day itself, an upcoming occurrence waits quietly without flagging overdue.
    weekly = vault / "ambitos" / "personal" / "CADENCIAS.md"
    weekly.write_text(
        CADENCES
        + "\n## Martes\n\n**Cuándo:** cada martes\n**Emite:** pendiente con fecha\n"
        "**Texto:** cambiar de turno\n",
        encoding="utf-8",
    )
    same_day = cadence.emit_in_vault(vault, now=datetime(2026, 9, 8, 6, 0))
    assert same_day.ok and "esperan al pendiente anterior" not in same_day.mensaje
    # Once the previous pending is overdue, the next occurrence reports it as waiting.
    result = cadence.emit_in_vault(vault, now=datetime(2026, 10, 5, 6, 0))
    assert result.ok and "esperan al pendiente anterior" in result.mensaje
    assert ("pagar los gastos comunes", "2026-09-10") in pending_bodies(vault)
    text = weekly.read_text("utf-8")
    assert "**Emitida hasta:** 2026-10-04" not in text
    # Reemplazar lo decide el agente: cierra el viejo y la cadencia sigue.
    todo.cerrar_en_vault(
        vault, body="pagar los gastos comunes", now=datetime(2026, 10, 5, 6, 0)
    )
    cadence.emit_in_vault(vault, now=datetime(2026, 10, 5, 6, 0))
    assert ("pagar los gastos comunes", "2026-10-10") in pending_bodies(vault)


def test_non_deterministic_cadences_output_prompt_and_hasta_ends_temporary(vault: Path) -> None:
    cadences_file = vault / "ambitos" / "personal" / "CADENCIAS.md"
    cadences_file.write_text(
        CADENCES.replace(
            "**Texto:** pagar los gastos comunes",
            "**Texto:** pagar los gastos comunes\n**Hasta:** 2026-09-01",
        )
        + "\n## Viaje a Garching\n\n**Cuándo:** si alguna vez voy a Garching, Múnich\n"
        "**Emite:** pendiente con fecha\n**Texto:** llevar adaptador europeo\n",
        encoding="utf-8",
    )
    result = cadence.emit_in_vault(vault, now=datetime(2026, 9, 5, 6, 0))
    assert result.ok and not result.avisos
    assert pending_bodies(vault) == []
    assert "Cadencias para evaluar con criterio" in result.mensaje
    assert "Viaje a Garching" in result.mensaje
    assert "si alguna vez voy a Garching, Múnich" in result.mensaje
    # Without **Hasta:** calendar cadences emit while non-deterministic ones stay in the prompt.
    cadences_file.write_text(
        CADENCES
        + "\n## Viaje a Garching\n\n**Cuándo:** si alguna vez voy a Garching, Múnich\n"
        "**Emite:** pendiente con fecha\n**Texto:** llevar adaptador europeo\n",
        encoding="utf-8",
    )
    result = cadence.emit_in_vault(vault, now=datetime(2026, 9, 5, 6, 0))
    assert result.ok and not result.avisos
    assert "Cadencias para evaluar con criterio" in result.mensaje
    assert [b for b, _ in pending_bodies(vault)] == ["pagar los gastos comunes"]


def test_context_cadence_lists_living_scopes_and_skips_archived_and_agents(vault: Path) -> None:
    (vault / "tuku" / "agents" / "CADENCIAS_AGENTES.md").write_text(
        "## Plan del período\n\n**Cuándo:** cada viernes\n**Emite:** tarea\n", encoding="utf-8"
    )
    archived = vault / "ambitos" / "ARCHIVADOS" / "viejo"
    archived.mkdir(parents=True)
    (archived / "CADENCIAS.md").write_text(
        CADENCES.replace("Gastos", "Viejos"), encoding="utf-8"
    )
    result = context.del_vault(vault, "cadence", now=AHORA)
    assert result.ok
    assert "## Gastos comunes" in result.mensaje
    assert "Viejos" not in result.mensaje
    assert "Plan del período" not in result.mensaje
