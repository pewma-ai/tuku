"""El núcleo del asistente sobre texto: la tabla de tareas, la bitácora y el tick."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from pathlib import Path

from tuku import assistant_core as core
from tuku import cadence, config
from tuku.plan import Change, State
from tuku.resultado import Resultado
from tuku.scope_tree import Tree

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"
NOW = datetime(2026, 9, 5, 7, 0)
START = time(6, 0)

CADENCES = """\
---
type: Cadences
description: "Lo que vuelve."
---

## Gastos comunes

**Cuándo:** el día 10 de cada mes
**Emite:** pendiente con fecha
**Texto:** pagar los gastos comunes
"""


def files_of(plan: Change | Resultado) -> dict[str, str]:
    assert isinstance(plan, Change), plan
    return dict(plan.files)


def test_the_skeletons_are_the_files_the_template_seeds() -> None:
    assert (TEMPLATE / "asistente" / "TAREAS.md").read_text("utf-8") == core.EMPTY_TASKS
    assert (TEMPLATE / "asistente" / "BITACORA.md").read_text("utf-8") == core.EMPTY_LOG


# ------------------------------------------------------------------------- tasks


def test_open_adds_one_row_and_is_idempotent() -> None:
    plan = core.plan_task_open(
        core.EMPTY_TASKS, detail="revisar enlaces", due="2026-09-05", level="conserje", now=NOW
    )
    text = files_of(plan)[core.TASKS_FILE]
    assert [
        (t.state, t.due, t.level, t.attempts, t.detail) for t in core.parse_tasks(text)
    ] == [("abierta", "2026-09-05", "conserje", 0, "revisar enlaces")]
    again = core.plan_task_open(
        text, detail="revisar  enlaces", due="2026-09-06", level="contralor", now=NOW
    )
    assert isinstance(again, Change) and not again.files


def test_open_rejects_an_unknown_level_and_a_file_without_table() -> None:
    bad = core.plan_task_open(core.EMPTY_TASKS, detail="x", due="", level="rey", now=NOW)
    assert isinstance(bad, Resultado) and "nivel" in bad.mensaje
    none = core.plan_task_open("sin tabla\n", detail="x", due="", level="conserje", now=NOW)
    assert isinstance(none, Resultado) and "tabla" in none.mensaje


def test_a_pipe_in_the_detail_survives_the_table() -> None:
    text = files_of(
        core.plan_task_open(
            core.EMPTY_TASKS, detail="mover a | b", due="", level="conserje", now=NOW
        )
    )[core.TASKS_FILE]
    assert [t.detail for t in core.parse_tasks(text)] == ["mover a | b"]


def test_close_takes_the_row_out_and_leaves_the_log_line() -> None:
    tasks = files_of(
        core.plan_task_open(core.EMPTY_TASKS, detail="una", due="", level="conserje", now=NOW)
    )[core.TASKS_FILE]
    plan = core.plan_task_close(tasks, core.EMPTY_LOG, detail="una", reason="listo", now=NOW)
    out = files_of(plan)
    assert core.parse_tasks(out[core.TASKS_FILE]) == []
    assert "- (07:00) tarea cerrada: una. listo" in out[core.LOG_FILE]
    # La segunda vez no hay fila, pero la bitácora dice que se cerró.
    second = core.plan_task_close(
        out[core.TASKS_FILE], out[core.LOG_FILE], detail="una", reason="", now=NOW
    )
    assert isinstance(second, Change) and not second.files


def test_close_of_an_unknown_task_lists_the_open_ones() -> None:
    tasks = files_of(
        core.plan_task_open(core.EMPTY_TASKS, detail="una", due="", level="conserje", now=NOW)
    )[core.TASKS_FILE]
    plan = core.plan_task_close(tasks, core.EMPTY_LOG, detail="otra", reason="", now=NOW)
    assert isinstance(plan, Resultado) and plan.error and "Abiertas: una" in plan.mensaje


def table(*rows: str) -> str:
    return core.EMPTY_TASKS + "\n".join(rows) + "\n"


def test_next_is_the_first_open_due_task_by_date_then_by_order() -> None:
    text = table(
        "| en curso | 2026-09-01 | conserje | 1 | la que ya corre |",
        "| bloqueada | 2026-09-01 | conserje | 3 | la bloqueada |",
        "| abierta | 2026-09-30 | conserje | 0 | la futura |",
        "| abierta | 2026-09-04 | conserje | 0 | la segunda |",
        "| abierta | 2026-09-03 | conserje | 0 | la primera |",
        "| abierta | 2026-09-03 | contralor | 0 | la empatada |",
    )
    task = core.next_task(text, NOW)
    assert task is not None and task.detail == "la primera"
    result = core.plan_task_next(text, NOW)
    assert result.ok and result.mensaje.startswith("conserje: la primera")


def test_next_respects_the_hour_of_today() -> None:
    text = table("| abierta | 2026-09-05 08:30 | conserje | 0 | más tarde |")
    assert core.next_task(text, datetime(2026, 9, 5, 8, 29)) is None
    assert core.next_task(text, datetime(2026, 9, 5, 8, 30)) is not None


def test_next_without_tasks_is_a_rejection_that_is_not_an_error() -> None:
    result = core.plan_task_next(core.EMPTY_TASKS, NOW)
    assert not result.ok and not result.error and "sin tareas" in result.mensaje


# --------------------------------------------------------------------------- log


def test_log_sections_go_newest_first_and_repeats_are_skipped() -> None:
    log = core.EMPTY_LOG
    log = core.add_log_lines(log, date(2026, 9, 5), [core.LogLine("uno")], at=time(6, 0))
    log = core.add_log_lines(log, date(2026, 9, 6), [core.LogLine("dos")], at=time(6, 5))
    log = core.add_log_lines(
        log, date(2026, 9, 5), [core.LogLine("uno"), core.LogLine("tres", True)], at=time(9, 0)
    )
    assert log.index("## 2026-09-06") < log.index("## 2026-09-05")
    assert log.count("uno") == 1
    assert "- [ ] (09:00) tres" in log
    assert log.endswith("- [ ] (09:00) tres\n")
    assert (
        core.add_log_lines(log, date(2026, 9, 6), [core.LogLine("dos")], at=time(7, 0)) == log
    )


def test_the_cursor_is_replaced_in_place_or_added_under_the_frontmatter() -> None:
    assert core.log_cursor(core.EMPTY_LOG) is None
    once = core.with_log_cursor(core.EMPTY_LOG, date(2026, 9, 5))
    assert "**Último día procesado:** 2026-09-05" in once and once.count("Último día") == 1
    assert core.log_cursor(core.with_log_cursor(once, date(2026, 9, 9))) == date(2026, 9, 9)
    bare = core.with_log_cursor("---\ntype: Assistant Log\n---\n", date(2026, 9, 5))
    assert bare == "---\ntype: Assistant Log\n---\n\n**Último día procesado:** 2026-09-05\n"


def test_a_cursor_edited_by_hand_is_read() -> None:
    text = core.EMPTY_LOG.replace("nunca", "2026-08-01")
    assert core.log_cursor(text) == date(2026, 8, 1)


# ---------------------------------------------------------------------- the tick


def inputs(log: str = core.EMPTY_LOG, tasks: str = core.EMPTY_TASKS) -> dict[str, object]:
    state = State(
        Tree(Path("."), frozenset({"personal"}), {"personal": "ambitos/personal/personal.md"}),
        logbook=(TEMPLATE / "AHORA.md").read_text("utf-8"),
        todo=(TEMPLATE / "PENDIENTES.md").read_text("utf-8"),
        horizons=("esta semana", "próxima semana", "fin de mes"),
    )
    path = "ambitos/personal/CADENCIAS.md"
    return {
        "state": state,
        "texts": {path: CADENCES},
        "scopes": {path: "personal"},
        "tasks": tasks,
        "log": log,
    }


def run(now: datetime, **kw: object) -> Change | Resultado:
    args = inputs(**kw)  # type: ignore[arg-type]
    return core.plan_day(**args, window_days=7, day_starts=START, now=now)  # type: ignore[arg-type]


def test_before_the_hour_the_day_has_not_started_and_nothing_is_decided() -> None:
    early = run(datetime(2026, 9, 5, 5, 59))
    assert isinstance(early, Resultado) and early.ok and "06:00" in early.mensaje
    assert isinstance(run(datetime(2026, 9, 5, 6, 0)), Change)


def test_the_tick_opens_logs_and_moves_the_cursor() -> None:
    change = files_of(run(NOW))
    log = change[core.LOG_FILE]
    assert core.log_cursor(log) == NOW.date()
    assert (
        "- (07:00) abrí el pendiente «pagar los gastos comunes» (vence 2026-09-10) "
        "por la cadencia «Gastos comunes»."
    ) in log
    assert "| con fecha | 2026-09-10 |" in change["PENDIENTES.md"]
    assert core.parse_tasks(change[core.TASKS_FILE]) == []


def test_the_second_run_of_a_day_changes_nothing() -> None:
    first = files_of(run(NOW))
    state = inputs()["state"]
    assert isinstance(state, State)
    again = core.plan_day(
        State(
            state.tree,
            logbook=first["AHORA.md"],
            todo=first["PENDIENTES.md"],
            horizons=state.horizons,
            history={k: v for k, v in first.items() if k.startswith("bitacoras/")},
        ),
        {"ambitos/personal/CADENCIAS.md": first["ambitos/personal/CADENCIAS.md"]},
        {"ambitos/personal/CADENCIAS.md": "personal"},
        first[core.TASKS_FILE],
        first[core.LOG_FILE],
        window_days=7,
        day_starts=START,
        now=datetime(2026, 9, 5, 9, 30),
    )
    assert isinstance(again, Change)
    assert dict(again.files) == first
    assert "ya estaba al día" in again.message


def test_the_first_run_has_nothing_behind_it() -> None:
    change = files_of(run(NOW))
    assert core.parse_tasks(change[core.TASKS_FILE]) == []
    assert "no corrió" not in change[core.LOG_FILE]


def test_one_day_without_running_is_not_sleeping() -> None:
    log = core.with_log_cursor(core.EMPTY_LOG, date(2026, 9, 4))
    assert "no corrió" not in files_of(run(NOW, log=log))[core.LOG_FILE]


def test_two_days_behind_is_sleeping_and_asks_how_much_to_catch_up() -> None:
    log = core.with_log_cursor(core.EMPTY_LOG, date(2026, 9, 3))
    change = files_of(run(NOW, log=log))
    assert (
        "- [ ] (07:00) TUKU no corrió 1 día(s) (2026-09-04): no emití lo atrasado, "
        "solo el 2026-09-05."
    ) in change[core.LOG_FILE]
    assert [(t.level, t.due, t.detail) for t in core.parse_tasks(change[core.TASKS_FILE])] == [
        ("conserje", "2026-09-05", core.CATCH_UP_TASK)
    ]
    assert core.log_cursor(change[core.LOG_FILE]) == NOW.date()


def test_months_asleep_process_only_today() -> None:
    log = core.with_log_cursor(core.EMPTY_LOG, NOW.date() - timedelta(days=91))
    change = files_of(run(NOW, log=log))
    assert "TUKU no corrió 90 día(s) (del 2026-06-07 al 2026-09-04)" in change[core.LOG_FILE]
    # Solo la ocurrencia de la ventana de hoy; nada de junio, julio ni agosto.
    rows = [line for line in change["PENDIENTES.md"].splitlines() if "gastos comunes" in line]
    assert len(rows) == 1 and "2026-09-10" in rows[0]


def test_a_cadence_waiting_for_its_previous_pending_is_noted_once_with_its_task() -> None:
    state = inputs()["state"]
    assert isinstance(state, State)
    opened = cadence.plan_emit(
        state,
        {"ambitos/personal/CADENCIAS.md": CADENCES},
        {"ambitos/personal/CADENCIAS.md": "personal"},
        window_days=7,
        now=datetime(2026, 9, 5, 7, 0),
    )[0]
    state = State(
        state.tree,
        logbook=opened.files["AHORA.md"],
        todo=opened.files["PENDIENTES.md"],
        horizons=state.horizons,
    )
    texts = {"ambitos/personal/CADENCIAS.md": opened.files["ambitos/personal/CADENCIAS.md"]}
    scopes = {"ambitos/personal/CADENCIAS.md": "personal"}
    log = core.with_log_cursor(core.EMPTY_LOG, date(2026, 10, 5))
    later = datetime(2026, 10, 6, 7, 0)
    first = core.plan_day(
        state, texts, scopes, core.EMPTY_TASKS, log, window_days=7, day_starts=START, now=later
    )
    out = files_of(first)
    assert (
        "- (07:00) no se completó «pagar los gastos comunes» (vencía 2026-09-10); "
        "la ocurrencia del 2026-10-10 de «Gastos comunes» espera."
    ) in out[core.LOG_FILE]
    assert [(t.level, t.due, t.detail) for t in core.parse_tasks(out[core.TASKS_FILE])] == [
        (
            "conserje",
            "2026-10-06",
            "decidir qué hacer con el pendiente anterior de Gastos comunes",
        )
    ]
    # Con la tarea ya cerrada, el día siguiente no la reabre.
    closed = core.EMPTY_TASKS
    next_day = core.plan_day(
        state,
        texts,
        scopes,
        closed,
        out[core.LOG_FILE],
        window_days=7,
        day_starts=START,
        now=datetime(2026, 10, 7, 7, 0),
    )
    assert core.parse_tasks(files_of(next_day)[core.TASKS_FILE]) == []


# ------------------------------------------------------------------------ values


def test_day_starts_defaults_to_six_and_reads_the_book() -> None:
    assert config.leer_preferencias(texto="").day_starts == "06:00"
    book = '## Valores\n\n```yaml\nday_starts: "05:30"\n```\n'
    assert config.leer_preferencias(texto=book).day_starts == "05:30"


def test_day_starts_that_is_not_an_hour_is_reported_and_ignored() -> None:
    book = "## Valores\n\n```yaml\nday_starts: 6:00\n```\n"  # YAML lo lee como el entero 360
    datos = config.valores_del_libro(book)
    assert "`day_starts` debe ser una hora" in "\n".join(config.problemas_de_valores(datos))
    assert config.leer_preferencias(texto=book).day_starts == "06:00"
    assert config.problemas_de_valores({"day_starts": "25:00"})
    assert not config.problemas_de_valores({"day_starts": "06:00"})


def test_doctor_libro_warns_when_the_book_lacks_day_starts() -> None:
    from tuku.doctor import revisar_stylebook

    template = (TEMPLATE / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    old = template.replace('day_starts: "06:00"', "")
    assert "day_starts" not in old
    revision = revisar_stylebook(old, template)
    assert revision.aviso and "day_starts" in revision.salida
