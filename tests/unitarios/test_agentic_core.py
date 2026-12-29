"""El núcleo del asistente sobre texto: la tabla de tareas, la bitácora y el tick."""

from __future__ import annotations

from datetime import date, datetime, time
from pathlib import Path

from conftest import RAIZ_REPO
from tuku import agentic_core as core
from tuku import cadence, config
from tuku.plan import Change, State
from tuku.resultado import Resultado
from tuku.scope_tree import Tree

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
    assert (TEMPLATE / "tuku" / "agents" / "TAREAS.md").read_text("utf-8") == core.EMPTY_TASKS
    assert (TEMPLATE / "tuku" / "agents" / "BITACORA.md").read_text("utf-8") == core.EMPTY_LOG


# ------------------------------------------------------------------------- tasks


def test_a_pipe_in_the_detail_survives_the_table() -> None:
    row = core.Task("abierta", "2026-09-05", "conserje", 0, "mover a | b").line()
    [task] = core.parse_tasks(core.EMPTY_TASKS + row + "\n")
    assert task.detail == "mover a | b"


def table(*rows: str) -> str:
    return core.EMPTY_TASKS + "\n".join(rows) + "\n"


def test_due_at_reads_an_explicit_time_and_gives_a_bare_date_the_start_of_the_day() -> None:
    bare_date = core.Task("abierta", "2026-09-05", "conserje", 0, "sin hora")
    assert bare_date.due_at(START) == NOW.replace(hour=6)
    assert bare_date.due_at(time(8, 30)) == datetime(2026, 9, 5, 8, 30)
    assert core.Task("abierta", "2026-09-05 08:30", "conserje", 0, "con hora").due_at(
        START
    ) == datetime(2026, 9, 5, 8, 30)


def test_due_at_rejects_unreadable_dates_and_times() -> None:
    for due in ("ayer", "2026-02-30", "2026-09-05 6:00", "2026-09-05 25:00"):
        assert core.Task("abierta", due, "conserje", 0, "mal").due_at(START) is None


def test_diagnose_tasks_uses_the_due_time_and_ignores_rows_in_progress() -> None:
    tasks = table(
        "| abierta | 2026-09-05 06:00 | conserje | 0 | ya vencida |",
        "| en curso | 2026-09-04 06:00 | conserje | 0 | ya tomada |",
        "| abierta | 2026-09-05 08:00 | conserje | 0 | todavía no |",
    )
    assert core.diagnose_tasks(tasks, now=NOW, day_starts=START) == [
        "vencida desde 2026-09-05 06:00 (abierta, agente: conserje): ya vencida"
    ]


def test_due_rows_only_returns_open_rows_whose_instant_has_arrived() -> None:
    tasks = table(
        "| abierta | 2026-09-04 | conserje | 0 | ayer |",
        "| abierta | 2026-09-05 07:00 | asistente | 0 | justo ahora |",
        "| en curso | 2026-09-04 | conserje | 0 | tomada |",
        "| abierta | 2026-09-05 07:01 | conserje | 0 | futura |",
        "| bloqueada | 2026-09-04 | conserje | 3 | bloqueada |",
        "| abierta | fecha mala | conserje | 0 | ilegible |",
    )
    assert [t.detail for t in core.due_rows(tasks, now=NOW, day_starts=START)] == [
        "ayer",
        "justo ahora",
    ]


def test_claim_and_release_transition_only_their_agent_and_are_idempotent() -> None:
    tasks = table(
        "| abierta | 2026-09-05 06:00 | conserje | 0 | tomar |",
        "| abierta | 2026-09-05 06:00 | asistente | 0 | de otro agente |",
        "| en curso | 2026-09-04 | conserje | 0 | ya estaba tomada |",
        "| abierta | 2026-09-06 | conserje | 0 | futura |",
    )
    claimed, count = core.claim(tasks, level="conserje", now=NOW, day_starts=START)
    assert count == 1
    assert [(t.detail, t.state) for t in core.parse_tasks(claimed)] == [
        ("tomar", "en curso"),
        ("de otro agente", "abierta"),
        ("ya estaba tomada", "en curso"),
        ("futura", "abierta"),
    ]
    assert core.claim(claimed, level="conserje", now=NOW, day_starts=START) == (claimed, 0)

    released, count = core.release(claimed, level="conserje")
    assert count == 2
    assert [(t.detail, t.state) for t in core.parse_tasks(released)] == [
        ("tomar", "abierta"),
        ("de otro agente", "abierta"),
        ("ya estaba tomada", "abierta"),
        ("futura", "abierta"),
    ]
    assert core.release(released, level="conserje") == (released, 0)


# --------------------------------------------------------------------------- log


