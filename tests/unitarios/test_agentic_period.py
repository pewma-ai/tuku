"""Los períodos en el asistente: la gramática de evento, las tareas de período y el tick."""

from __future__ import annotations

from datetime import date, datetime, time
from pathlib import Path

import pytest

from tuku import agentic_core as core
from tuku import cadence, period
from tuku.plan import Change, State
from tuku.resultado import Resultado
from tuku.scope_tree import Tree

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"
PERIODS = ("semana laboral", "fin de semana", "vacaciones")
FRI = datetime(2026, 10, 9, 7, 0)
SAT = datetime(2026, 10, 10, 7, 0)
START = time(6, 0)

EVENTS = """\
---
type: Cadences
description: "Al entrar en un período."
---

## Avisar al colegio

**Cuándo:** al entrar en vacaciones
**Emite:** pendiente con fecha
**Texto:** avisar al colegio que no despacho

## Pasaje

**Cuándo:** al entrar en vacaciones, el jueves del período
**Emite:** pendiente con fecha
**Texto:** comprar el pasaje de bus
"""
EVENTS_PATH = "ambitos/personal/CADENCIAS.md"


def files_of(plan: Change | Resultado) -> dict[str, str]:
    assert isinstance(plan, Change), plan
    return dict(plan.files)


def ahora_with(name: str | None) -> str:
    base = (TEMPLATE / "AHORA.md").read_text("utf-8")
    return base if name is None else period.with_period(base, name)


def state(ahora: str, todo: str | None = None, history: dict[str, str] | None = None) -> State:
    return State(
        Tree(Path("."), frozenset({"personal"}), {"personal": "ambitos/personal/personal.md"}),
        logbook=ahora,
        todo=todo or (TEMPLATE / "PENDIENTES.md").read_text("utf-8"),
        horizons=("esta semana", "próxima semana", "fin de mes"),
        history=history or {},
    )


def tasks_with(*rows: tuple[str, str, str]) -> str:
    """Period tasks as `(due, period, detail)`."""
    text = core.EMPTY_TASKS
    for due, name, detail in rows:
        row = core.Task("abierta", due, "conserje", 0, period.with_field(detail, name)).line()
        text += row + "\n"
    return text


def day(
    now: datetime,
    *,
    ahora: str,
    tasks: str = core.EMPTY_TASKS,
    log: str = core.EMPTY_LOG,
) -> Change | Resultado:
    return core.plan_day(
        ahora,
        tasks,
        log,
        day_starts=START,
        now=now,
        periods=PERIODS,
    )


def rerun(first: dict[str, str], now: datetime, *, ahora: str | None = None) -> Change:
    again = core.plan_day(
        ahora if ahora is not None else first["AHORA.md"],
        first[core.TASKS_FILE],
        first[core.LOG_FILE],
        day_starts=START,
        now=now,
        periods=PERIODS,
    )
    assert isinstance(again, Change)
    return again


# -------------------------------------------------------------------- gramática


def test_event_grammar_and_weekday_due_dates() -> None:
    assert cadence.parse_event("al entrar en vacaciones", PERIODS) == cadence.Event(
        "vacaciones"
    )
    assert cadence.parse_event("Al entrar en Fin de Semana.", PERIODS) == cadence.Event(
        "fin de semana"
    )
    assert cadence.parse_event(
        "al entrar en vacaciones, el jueves del período", PERIODS
    ) == cadence.Event("vacaciones", 3)
    assert cadence.parse_event(
        "al entrar en vacaciones, el miércoles del período", PERIODS
    ) == cadence.Event("vacaciones", 2)
    assert cadence.parse_event("el día 10 de cada mes", PERIODS) is None
    assert cadence.parse_when("al entrar en vacaciones") is None
    thu = cadence.Event("p", 3)
    assert thu.due(date(2026, 10, 10)) == date(2026, 10, 15)  # entra un sábado
    assert thu.due(date(2026, 10, 15)) == date(2026, 10, 15)  # entra el mismo jueves
    assert thu.due(date(2026, 10, 16)) == date(2026, 10, 22)  # entra el viernes
    assert cadence.Event("p").due(date(2026, 10, 10)) == date(2026, 10, 10)
    for start in (date(2026, 10, d) for d in range(1, 8)):
        assert 0 <= (thu.due(start) - start).days <= 6


