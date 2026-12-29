"""Use cases of `agents`: the daily tick, the cadence emission, the log and the periods.

Each one reads the vault, hands the text to a planner of `agentic_core` (or to
`cadence.plan_emit`) and gives what it decided to `plan.apply`. Nothing here calls git:
the tick depends on its cursor, never on commits.

**What it reads and writes:** `tuku/agents/TAREAS.md`, `tuku/agents/BITACORA.md`, the
`period` of `AHORA.md`, the `Valores` of the style book (`periods`), and what the cadence
emission and the archiving touch (`CADENCIAS.md`, `AHORA.md`, `PENDIENTES.md`,
`reportes/bitacoras/`). **By hand:** see `agentic_core`."""

from __future__ import annotations

import json as json_lib
import re
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

from tuku import (
    agentic_core,
    archive,
    archivo,
    auto_core,
    cadence,
    link,
    report_core,
    stylebook,
)
from tuku import period as period_mod
from tuku.config import (
    LIBRO,
    archivo_vault,
    inicio_del_dia,
    leer_preferencias,
    periodos,
    ritmo,
    ventana_de_dias,
)
from tuku.plan import Change, apply
from tuku.resultado import Resultado


def _read(vault: Path, rel: str, default: str | None) -> str | None:
    path = vault / rel
    return archivo.leer(path) if path.is_file() else default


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
    kept = {p.lower() for p in leer_preferencias(texto=new).periods}
    warnings = []
    if (current := period_mod.read(ahora)) and current.lower() not in kept:
        warnings.append(
            f"el período en curso de AHORA.md, «{current}», ya no está en `periods`: "
            "cámbialo con `tuku agents period NOMBRE`."
        )
    for task in agentic_core.parse_tasks(tasks):
        if task.period and task.period.lower() not in kept:
            warnings.append(
                f"la tarea «{task.detail}» pide un período que ya no está en `periods`: "
                "el tick la bloqueará."
            )
    prefs = leer_preferencias(texto=new)
    message = f"periods: {', '.join(prefs.periods)}."
    if prefs.period_starts:
        message += " Empiezan: " + ", ".join(
            f"{p}, el {period_mod.WEEKDAYS[d]}" for d, p in sorted(prefs.period_starts.items())
        )
        message += "."
    else:
        message += " Sin ritmo semanal: cada cambio se anota con `tuku agents period`."
    plan = Change(
        {LIBRO: new},
        message,
        warnings=tuple(warnings),
    )
    return apply(vault, plan, today=now.date())


def log_in_vault(vault: Path, *, body: str, now: datetime) -> Resultado:
    """Writes a line in today's section of the log, which it creates if the vault has none."""
    log = _read(vault, agentic_core.LOG_FILE, agentic_core.EMPTY_LOG) or ""
    plan = agentic_core.plan_log(log, body=body, now=now)
    return apply(vault, plan, today=now.date())


def message_in_vault(
    vault: Path, *, sender: str, receiver: str, body: str, now: datetime
) -> Resultado:
    """`tuku agents message`: a line on the board, from one agent to another or the user."""
    if not body.strip():
        return Resultado.rechazo("el mensaje está vacío.")
    board = _read(vault, agentic_core.BOARD_FILE, None)
    if board is None:
        return Resultado.rechazo(f"falta `{agentic_core.BOARD_FILE}`.")
    new = auto_core.message(board, sender, receiver, body, now)
    if new == board:
        return Resultado.hecho("ese mensaje ya estaba en la pizarra.")
    return apply(vault, Change({agentic_core.BOARD_FILE: new}, "mensaje dejado en la pizarra."))


def due_in_vault(
    vault: Path, *, now: datetime, agente: str | None = None, json: bool = False
) -> Resultado:
    """List due tasks by agent without changing the vault."""
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    rows = agentic_core.due_rows(tasks, now=now)
    grouped: list[tuple[str, list[agentic_core.Task]]] = []
    for level in agentic_core.LEVELS:
        if agente is not None and level != agente:
            continue
        level_rows = [task for task in rows if task.level == level]
        if level_rows:
            grouped.append((level, level_rows))
    if not grouped:
        return Resultado.hecho("sin tareas vencidas.")
    if json:
        payload = [
            {
                "agente": level,
                "tareas": [
                    {
                        "vence": task.due,
                        "skill": task.skill,
                        "detalle": task.detail,
                        "intentos": task.attempts,
                    }
                    for task in level_rows
                ],
            }
            for level, level_rows in grouped
        ]
        return Resultado.hecho(json_lib.dumps(payload, ensure_ascii=False))
    lines: list[str] = []
    for level, level_rows in grouped:
        lines.append(f"{level}:")
        lines.extend(f"- {task.due}: {task.summary}" for task in level_rows)
    return Resultado.hecho("\n".join(lines))


def take_in_vault(vault: Path, *, level: str, now: datetime) -> Resultado:
    """Claim every due task of one agent."""
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    new_tasks, count = agentic_core.claim(tasks, level=level, now=now)
    if count == 0:
        return Resultado.hecho("sin tareas vencidas que tomar.")
    plan = Change(
        {agentic_core.TASKS_FILE: new_tasks},
        f"{level}: {count} tarea(s) en curso.",
    )
    return apply(vault, plan)


def release_in_vault(vault: Path, *, level: str) -> Resultado:
    """Release every task one agent has in progress."""
    tasks = _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or ""
    new_tasks, count = agentic_core.release(tasks, level=level)
    if count == 0:
        return Resultado.hecho("sin tareas en curso que liberar.")
    plan = Change(
        {agentic_core.TASKS_FILE: new_tasks},
        f"{level}: {count} tarea(s) devueltas a abierta.",
    )
    return apply(vault, plan)