def test_log_sections_go_newest_first_and_repeats_are_skipped() -> None:
    log = core.EMPTY_LOG
    log = core.add_log_lines(log, date(2026, 9, 5), [core.LogLine("uno")], at=time(6, 0))
    log = core.add_log_lines(log, date(2026, 9, 6), [core.LogLine("dos")], at=time(6, 5))
    log = core.add_log_lines(
        log, date(2026, 9, 5), [core.LogLine("uno"), core.LogLine("tres")], at=time(9, 0)
    )
    assert log.index("## 2026-09-06") < log.index("## 2026-09-05")
    assert log.count("uno") == 1
    assert log.endswith("- (09:00) tres\n")
    assert (
        core.add_log_lines(log, date(2026, 9, 6), [core.LogLine("dos")], at=time(7, 0)) == log
    )


def test_the_cursor_is_read_added_and_replaced() -> None:
    assert core.log_cursor(core.EMPTY_LOG) is None
    assert core.log_cursor(core.EMPTY_LOG.replace("nunca", "2026-08-01")) == date(2026, 8, 1)
    once = core.with_log_cursor(core.EMPTY_LOG, date(2026, 9, 5))
    assert "**Último día procesado:** 2026-09-05" in once and once.count("Último día") == 1
    assert core.log_cursor(core.with_log_cursor(once, date(2026, 9, 9))) == date(2026, 9, 9)
    bare = core.with_log_cursor('---\ntype: "Agent Log"\n---\n', date(2026, 9, 5))
    assert bare == '---\ntype: "Agent Log"\n---\n\n**Último día procesado:** 2026-09-05\n'


def test_six_column_tasks_with_skill_are_parsed_claimed_and_released() -> None:
    tasks = (
        core.EMPTY_TASKS
        + "| abierta  | 2026-09-05 06:00 | conserje  | 0 | `ronda-del-dia` |  |\n"
        + "| abierta  | 2026-09-05 07:00 | estratega | 0 | `plan`          | descanso |\n"
    )
    rows = core.parse_tasks(tasks)
    assert [(r.level, r.skill, r.detail, r.summary) for r in rows] == [
        ("conserje", "`ronda-del-dia`", "", "`ronda-del-dia`"),
        ("estratega", "`plan`", "descanso", "`plan`: descanso"),
    ]
    claimed, count = core.claim(
        tasks, level="conserje", now=datetime(2026, 9, 5, 8, 0), day_starts=START
    )
    assert count == 1
    assert core.parse_tasks(claimed)[0].state == "en curso"
    released, count = core.release(claimed, level="conserje")
    assert count == 1
    assert core.parse_tasks(released)[0].state == "abierta"


# ---------------------------------------------------------------------- the tick


def run(
    now: datetime,
    *,
    ahora: str | None = None,
    tasks: str = core.EMPTY_TASKS,
    log: str = core.EMPTY_LOG,
) -> Change | Resultado:
    return core.plan_day(
        ahora if ahora is not None else (TEMPLATE / "AHORA.md").read_text("utf-8"),
        tasks,
        log,
        day_starts=START,
        now=now,
    )


def test_before_the_hour_the_day_has_not_started_and_nothing_is_decided() -> None:
    early = run(datetime(2026, 9, 5, 5, 59))
    assert isinstance(early, Resultado) and early.ok and "06:00" in early.mensaje
    assert isinstance(run(datetime(2026, 9, 5, 6, 0)), Change)


def test_the_tick_opens_logs_moves_cursor_and_is_idempotent() -> None:
    plan = run(NOW)
    assert isinstance(plan, Change)
    assert plan.regenerate == ("AHORA.md", "PENDIENTES.md")
    first = dict(plan.files)
    log = first[core.LOG_FILE]
    assert core.log_cursor(log) == NOW.date()
    assert core.parse_tasks(first[core.TASKS_FILE]) == []
    assert "día 2026-09-05 procesado" in plan.message
    again = run(
        datetime(2026, 9, 5, 9, 30),
        tasks=first[core.TASKS_FILE],
        log=first[core.LOG_FILE],
    )
    assert isinstance(again, Change)
    assert again.regenerate == ("AHORA.md", "PENDIENTES.md")
    assert dict(again.files) == first
    assert "ya estaba al día" in again.message


