"""Use cases of `assistant`: tasks, the daily tick and the cadence emission with its log.

Each one reads the vault, hands the text to a planner of `agentic_core` (or to
`cadence.plan_emit`) and gives what it decided to `plan.apply`. Nothing here calls git:
the tick depends on its cursor, never on commits.

**What it reads and writes:** `agents/TAREAS.md`, `agents/BITACORA.md`,
`agents/APRENDIDO.md` (`learn`), the `period` of
`AHORA.md`, the `Valores` of the style book (`periods`), and what the cadence emission and
the archiving touch (`CADENCIAS.md`, `AHORA.md`, `PENDIENTES.md`, `bitacoras/`). **By hand:**
see `agentic_core`.
"""

from __future__ import annotations

import re
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

from tuku import agentic_core, archive, archivo, cadence, learned_core, stylebook
from tuku import period as period_mod
from tuku.config import (
    LIBRO,
    archivo_vault,
    inicio_del_dia,
    periodos,
    ventana_de_dias,
)
from tuku.plan import Change, apply
from tuku.resultado import Resultado


def _read(vault: Path, rel: str, default: str | None) -> str | None:
    path = vault / rel
    return archivo.leer(path) if path.is_file() else default


def open_task_in_vault(
    vault: Path,
    *,
    detail: str,
    due: str,
    level: str,
    now: datetime,
    period_name: str | None = None,
) -> Resultado:
    """Opens a task in `agents/TAREAS.md`, which it creates if the vault has none.

    With `period_name` it is a period task, checked against `periods` of the book.
    """
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    plan = agentic_core.plan_task_open(
        tasks,
        detail=detail,
        due=due or now.date().isoformat(),
        level=level,
        now=now,
        period_name=period_name,
        periods=periodos(vault),
    )
    return apply(vault, plan, today=now.date())


def update_task_in_vault(
    vault: Path,
    *,
    detail: str,
    status: str | None,
    attempts: int | None,
    due: str,
    now: datetime,
) -> Resultado:
    """Changes the state, the attempts or the due date of a task; 3 attempts block it."""
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    plan = agentic_core.plan_task_update(
        tasks, log, detail=detail, status=status, attempts=attempts, due=due, now=now
    )
    return apply(vault, plan, today=now.date())


def set_periods_in_vault(vault: Path, *, names: list[str], now: datetime) -> Resultado:
    """`tuku agents stylebook set-periods`: sets `periods` in the `Valores` of the book.

    HOOK POINT: every change the assistant makes to the style book passes through a function
    like this one, after it has the new text and before `apply` writes it. A hook on
    `stylebook` changes (confirm with the author, notify, back up) hangs here. None yet.
    """
    book_path = archivo_vault(vault, LIBRO)
    new = stylebook.set_periods(archivo.leer(book_path), names)
    if isinstance(new, Resultado):
        return new
    ahora = archivo.leer(vault / "AHORA.md") if (vault / "AHORA.md").is_file() else ""
    tasks = _read(vault, agentic_core.TASKS_FILE, "") or ""
    kept = {n.strip().lower() for n in names}
    warnings = []
    if (current := period_mod.read(ahora)) and current.lower() not in kept:
        warnings.append(
            f"el período en curso de AHORA.md, «{current}», ya no está en `periods`: "
            "`tuku doctor` lo avisará hasta que lo cambie una tarea de período."
        )
    for task in agentic_core.parse_tasks(tasks):
        if task.period and task.period.lower() not in kept:
            warnings.append(
                f"la tarea «{task.detail}» pide un período que ya no está en `periods`: "
                "el tick la bloqueará."
            )
    plan = Change(
        {LIBRO: new},
        f"periods: {', '.join(n.strip() for n in names)}.",
        warnings=tuple(warnings),
    )
    return apply(vault, plan, today=now.date())


def close_task_in_vault(vault: Path, *, detail: str, reason: str, now: datetime) -> Resultado:
    """Takes the task out of the table and notes it in the log."""
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    plan = agentic_core.plan_task_close(tasks, log, detail=detail, reason=reason, now=now)
    return apply(vault, plan, today=now.date())


def list_tasks_in_vault(vault: Path) -> Resultado:
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    return agentic_core.plan_task_list(tasks)


def next_task_in_vault(vault: Path, *, now: datetime) -> Resultado:
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    return agentic_core.plan_task_next(tasks, now)


