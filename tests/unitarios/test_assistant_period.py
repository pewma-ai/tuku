"""Los períodos en el asistente: la gramática de evento, las tareas de período y el tick."""

from __future__ import annotations

from datetime import date, datetime, time
from pathlib import Path

import pytest

from tuku import assistant_core as core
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
        text = files_of(
            core.plan_task_open(
                text,
                detail=detail,
                due=due,
                level="conserje",
                now=FRI,
                period_name=name,
                periods=PERIODS,
            )
        )[core.TASKS_FILE]
    return text


def day(
    now: datetime,
    *,
    ahora: str,
    tasks: str = core.EMPTY_TASKS,
    log: str = core.EMPTY_LOG,
    cadences: str | None = None,
) -> Change | Resultado:
    texts = {EVENTS_PATH: cadences} if cadences else {}
    return core.plan_day(
        state(ahora),
        texts,
        dict.fromkeys(texts, "personal"),
        tasks,
        log,
        window_days=7,
        day_starts=START,
        now=now,
        periods=PERIODS,
    )


def rerun(first: dict[str, str], now: datetime, cadences: str | None = None) -> Change:
    historia = {k: v for k, v in first.items() if k.startswith("bitacoras/")}
    again = core.plan_day(
        state(first["AHORA.md"], first["PENDIENTES.md"], historia),
        {EVENTS_PATH: first.get(EVENTS_PATH, cadences)} if cadences else {},
        {EVENTS_PATH: "personal"} if cadences else {},
        first[core.TASKS_FILE],
        first[core.LOG_FILE],
        window_days=7,
        day_starts=START,
        now=now,
        periods=PERIODS,
    )
    assert isinstance(again, Change)
    return again


# -------------------------------------------------------------------- gramática


def test_an_event_names_a_period_and_maybe_a_weekday() -> None:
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
    ) == (cadence.Event("vacaciones", 2))


def test_a_calendar_when_is_not_an_event() -> None:
    assert cadence.parse_event("el día 10 de cada mes", PERIODS) is None
    assert cadence.parse_when("al entrar en vacaciones") is None


@pytest.mark.parametrize(
    ("text", "why"),
    [
        ("al entrar en viaje", "«viaje» no está en `periods`"),
        ("al entrar en vacaciones, el jueves", "no entiendo"),
        ("al salir de vacaciones", "no entiendo"),
        ("al entrar en vacaciones, el día 3 del período", "no entiendo"),
    ],
)
def test_an_event_form_that_is_not_understood_says_why(text: str, why: str) -> None:
    result = cadence.parse_event(text, PERIODS)
    assert isinstance(result, str) and why in result
    if "no entiendo" in why:
        assert "al entrar en descanso, el jueves del período" in result


def test_an_event_without_declared_periods_says_the_book_declares_none() -> None:
    result = cadence.parse_event("al entrar en vacaciones", ())
    assert isinstance(result, str) and "no declara `periods`" in result


def test_the_weekday_of_the_period_is_the_first_one_from_the_start() -> None:
    thu = cadence.Event("p", 3)
    assert thu.due(date(2026, 10, 10)) == date(2026, 10, 15)  # entra un sábado
    assert thu.due(date(2026, 10, 15)) == date(2026, 10, 15)  # entra el mismo jueves
    assert thu.due(date(2026, 10, 16)) == date(2026, 10, 22)  # entra el viernes
    assert cadence.Event("p").due(date(2026, 10, 10)) == date(2026, 10, 10)
    for start in (date(2026, 10, d) for d in range(1, 8)):
        assert 0 <= (thu.due(start) - start).days <= 6


def test_calendar_emission_warns_of_an_event_it_does_not_understand() -> None:
    bad = EVENTS.replace("al entrar en vacaciones\n", "al volver de vacaciones\n", 1)
    emit, _ = cadence.plan_emit(
        state(ahora_with(None)),
        {EVENTS_PATH: bad},
        {EVENTS_PATH: "personal"},
        window_days=7,
        now=SAT,
        periods=PERIODS,
    )
    assert any(
        "«Avisar al colegio»: no entiendo «al volver de vacaciones»" in w for w in emit.warnings
    )
    assert "Pasaje" not in "".join(emit.warnings)


# --------------------------------------------------------------- tareas de período