def test_a_cadence_waiting_for_its_previous_pending_is_noted_once_with_its_task() -> None:
    state = State(
        Tree(Path("."), frozenset({"personal"}), {"personal": "ambitos/personal/personal.md"}),
        logbook=(TEMPLATE / "AHORA.md").read_text("utf-8"),
        todo=(TEMPLATE / "PENDIENTES.md").read_text("utf-8"),
        horizons=("esta semana", "próxima semana", "fin de mes"),
    )
    path = "ambitos/personal/CADENCIAS.md"
    opened, _ = cadence.plan_emit(
        state,
        {path: CADENCES},
        {path: "personal"},
        window_days=7,
        now=datetime(2026, 9, 5, 7, 0),
    )
    state = State(
        state.tree,
        logbook=opened.files["AHORA.md"],
        todo=opened.files["PENDIENTES.md"],
        horizons=state.horizons,
    )
    texts = {path: opened.files[path]}
    scopes = {path: "personal"}
    later = datetime(2026, 10, 6, 7, 0)
    _, emission = cadence.plan_emit(state, texts, scopes, window_days=7, now=later)
    tasks, log = core.record_emission(core.EMPTY_TASKS, core.EMPTY_LOG, emission, now=later)
    assert tasks is not None and log is not None
    assert (
        "- (07:00) no se completó «pagar los gastos comunes» (vencía 2026-09-10); "
        "la ocurrencia del 2026-10-10 de «Gastos comunes» espera."
    ) in log
    assert [(t.level, t.due, t.detail) for t in core.parse_tasks(tasks)] == [
        (
            "asistente",
            "2026-10-06",
            "decidir qué hacer con el pendiente anterior de Gastos comunes",
        )
    ]
    # Con la tarea ya cerrada, el día siguiente no la reabre.
    next_tasks, next_log = core.record_emission(
        core.EMPTY_TASKS, log, emission, now=datetime(2026, 10, 7, 7, 0)
    )
    assert next_tasks is not None and core.parse_tasks(next_tasks) == []
    assert next_log == log


# ------------------------------------------------------------------------ values


def test_day_starts_reads_book_defaults_to_six_and_validates() -> None:
    assert config.leer_preferencias(texto="").day_starts == "06:00"
    book = '## Valores\n\n```yaml\nday_starts: "05:30"\n```\n'
    assert config.leer_preferencias(texto=book).day_starts == "05:30"
    # YAML lo lee como el entero 360.
    bad_book = "## Valores\n\n```yaml\nday_starts: 6:00\n```\n"
    datos = config.valores_del_libro(bad_book)
    assert "`day_starts` debe ser una hora" in "\n".join(config.problemas_de_valores(datos))
    assert config.leer_preferencias(texto=bad_book).day_starts == "06:00"
    assert config.problemas_de_valores({"day_starts": "25:00"})
    assert not config.problemas_de_valores({"day_starts": "06:00"})


def test_doctor_libro_warns_when_the_book_lacks_day_starts() -> None:
    from tuku.doctor import revisar_stylebook

    template = (TEMPLATE / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    old = template.replace('day_starts: "06:00"', "")
    assert "day_starts" not in old
    revision = revisar_stylebook(old, template)
    assert revision.aviso and "day_starts" in revision.salida


def test_plan_day_prunes_log_and_board_and_diagnoses_tasks() -> None:
    old_log = (
        core.EMPTY_LOG
        + "\n## 2026-09-01\n\n- (07:00) reciente.\n"
        + "\n## 2026-07-01\n\n- (07:00) vieja.\n"
    )
    board = (
        "---\ntype: Board\n---\n\n"
        "- (2026-08-10, 🧹 → ⚡️) aviso viejo\n"
        "- (2026-09-02, 🧹 → ⚡️) aviso vigente\n"
    )
    tasks = (
        core.EMPTY_TASKS
        + "| abierta | 2026-09-01 | fantasma | 0 | tarea vencida y sin dueño |\n"
        + "| bloqueada | 2026-09-10 | estratega | 3 | tarea bloqueada |\n"
    )
    change = core.plan_day(
        "# Actividad diaria\n",
        tasks,
        old_log,
        day_starts=time(6, 0),
        now=datetime(2026, 9, 5, 7, 0),
        periods=("turno", "descanso"),
        board=board,
    )
    assert isinstance(change, Change)
    assert "## 2026-07-01" not in change.files[core.LOG_FILE]
    assert "## 2026-09-01" in change.files[core.LOG_FILE]
    assert "aviso viejo" not in change.files[core.BOARD_FILE]
    assert "aviso vigente" in change.files[core.BOARD_FILE]
    assert "borré de la pizarra (>14 días)" in change.files[core.LOG_FILE]
    assert "Diagnóstico de TAREAS.md:" in change.message
    assert "2026-09-01 06:00" in change.files[core.TASKS_FILE]
    assert "2026-09-10 06:00" in change.files[core.TASKS_FILE]
    assert "sin agente válido" in change.message
    assert "vencida desde 2026-09-01" in change.message
    assert "bloqueada (3 intentos" in change.message
    assert "falta tarea futura de próximo período" in change.message