@pytest.mark.parametrize(
    ("text", "periods", "why"),
    [
        ("al entrar en viaje", PERIODS, "«viaje» no está en `periods`"),
        ("al entrar en vacaciones", (), "no declara `periods`"),
        ("al entrar en vacaciones, el jueves", PERIODS, "no entiendo"),
        ("al salir de vacaciones", PERIODS, "no entiendo"),
        ("al entrar en vacaciones, el día 3 del período", PERIODS, "no entiendo"),
    ],
)
def test_an_event_form_that_is_not_understood_says_why(
    text: str, periods: tuple[str, ...], why: str
) -> None:
    result = cadence.parse_event(text, periods)
    assert isinstance(result, str) and why in result
    if "no entiendo" in why:
        assert "al entrar en descanso, el jueves del período" in result


def test_calendar_emission_routes_events_and_free_text_to_agent_prompt() -> None:
    free = EVENTS.replace("al entrar en vacaciones\n", "al volver de vacaciones\n", 1)
    emit, _ = cadence.plan_emit(
        state(ahora_with(None)),
        {EVENTS_PATH: free},
        {EVENTS_PATH: "personal"},
        window_days=7,
        now=SAT,
        periods=PERIODS,
    )
    assert not emit.warnings
    assert "Cadencias para evaluar con criterio" in emit.message
    assert "Avisar al colegio" in emit.message and "al volver de vacaciones" in emit.message
    # What a period opens is not left to judgment: the tick opens it on entering.
    assert "Pasaje" not in emit.message


# --------------------------------------------------------------- tareas de período


def test_a_period_task_ends_its_detail_with_the_field_and_is_due_that_day() -> None:
    text = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    [task] = core.parse_tasks(text)
    assert task.detail == "iniciar el fin de semana (período: fin de semana)"
    assert (task.period, task.due, task.due_day()) == (
        "fin de semana",
        "2026-10-10",
        date(2026, 10, 10),
    )


# --------------------------------------------------------------------- el tick


def test_the_tick_applies_the_period_task_and_is_idempotent() -> None:
    tasks = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    first = files_of(day(SAT, ahora=ahora_with("semana laboral"), tasks=tasks))
    assert period.read(first["AHORA.md"]) == "fin de semana"
    assert core.parse_tasks(first[core.TASKS_FILE]) == []
    log = first[core.LOG_FILE]
    assert "- (07:00) período: fin de semana desde 2026-10-10 (antes: semana laboral)" in log
    assert "tarea cerrada: iniciar el fin de semana (período: fin de semana). aplicada" in log
    again = rerun(first, datetime(2026, 10, 10, 18, 0))
    assert "AHORA.md" not in again.files
    assert again.files[core.TASKS_FILE] == first[core.TASKS_FILE]
    assert again.files[core.LOG_FILE] == first[core.LOG_FILE]
    assert "ya estaba al día" in again.message


def test_tick_keeps_period_without_transition_and_opens_no_tasks() -> None:
    # Same period only closes the task and does not touch AHORA.md.
    same = files_of(
        day(
            SAT,
            ahora=ahora_with("vacaciones"),
            tasks=tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones")),
        )
    )
    assert core.parse_tasks(same[core.TASKS_FILE]) == []
    assert "AHORA.md" not in same
    assert "período: vacaciones desde" not in same[core.LOG_FILE]
    # Without a task, the tick keeps the period and opens nothing in TAREAS.md.
    ahora = ahora_with("semana laboral")
    first = files_of(day(SAT, ahora=ahora))
    assert "AHORA.md" not in first
    assert core.parse_tasks(first[core.TASKS_FILE]) == []
    again = rerun(first, datetime(2026, 10, 10, 20, 0), ahora=ahora)
    assert dict(again.files) == first and "ya estaba al día" in again.message
    # A later period task stays open and leaves the current period intact.
    future = files_of(
        day(
            SAT,
            ahora=ahora_with("vacaciones"),
            tasks=tasks_with(("2026-10-23", "semana laboral", "volver")),
        )
    )
    assert [t.detail for t in core.parse_tasks(future[core.TASKS_FILE])] == [
        "volver (período: semana laboral)"
    ]
    assert "AHORA.md" not in future


def test_vault_without_period_gets_no_decision_until_a_task_starts_the_chain() -> None:
    empty = files_of(day(SAT, ahora=ahora_with(None)))
    assert core.parse_tasks(empty[core.TASKS_FILE]) == []
    assert "AHORA.md" not in empty
    tasks = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    started = files_of(day(SAT, ahora=ahora_with(None), tasks=tasks))
    assert period.read(started["AHORA.md"]) == "fin de semana"
    assert "período: fin de semana desde 2026-10-10\n" in started[core.LOG_FILE]