def test_a_period_task_ends_its_detail_with_the_field_and_is_due_that_day() -> None:
    text = tasks_with(("2026-10-10", "Fin de Semana", "iniciar el fin de semana"))
    [task] = core.parse_tasks(text)
    assert task.detail == "iniciar el fin de semana (período: fin de semana)"
    assert (task.period, task.due, task.due_day()) == (
        "fin de semana",
        "2026-10-10",
        date(2026, 10, 10),
    )


def test_a_period_task_drops_the_hour_of_its_due() -> None:
    text = tasks_with(("2026-10-10 08:00", "vacaciones", "iniciar vacaciones"))
    assert core.parse_tasks(text)[0].due == "2026-10-10"


def test_a_period_outside_the_vocabulary_is_rejected_with_the_list() -> None:
    plan = core.plan_task_open(
        core.EMPTY_TASKS,
        detail="x",
        due="2026-10-10",
        level="conserje",
        now=FRI,
        period_name="turno",
        periods=PERIODS,
    )
    assert isinstance(plan, Resultado) and "«vacaciones»" in plan.mensaje
    none = core.plan_task_open(
        core.EMPTY_TASKS,
        detail="x",
        due="2026-10-10",
        level="conserje",
        now=FRI,
        period_name="turno",
        periods=(),
    )
    assert isinstance(none, Resultado) and "stylebook set-periods" in none.mensaje


def test_the_same_period_and_day_is_the_same_task_whatever_its_text() -> None:
    text = tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones"))
    again = core.plan_task_open(
        text,
        detail="empezar las vacaciones",
        due="2026-10-10",
        level="conserje",
        now=FRI,
        period_name="vacaciones",
        periods=PERIODS,
    )
    assert isinstance(again, Change) and not again.files
    other_day = tasks_with(
        ("2026-10-10", "vacaciones", "iniciar vacaciones"),
        ("2026-10-23", "vacaciones", "iniciar vacaciones"),
    )
    assert [t.due for t in core.parse_tasks(other_day)] == ["2026-10-10", "2026-10-23"]


def test_a_period_task_for_a_day_replaces_the_one_of_another_period() -> None:
    text = tasks_with(
        ("2026-10-10", "fin de semana", "iniciar el fin de semana"),
        ("2026-10-23", "semana laboral", "volver"),
        ("2026-10-10", "vacaciones", "iniciar vacaciones"),
    )
    assert [(t.due, t.period) for t in core.parse_tasks(text)] == [
        ("2026-10-23", "semana laboral"),
        ("2026-10-10", "vacaciones"),
    ]


# ----------------------------------------------------------------------- update


def update(tasks: str, **kw: object) -> Change | Resultado:
    args: dict[str, object] = {"status": None, "attempts": None, "due": ""} | kw
    return core.plan_task_update(
        tasks,
        core.EMPTY_LOG,
        detail="revisar enlaces",
        now=FRI,
        **args,  # type: ignore[arg-type]
    )


def one_task(**kw: object) -> str:
    return files_of(
        core.plan_task_open(
            core.EMPTY_TASKS,
            detail="revisar enlaces",
            due="2026-10-09",
            level="conserje",
            now=FRI,
        )
    )[core.TASKS_FILE]


def test_update_changes_status_attempts_and_due_and_is_idempotent() -> None:
    text = files_of(update(one_task(), status="en curso", attempts=1, due="2026-10-12"))[
        core.TASKS_FILE
    ]
    [task] = core.parse_tasks(text)
    assert (task.state, task.attempts, task.due) == ("en curso", 1, "2026-10-12")
    again = update(text, status="en curso", attempts=1, due="2026-10-12")
    assert isinstance(again, Change) and not again.files and "ya estaba así" in again.message


def test_the_third_failed_attempt_blocks_the_task_and_asks_the_author() -> None:
    two = files_of(update(one_task(), attempts=2))[core.TASKS_FILE]
    assert core.parse_tasks(two)[0].state == "abierta"
    change = files_of(update(two, attempts=3))
    [task] = core.parse_tasks(change[core.TASKS_FILE])
    assert (task.state, task.attempts) == ("bloqueada", 3)
    assert (
        "- [ ] (07:00) tarea bloqueada tras 3 intento(s) fallido(s): revisar enlaces"
        in (change[core.LOG_FILE])
    )
    assert core.next_task(change[core.TASKS_FILE], FRI) is None
    # una segunda vez no repite la línea ni el cambio
    again = core.plan_task_update(
        change[core.TASKS_FILE],
        change[core.LOG_FILE],
        detail="revisar enlaces",
        status=None,
        attempts=3,
        due="",
        now=FRI,
    )
    assert isinstance(again, Change) and not again.files