_AGENT_LOG_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})-.*\.md$")


def _linked_paths(vault: Path, file: Path) -> set[str]:
    """The local paths, relative to the vault, that the Markdown links of `file` point to."""
    found: set[str] = set()

    def seen(path: str) -> bool:
        found.add(path)
        return True

    link.rotos(file.read_text(encoding="utf-8"), file.relative_to(vault).as_posix(), seen)
    return found


def _prune_agent_log_files(vault: Path, today: date) -> int:
    """Deletes agent logs older than `LOG_RETENTION_DAYS` (`tuku/agents/<agente>/bitacora/`).

    A log that a surviving file still links stays, so pruning never leaves a broken link.
    """
    agents_dir = vault / "tuku" / "agents"
    if not agents_dir.is_dir():
        return 0
    cutoff = today - timedelta(days=agentic_core.LOG_RETENTION_DAYS)
    old: dict[str, Path] = {}
    for log_file in sorted(agents_dir.glob("*/bitacora/*.md")):
        if m := _AGENT_LOG_FILE.match(log_file.name):
            try:
                day = date.fromisoformat(m.group(1))
            except ValueError:
                continue
            if day < cutoff:
                old[log_file.relative_to(vault).as_posix()] = log_file
    if not old:
        return 0
    survivors = [f for f in archivo.vault_markdown(vault) if f not in old.values()]
    while survivors:
        for path in _linked_paths(vault, survivors.pop()):
            if kept := old.pop(path, None):
                survivors.append(kept)
    for log_file in old.values():
        log_file.unlink()
    return len(old)


def day_in_vault(vault: Path, *, now: datetime) -> Resultado:
    return tick_in_vault(vault, now=now)[0]


_NOTHING = cadence.Emission((), ())


def _enter(
    vault: Path, plan: Change, before: str, now: datetime
) -> tuple[Change, cadence.Emission]:
    """`plan` with the pendings of the cadences `al entrar en X`, if the tick entered X."""
    ahora, log = plan.files.get("AHORA.md"), plan.files[agentic_core.LOG_FILE]
    entered = report_core.spans(log)[-1:]
    if ahora is None or not entered or entered[0].name != period_mod.read(ahora):
        return plan, _NOTHING
    if entered[0] in report_core.spans(before) or not cadence.files(vault):
        return plan, _NOTHING
    state, texts, scopes = cadence.read_inputs(vault)
    state, emission, warnings = cadence.plan_events(
        replace(state, logbook=ahora),
        texts,
        scopes,
        entering=entered[0].name,
        start=entered[0].start,
        periods=periodos(vault),
        now=now,
    )
    if not emission.opened and not emission.blocked:
        return plan, emission
    tasks, new_log = agentic_core.record_emission(
        plan.files[agentic_core.TASKS_FILE], log, emission, now=now
    )
    files = {
        **plan.files,
        **cadence.state_files(state),
        agentic_core.TASKS_FILE: tasks or "",
        agentic_core.LOG_FILE: new_log or "",
    }
    message = plan.message
    if emission.opened:
        opened = "; ".join(map(str, emission.opened))
        message = f"pendientes abiertos al empezar el período: {opened}.\n{message}"
    return replace(plan, files=files, message=message, warnings=tuple(warnings)), emission


def tick_in_vault(vault: Path, *, now: datetime) -> tuple[Resultado, cadence.Emission]:
    """The tick: applies due period, prunes logs/board, updates cursor and regenerates views.

    Entering a period opens the pendings of its cadences, which are returned too. Before
    `day_starts` it does nothing. The files of `tuku/agents/` that the vault lacks are
    created from their skeleton.
    """
    start = inicio_del_dia(vault)
    if early := agentic_core.not_started(now, start):
        return early, _NOTHING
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
        starts=ritmo(vault),
        board=board,
    )
    emission = _NOTHING
    if isinstance(plan, Change):
        plan, emission = _enter(vault, plan, log, now)
    result = apply(vault, plan, today=now.date())
    removed = _prune_agent_log_files(vault, now.date())
    if removed and result.ok:
        note = f"bitácoras de agentes podadas ({removed} archivo(s) >30 días)."
        result = Resultado.hecho(f"{result.mensaje}\n{note}", avisos=result.avisos)
    return result, emission


def switch_in_vault(
    vault: Path,
    *,
    name: str,
    start: date | None,
    until: date | None,
    then: str | None,
    now: datetime,
) -> Resultado:
    """`tuku agents period`: writes the period tasks and applies them if they are due."""
    first = start or now.date()
    plan = agentic_core.plan_switch(
        _read(vault, agentic_core.TASKS_FILE, agentic_core.EMPTY_TASKS) or "",
        name=name,
        start=first,
        until=until,
        then=then,
        current=period_mod.read(_read(vault, "AHORA.md", "") or ""),
        periods=periodos(vault),
        starts=ritmo(vault),
    )
    result = apply(vault, plan)
    if result.ok and first <= now.date():
        ticked = day_in_vault(vault, now=now)
        return ticked if not ticked.ok else result
    return result


def emit_in_vault(vault: Path, *, now: datetime) -> Resultado:
    return emission_in_vault(vault, now=now)[0]


def emission_in_vault(vault: Path, *, now: datetime) -> tuple[Resultado, cadence.Emission]:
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
    return apply(vault, replace(plan, files=files), today=now.date()), emission