def test_latest_due_period_task_wins_and_missed_task_applies_from_its_day() -> None:
    tasks = tasks_with(
        ("2026-10-09", "semana laboral", "volver"),
        ("2026-10-10", "fin de semana", "iniciar el fin de semana"),
        ("2026-10-10", "vacaciones", "iniciar vacaciones"),
    )
    # la tercera reemplazó a la segunda al abrirse; el tick aplica la última vencida
    change = files_of(day(SAT, ahora=ahora_with("fin de semana"), tasks=tasks))
    assert period.read(change["AHORA.md"]) == "vacaciones"
    assert core.parse_tasks(change[core.TASKS_FILE]) == []
    assert "reemplazada por «vacaciones»" in change[core.LOG_FILE]
    missed = files_of(
        day(
            SAT,
            ahora=ahora_with("semana laboral"),
            tasks=tasks_with(("2026-10-08", "vacaciones", "iniciar vacaciones")),
        )
    )
    assert (
        "período: vacaciones desde 2026-10-08 (antes: semana laboral)" in missed[core.LOG_FILE]
    )


def test_a_period_the_book_no_longer_declares_blocks_its_task_and_logs_it() -> None:
    tasks = tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones"))
    ahora = ahora_with("semana laboral")
    change = files_of(
        core.plan_day(
            ahora,
            tasks,
            core.EMPTY_LOG,
            day_starts=START,
            now=SAT,
            periods=("semana laboral",),
        )
    )
    states = {t.detail: t.state for t in core.parse_tasks(change[core.TASKS_FILE])}
    assert states == {"iniciar vacaciones (período: vacaciones)": "bloqueada"}
    assert "AHORA.md" not in change
    assert (
        "- (07:00) la tarea «iniciar vacaciones (período: vacaciones)»"
        in (change[core.LOG_FILE])
    )


# ------------------------------------------------------------ cadencias de evento


def test_entering_a_period_emits_its_events_once_and_ignores_other_periods() -> None:
    texts = {EVENTS_PATH: EVENTS}
    scopes = {EVENTS_PATH: "personal"}
    other_state, other_emission, _ = cadence.plan_events(
        state(ahora_with("fin de semana")),
        texts,
        scopes,
        entering="fin de semana",
        start=date(2026, 10, 10),
        periods=PERIODS,
        now=SAT,
    )
    assert not other_emission.opened
    assert "avisar al colegio" not in other_state.todo
    first_state, emission, warnings = cadence.plan_events(
        state(ahora_with("vacaciones")),
        texts,
        scopes,
        entering="vacaciones",
        start=date(2026, 10, 10),
        periods=PERIODS,
        now=SAT,
    )
    assert not warnings
    rows = {
        line.split("|")[6].strip(): line.split("|")[2].strip()
        for line in first_state.todo.splitlines()
        if ("|" in line and "avisar" in line) or "pasaje" in line
    }
    assert rows == {
        "avisar al colegio que no despacho": "2026-10-10",
        "comprar el pasaje de bus": "2026-10-15",
    }
    assert [(o.text, o.due) for o in emission.opened] == [
        ("avisar al colegio que no despacho", "2026-10-10"),
        ("comprar el pasaje de bus", "2026-10-15"),
    ]
    again_state, again_emission, _ = cadence.plan_events(
        first_state,
        texts,
        scopes,
        entering="vacaciones",
        start=date(2026, 10, 10),
        periods=PERIODS,
        now=datetime(2026, 10, 10, 19, 0),
    )
    assert not again_emission.opened
    assert again_state.todo == first_state.todo


def test_an_event_fired_late_is_never_due_in_the_past() -> None:
    after, emission, _ = cadence.plan_events(
        state(ahora_with("vacaciones")),
        {EVENTS_PATH: EVENTS},
        {EVENTS_PATH: "personal"},
        entering="vacaciones",
        start=date(2026, 10, 8),
        periods=PERIODS,
        now=SAT,
    )
    lines = after.todo.splitlines()
    # el período empezó el jueves 8: el aviso y el jueves del período vencían antes de hoy
    assert all("2026-10-10" in x for x in lines if "avisar al colegio" in x or "pasaje" in x)
    assert [o.due for o in emission.opened] == ["2026-10-10", "2026-10-10"]