def test_update_blocked_by_hand_status_is_logged_for_the_author_once() -> None:
    change = files_of(update(one_task(), status="bloqueada"))
    assert change[core.LOG_FILE].count("tarea bloqueada") == 1


@pytest.mark.parametrize(
    ("kw", "why"),
    [
        ({}, "no hay nada que cambiar"),
        ({"status": "hecha"}, "no es un estado"),
        ({"attempts": -1}, "0 o más"),
    ],
)
def test_update_rejects_a_call_that_changes_nothing_or_is_wrong(
    kw: dict[str, object], why: str
) -> None:
    result = update(one_task(), **kw)
    assert isinstance(result, Resultado) and why in result.mensaje


def test_update_of_an_unknown_task_lists_the_open_ones() -> None:
    result = core.plan_task_update(
        one_task(),
        core.EMPTY_LOG,
        detail="otra",
        status="en curso",
        attempts=None,
        due="",
        now=FRI,
    )
    assert isinstance(result, Resultado) and "Abiertas: revisar enlaces" in result.mensaje


# --------------------------------------------------------------------- el tick


def test_the_tick_applies_the_period_task_due_today_and_closes_it() -> None:
    tasks = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    change = files_of(day(SAT, ahora=ahora_with("semana laboral"), tasks=tasks))
    assert period.read(change["AHORA.md"]) == "fin de semana"
    assert core.parse_tasks(change[core.TASKS_FILE]) == []
    log = change[core.LOG_FILE]
    assert "- (07:00) período: fin de semana desde 2026-10-10 (antes: semana laboral)" in log
    assert "tarea cerrada: iniciar el fin de semana (período: fin de semana). aplicada" in log


def test_the_second_run_of_the_day_changes_nothing() -> None:
    tasks = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    first = files_of(day(SAT, ahora=ahora_with("semana laboral"), tasks=tasks))
    again = rerun(first, datetime(2026, 10, 10, 18, 0))
    assert dict(again.files) == first and "ya estaba al día" in again.message


def test_the_same_period_only_closes_the_task_and_fires_no_event() -> None:
    tasks = tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones"))
    change = files_of(day(SAT, ahora=ahora_with("vacaciones"), tasks=tasks, cadences=EVENTS))
    assert core.parse_tasks(change[core.TASKS_FILE]) == []
    assert "período: vacaciones desde" not in change[core.LOG_FILE]
    assert "avisar al colegio" not in change["PENDIENTES.md"]


def test_without_a_task_the_tick_keeps_the_period_and_opens_the_decision() -> None:
    change = files_of(day(SAT, ahora=ahora_with("semana laboral")))
    assert period.read(change["AHORA.md"]) == "semana laboral"
    [task] = core.parse_tasks(change[core.TASKS_FILE])
    assert (task.level, task.due, task.detail) == (
        "estratega",
        "2026-10-10",
        core.DECIDE_PERIOD_TASK,
    )
    assert "sin tarea de período para hoy: sigo en «semana laboral»." in change[core.LOG_FILE]
    again = rerun(change, datetime(2026, 10, 10, 20, 0))
    assert dict(again.files) == change


def test_the_decision_is_not_reopened_the_next_day_if_the_author_closed_it() -> None:
    first = files_of(day(SAT, ahora=ahora_with("semana laboral")))
    closed = {**first, core.TASKS_FILE: core.EMPTY_TASKS}
    sunday = rerun(closed, datetime(2026, 10, 11, 7, 0))
    assert [t.due for t in core.parse_tasks(dict(sunday.files)[core.TASKS_FILE])] == [
        "2026-10-11"
    ]


def test_a_later_period_task_means_the_period_lasts_until_it() -> None:
    tasks = tasks_with(("2026-10-23", "semana laboral", "volver"))
    change = files_of(day(SAT, ahora=ahora_with("vacaciones"), tasks=tasks))
    assert [t.detail for t in core.parse_tasks(change[core.TASKS_FILE])] == [
        "volver (período: semana laboral)"
    ]
    assert period.read(change["AHORA.md"]) == "vacaciones"