def log_in_vault(vault: Path, *, body: str, ask: bool, now: datetime) -> Resultado:
    """Writes a line in today's section of the log, which it creates if the vault has none."""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    plan = agentic_core.plan_log(log, body=body, ask=ask, now=now)
    return apply(vault, plan, today=now.date())


_AGENT_LOG_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})-.*\.md$")


def _prune_agent_log_files(vault: Path, today: date) -> int:
    """Deletes `agents/<agente>/bitacora/AAAA-MM-DD-*.md` older than `LOG_RETENTION_DAYS`."""
    agents_dir = vault / "agents"
    if not agents_dir.is_dir():
        return 0
    cutoff = today - timedelta(days=agentic_core.LOG_RETENTION_DAYS)
    removed = 0
    for log_file in sorted(agents_dir.glob("*/bitacora/*.md")):
        if m := _AGENT_LOG_FILE.match(log_file.name):
            try:
                day = date.fromisoformat(m.group(1))
            except ValueError:
                continue
            if day < cutoff:
                log_file.unlink()
                removed += 1
    return removed


def day_in_vault(vault: Path, *, now: datetime) -> Resultado:
    """The tick: applies due period, prunes logs/board, updates cursor and regenerates views.

    Before `day_starts` it does nothing. The files of `agents/` that the vault lacks are
    created from their skeleton.
    """
    start = inicio_del_dia(vault)
    if early := agentic_core.not_started(now, start):
        return early
    ahora = _read(vault, "AHORA.md", "") or ""
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    board = _read(vault, agentic_core.BOARD_FILE, None)
    plan = agentic_core.plan_day(
        ahora,
        tasks,
        log,
        day_starts=start,
        now=now,
        periods=periodos(vault),
        board=board,
    )
    result = apply(vault, plan, today=now.date())
    removed = _prune_agent_log_files(vault, now.date())
    if removed and result.ok:
        note = f"bitácoras de agentes podadas ({removed} archivo(s) >30 días)."
        return Resultado.hecho(f"{result.mensaje}\n{note}", avisos=result.avisos)
    return result


def emit_in_vault(vault: Path, *, now: datetime) -> Resultado:
    """`cadence.emit_in_vault`, and what it opens or leaves waiting goes to the log.

    By hand the corner is not created: a vault without `BITACORA.md` or `TAREAS.md`
    emits as before and leaves them alone.
    """
    archive.archivar_en_vault(vault, now.date())
    state, texts, scopes = cadence.read_inputs(vault)
    plan, emission = cadence.plan_emit(
        state,
        texts,
        scopes,
        window_days=ventana_de_dias(vault),
        now=now,
        periods=periodos(vault),
    )
    tasks = _read(vault, agentic_core.TASKS_FILE, None)
    log = _read(vault, agentic_core.LOG_FILE, None)
    new_tasks, new_log = agentic_core.record_emission(tasks, log, emission, now=now)
    files = dict(plan.files)
    if new_tasks is not None:
        files[agentic_core.TASKS_FILE] = new_tasks
    if new_log is not None:
        files[agentic_core.LOG_FILE] = new_log
    return apply(vault, replace(plan, files=files), today=now.date())


def learn_in_vault(
    vault: Path, *, body: str, evidence: list[str], topic: str | None, now: datetime
) -> Resultado:
    """`tuku agents learn`: notes an inference with its evidence in `APRENDIDO.md`.

    The file and the log are created from their skeleton if the vault lacks them.
    """
    learned = _read(vault, learned_core.LEARNED_FILE, learned_core.EMPTY_LEARNED) or ""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    plan = learned_core.plan_learn(
        learned, log, body=body, evidence=evidence, topic=topic, now=now
    )
    return apply(vault, plan, today=now.date())


def learn_list_in_vault(vault: Path, *, status: str | None) -> Resultado:
    """`tuku agents learn list`: the inferences, one line each."""
    learned = _read(vault, learned_core.LEARNED_FILE, learned_core.EMPTY_LEARNED) or ""
    return learned_core.plan_list(learned, status)


def learn_mark_in_vault(vault: Path, *, text: str, status: str, now: datetime) -> Resultado:
    """`tuku agents learn mark`: changes the state of an inference."""
    learned = _read(vault, learned_core.LEARNED_FILE, learned_core.EMPTY_LEARNED) or ""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    plan = learned_core.plan_mark(learned, log, text=text, status=status, now=now)
    return apply(vault, plan, today=now.date())
