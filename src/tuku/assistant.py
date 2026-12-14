"""Use cases of `assistant`: tasks, the daily tick and the cadence emission with its log.

Each one reads the vault, hands the text to a planner of `assistant_core` (or to
`cadence.plan_emit`) and gives what it decided to `plan.apply`. Nothing here calls git:
the tick depends on its cursor, never on commits.

**What it reads and writes:** `asistente/TAREAS.md`, `asistente/BITACORA.md`, and what the
cadence emission and the archiving touch (`CADENCIAS.md`, `AHORA.md`, `PENDIENTES.md`,
`bitacoras/`). **By hand:** see `assistant_core`.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from pathlib import Path

from tuku import archive, archivo, assistant_core, cadence
from tuku.config import inicio_del_dia, ventana_de_dias
from tuku.plan import apply
from tuku.resultado import Resultado


def _read(vault: Path, rel: str, default: str | None) -> str | None:
    path = vault / rel
    return archivo.leer(path) if path.is_file() else default


def open_task_in_vault(
    vault: Path, *, detail: str, due: str, level: str, now: datetime
) -> Resultado:
    """Opens a task in `asistente/TAREAS.md`, which it creates if the vault has none."""
    tasks = _read(vault, assistant_core.TASKS_FILE, assistant_core.EMPTY_TASKS) or ""
    plan = assistant_core.plan_task_open(
        tasks, detail=detail, due=due or now.date().isoformat(), level=level, now=now
    )
    return apply(vault, plan, today=now.date())


def close_task_in_vault(vault: Path, *, detail: str, reason: str, now: datetime) -> Resultado:
    """Takes the task out of the table and notes it in the log."""
    tasks = _read(vault, assistant_core.TASKS_FILE, assistant_core.EMPTY_TASKS) or ""
    log = _read(vault, assistant_core.LOG_FILE, assistant_core.EMPTY_LOG) or ""
    plan = assistant_core.plan_task_close(tasks, log, detail=detail, reason=reason, now=now)
    return apply(vault, plan, today=now.date())


def list_tasks_in_vault(vault: Path) -> Resultado:
    tasks = _read(vault, assistant_core.TASKS_FILE, assistant_core.EMPTY_TASKS) or ""
    return assistant_core.plan_task_list(tasks)


def next_task_in_vault(vault: Path, *, now: datetime) -> Resultado:
    tasks = _read(vault, assistant_core.TASKS_FILE, assistant_core.EMPTY_TASKS) or ""
    return assistant_core.plan_task_next(tasks, now)


def log_in_vault(vault: Path, *, body: str, ask: bool, now: datetime) -> Resultado:
    """Writes a line in today's section of the log, which it creates if the vault has none."""
    log = _read(vault, assistant_core.LOG_FILE, assistant_core.EMPTY_LOG) or ""
    plan = assistant_core.plan_log(log, body=body, ask=ask, now=now)
    return apply(vault, plan, today=now.date())


def day_in_vault(vault: Path, *, now: datetime) -> Resultado:
    """The tick: archives, emits the cadences, notes it in the log and moves the cursor.

    Before `day_starts` it does nothing, not even archive. The files of the corner that
    the vault lacks are created from their skeleton.
    """
    start = inicio_del_dia(vault)
    if early := assistant_core.not_started(now, start):
        return early
    archive.archivar_en_vault(vault, now.date())
    state, texts, scopes = cadence.read_inputs(vault)
    tasks = _read(vault, assistant_core.TASKS_FILE, assistant_core.EMPTY_TASKS) or ""
    log = _read(vault, assistant_core.LOG_FILE, assistant_core.EMPTY_LOG) or ""
    plan = assistant_core.plan_day(
        state,
        texts,
        scopes,
        tasks,
        log,
        window_days=ventana_de_dias(vault),
        day_starts=start,
        now=now,
    )
    return apply(vault, plan, today=now.date())


def emit_in_vault(vault: Path, *, now: datetime) -> Resultado:
    """`cadence.emit_in_vault`, and what it opens or leaves waiting goes to the log.

    By hand the corner is not created: a vault without `BITACORA.md` or `TAREAS.md`
    emits as before and leaves them alone.
    """
    archive.archivar_en_vault(vault, now.date())
    state, texts, scopes = cadence.read_inputs(vault)
    plan, emission = cadence.plan_emit(
        state, texts, scopes, window_days=ventana_de_dias(vault), now=now
    )
    tasks = _read(vault, assistant_core.TASKS_FILE, None)
    log = _read(vault, assistant_core.LOG_FILE, None)
    new_tasks, new_log = assistant_core.record_emission(tasks, log, emission, now=now)
    files = dict(plan.files)
    if new_tasks is not None:
        files[assistant_core.TASKS_FILE] = new_tasks
    if new_log is not None:
        files[assistant_core.LOG_FILE] = new_log
    return apply(vault, replace(plan, files=files), today=now.date())