def test_a_vault_that_does_not_use_periods_gets_no_decision_task() -> None:
    change = files_of(day(SAT, ahora=ahora_with(None)))
    assert core.parse_tasks(change[core.TASKS_FILE]) == []
    assert period.read(change["AHORA.md"]) is None


def test_a_period_task_starts_the_chain_in_a_vault_without_period() -> None:
    tasks = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    change = files_of(day(SAT, ahora=ahora_with(None), tasks=tasks))
    assert period.read(change["AHORA.md"]) == "fin de semana"
    assert "período: fin de semana desde 2026-10-10\n" in change[core.LOG_FILE]


def test_the_latest_task_due_wins_and_the_others_are_superseded() -> None:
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


def test_a_period_task_that_the_tick_missed_applies_since_its_own_day() -> None:
    tasks = tasks_with(("2026-10-08", "vacaciones", "iniciar vacaciones"))
    change = files_of(day(SAT, ahora=ahora_with("semana laboral"), tasks=tasks))
    assert (
        "período: vacaciones desde 2026-10-08 (antes: semana laboral)" in change[core.LOG_FILE]
    )


def test_a_period_the_book_no_longer_declares_blocks_its_task_and_asks_the_author() -> None:
    tasks = tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones"))
    ahora = ahora_with("semana laboral")
    change = files_of(
        core.plan_day(
            state(ahora),
            {},
            {},
            tasks,
            core.EMPTY_LOG,
            window_days=7,
            day_starts=START,
            now=SAT,
            periods=("semana laboral",),
        )
    )
    states = {t.detail: t.state for t in core.parse_tasks(change[core.TASKS_FILE])}
    assert states == {
        "iniciar vacaciones (período: vacaciones)": "bloqueada",
        core.DECIDE_PERIOD_TASK: "abierta",
    }
    assert period.read(change["AHORA.md"]) == "semana laboral"
    assert (
        "- [ ] (07:00) la tarea «iniciar vacaciones (período: vacaciones)»"
        in (change[core.LOG_FILE])
    )


# ------------------------------------------------------------ cadencias de evento


def test_entering_a_period_opens_the_pendings_of_its_event_cadences() -> None:
    tasks = tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones"))
    change = files_of(day(SAT, ahora=ahora_with("fin de semana"), tasks=tasks, cadences=EVENTS))
    rows = {
        line.split("|")[6].strip(): line.split("|")[2].strip()
        for line in change["PENDIENTES.md"].splitlines()
        if ("|" in line and "avisar" in line) or "pasaje" in line
    }
    assert rows == {
        "avisar al colegio que no despacho": "2026-10-10",
        "comprar el pasaje de bus": "2026-10-15",
    }
    log = change[core.LOG_FILE]
    assert "abrí el pendiente «avisar al colegio que no despacho» (vence 2026-10-10)" in log
    assert "abrí el pendiente «comprar el pasaje de bus» (vence 2026-10-15)" in log
    assert "- (07:00) período: vacaciones desde 2026-10-10" in log


def test_event_emission_is_idempotent() -> None:
    tasks = tasks_with(("2026-10-10", "vacaciones", "iniciar vacaciones"))
    first = files_of(day(SAT, ahora=ahora_with("fin de semana"), tasks=tasks, cadences=EVENTS))
    again = rerun(first, datetime(2026, 10, 10, 19, 0), cadences=EVENTS)
    assert dict(again.files) == first


def test_an_event_of_another_period_does_not_fire() -> None:
    tasks = tasks_with(("2026-10-10", "fin de semana", "iniciar el fin de semana"))
    change = files_of(
        day(SAT, ahora=ahora_with("semana laboral"), tasks=tasks, cadences=EVENTS)
    )
    assert "avisar al colegio" not in change["PENDIENTES.md"]


def test_an_event_fired_late_is_never_due_in_the_past() -> None:
    tasks = tasks_with(("2026-10-08", "vacaciones", "iniciar vacaciones"))
    change = files_of(
        day(SAT, ahora=ahora_with("semana laboral"), tasks=tasks, cadences=EVENTS)
    )
    lines = change["PENDIENTES.md"].splitlines()
    # el período empezó el jueves 8: el aviso y el jueves del período vencían antes de hoy
    assert all("2026-10-10" in x for x in lines if "avisar al colegio" in x or "pasaje" in x)
    assert "período: vacaciones desde 2026-10-08" in change[core.LOG_FILE]
