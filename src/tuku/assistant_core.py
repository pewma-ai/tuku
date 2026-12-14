"""The core of `assistant`: the tasks table, the assistant's log and the daily tick, as text.

Pure functions from text to text: they read no disk and no clock. `assistant` holds the
use cases that read the vault, call these planners and hand the `Change` to `plan.apply`.

The assistant's corner is `asistente/` (`devel/borradores/asistente.md`):

- `TAREAS.md`: its work plan, one table with the columns `Estado`, `Vence`, `Nivel`,
  `Intentos` and `Detalle`. A done task leaves the table and stays in the log.
- `BITACORA.md`: what ran, when, and what failed or surprised it, one `## AAAA-MM-DD`
  section per day. `- [ ]` marks what needs the author until he ticks it. A visible
  cursor, `**Último día procesado:** AAAA-MM-DD`, tells where the tick stopped.

**The tick** (`plan_day`) processes today and nothing before it: it runs the cadence
emission, logs what the emission opened or left waiting, and moves the cursor. If the
cursor is two or more days behind (TUKU slept), the days in between are not emitted: the
log says how many did not run and a task asks how much to catch up. Without a cursor
(the first run) nothing is behind.

**What it reads and writes:** `asistente/TAREAS.md` and `asistente/BITACORA.md`, and what
the cadence emission touches. **By hand:** add or delete a row of the table, write the
line of the log under its day, and set the cursor.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from tuku import cadence, todo_core
from tuku.plan import Change, State
from tuku.resultado import Resultado

TASKS_FILE = "asistente/TAREAS.md"
LOG_FILE = "asistente/BITACORA.md"

STATES = ("abierta", "en curso", "bloqueada")
LEVELS = ("janitor", "reportero", "estratega")

HEADER = "| Estado | Vence | Nivel | Intentos | Detalle |"

#: The files as `tuku init` seeds them; `template/vanilla/asistente/` holds the same text.
EMPTY_TASKS = f"""\
---
type: Tasks
description: "El plan de trabajo del asistente: tareas, no pendientes."
---

Estados: abierta, en curso, bloqueada. Niveles: janitor, reportero, estratega.

{HEADER}
| ------ | ----- | ----- | -------- | ------- |
"""

EMPTY_LOG = """\
---
type: Assistant Log
description: "Qué corrió el asistente, cuándo, y lo que falló o lo sorprendió."
---

**Último día procesado:** nunca

Una sección `## AAAA-MM-DD` por día. `- [ ]` es lo que necesita al autor.
"""

CATCH_UP_TASK = "preguntar cuánto ponerse al día"


def decide_task(cadence_name: str) -> str:
    """The task of a cadence whose previous occurrence is still open."""
    return f"decidir qué hacer con el pendiente anterior de {cadence_name}"


# ---------------------------------------------------------------- the tasks table

_CELL = r"(?:[^|\n\\]|\\.)*"
_ROW = re.compile(rf"^\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|\s*$")


@dataclass(frozen=True)
class Task:
    """A row of `TAREAS.md`."""

    state: str
    due: str
    level: str
    attempts: int
    detail: str

    def line(self) -> str:
        detail = self.detail.replace("|", r"\|")
        return f"| {self.state} | {self.due} | {self.level} | {self.attempts} | {detail} |"

    def is_due(self, now: datetime) -> bool:
        """Due today at the hour it says, or earlier. A task without a readable date is due."""
        parts = self.due.split()
        try:
            day = date.fromisoformat(parts[0])
        except IndexError, ValueError:
            return True
        if day != now.date():
            return day < now.date()
        return len(parts) < 2 or parts[1] <= now.strftime("%H:%M")


def _is_separator(line: str) -> bool:
    return bool(line.strip()) and set(line.strip()) <= set("| -:")


def _task_of(line: str) -> Task | None:
    if _is_separator(line):
        return None
    m = _ROW.match(line)
    if m is None:
        return None
    state, due, level, attempts, detail = (g.strip() for g in m.groups())
    if state == "Estado" and detail == "Detalle":
        return None
    return Task(
        state,
        due,
        level,
        int(attempts) if attempts.isdigit() else 0,
        detail.replace(r"\|", "|"),
    )


def parse_tasks(text: str) -> list[Task]:
    """The rows of the table, in the order of the file."""
    return [t for line in text.splitlines() if (t := _task_of(line))]


def _table_end(lines: list[str]) -> int | None:
    """Index just after the last row of the table, or `None` if the file has no table."""
    for i, line in enumerate(lines):
        if _is_separator(line) and line.strip().startswith("|"):
            end = i + 1
            while end < len(lines) and _task_of(lines[end]) is not None:
                end += 1
            return end
    return None


def _no_table() -> Resultado:
    return Resultado.rechazo(
        f"{TASKS_FILE} no tiene la tabla de tareas. "
        f"Agrégale la cabecera `{HEADER}` y su separador."
    )


def _joined(lines: list[str]) -> str:
    return "\n".join(lines) + "\n"


def _same(a: str, b: str) -> bool:
    return todo_core.clave(a) == todo_core.clave(b)


def plan_task_open(
    tasks: str, *, detail: str, due: str, level: str, now: datetime
) -> Change | Resultado:
    """The change of `tuku assistant task open`: a row at the end of the table.

    Idempotent: a task with the same detail already in the table is not added again.
    """
    if level not in LEVELS:
        return Resultado.rechazo(
            f"`{level}` no es un nivel. Usa uno de {', '.join(f'`{n}`' for n in LEVELS)}."
        )
    lines = tasks.splitlines()
    end = _table_end(lines)
    if end is None:
        return _no_table()
    if any(_same(t.detail, detail) for t in parse_tasks(tasks)):
        return Change({}, f"la tarea ya estaba abierta: {detail}")
    row = Task("abierta", due, level, 0, detail).line()
    return Change(
        {TASKS_FILE: _joined([*lines[:end], row, *lines[end:]])}, f"tarea abierta: {detail}"
    )


def plan_task_close(
    tasks: str, log: str, *, detail: str, reason: str, now: datetime
) -> Change | Resultado:
    """The change of `tuku assistant task close`: the row leaves the table, the log notes it."""
    lines = tasks.splitlines()
    if _table_end(lines) is None:
        return _no_table()
    found = next(
        (i for i, x in enumerate(lines) if (t := _task_of(x)) and _same(t.detail, detail)), None
    )
    body = f"tarea cerrada: {detail}"
    if found is None:
        if any(b == body or b.startswith(f"{body}. ") for b in _bodies(log)):
            return Change({}, f"la tarea ya estaba cerrada: {detail}")
        abiertas = "; ".join(t.detail for t in parse_tasks(tasks)) or "ninguna"
        return Resultado.rechazo(
            f"no hay una tarea con el detalle «{detail}». Abiertas: {abiertas}. "
            "Repite el texto de `tuku assistant task list`."
        )
    del lines[found]
    note = f"{body}. {reason.strip()}" if reason.strip() else body
    new_log = add_log_lines(log, now.date(), [LogLine(note)], at=now.time())
    return Change({TASKS_FILE: _joined(lines), LOG_FILE: new_log}, f"tarea cerrada: {detail}")


def next_task(tasks: str, now: datetime) -> Task | None:
    """The first open task that is due: by `Vence`, then by order in the file."""
    due = [t for t in parse_tasks(tasks) if t.state == "abierta" and t.is_due(now)]
    return min(due, key=lambda t: t.due or "0000-00-00", default=None)


def plan_task_next(tasks: str, now: datetime) -> Resultado:
    """What `tuku assistant task next` prints: the task, or a rejection without error."""
    task = next_task(tasks, now)
    if task is None:
        return Resultado.rechazo(
            "sin tareas abiertas y vencidas: no hay nada que hacer. "
            "Ábrelas con `tuku assistant task open` o espera al próximo `tuku assistant day`.",
            error=False,
        )
    due = f", vence {task.due}" if task.due else ""
    tries = f", {task.attempts} intento(s)" if task.attempts else ""
    return Resultado.hecho(f"{task.level}: {task.detail} ({task.state}{due}{tries})")


def plan_task_list(tasks: str) -> Resultado:
    """What `tuku assistant task list` prints: one line per task."""
    rows = parse_tasks(tasks)
    if not rows:
        return Resultado.hecho("sin tareas.")
    return Resultado.hecho(
        "\n".join(
            f"- {t.state}, vence {t.due or 'sin fecha'}, {t.level}, "
            f"{t.attempts} intento(s): {t.detail}"
            for t in rows
        )
    )


# ---------------------------------------------------------------------- the log

_CURSOR = re.compile(r"^\*\*Último día procesado:\*\*\s*(?P<v>.*?)\s*$")
_DAY = re.compile(r"^## (?P<d>\d{4}-\d{2}-\d{2})\s*$")
_BODY = re.compile(r"^- (?:\[[ xX]\] )?(?:\(\d{2}:\d{2}\) )?(?P<b>.*)$")


@dataclass(frozen=True)
class LogLine:
    """A line of the log: `needs_author` marks it `- [ ]` until the author ticks it."""

    body: str
    needs_author: bool = False

    def render(self, at: time) -> str:
        box = "[ ] " if self.needs_author else ""
        return f"- {box}({at.strftime('%H:%M')}) {self.body}"


def _bodies(log: str, day: date | None = None) -> set[str]:
    """The text of every line of the log, or of one day's section."""
    found: set[str] = set()
    current: str | None = None
    for line in log.splitlines():
        if m := _DAY.match(line):
            current = m["d"]
        elif (m := _BODY.match(line)) and (day is None or current == day.isoformat()):
            found.add(m["b"])
    return found


def log_cursor(log: str) -> date | None:
    """The day of `**Último día procesado:**`, or `None` if it says anything else."""
    for line in log.splitlines():
        if m := _CURSOR.match(line):
            try:
                return date.fromisoformat(m["v"])
            except ValueError:
                return None
    return None


def with_log_cursor(log: str, day: date) -> str:
    """`log` with the cursor set to `day`: replaced if there, else after the frontmatter."""
    lines = log.splitlines()
    new = f"**Último día procesado:** {day.isoformat()}"
    for i, line in enumerate(lines):
        if _CURSOR.match(line):
            lines[i] = new
            return _joined(lines)
    at = 0
    if lines and lines[0].strip() == "---":
        at = next((i + 1 for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
    return _joined([*lines[:at], "", new, *lines[at:]])


def add_log_lines(log: str, day: date, new: list[LogLine], *, at: time) -> str:
    """`log` with `new` under the section of `day`, created if missing. Repeats are skipped.

    Sections go newest first. Lines keep the order they are written in, inside their day.
    """
    present = _bodies(log, day)
    rendered = [line.render(at) for line in new if line.body not in present]
    if not rendered:
        return log
    lines = log.splitlines()
    heading = f"## {day.isoformat()}"
    start = next((i for i, line in enumerate(lines) if line.strip() == heading), None)
    if start is None:
        later = [
            i
            for i, line in enumerate(lines)
            if (m := _DAY.match(line)) and m["d"] < day.isoformat()
        ]
        at_index = later[0] if later else len(lines)
        before = lines[:at_index]
        while before and not before[-1].strip():
            before.pop()
        after = lines[at_index:]
        return _joined([*before, "", heading, "", *rendered, *(["", *after] if after else [])])
    end = start + 1
    last = start
    while end < len(lines) and not lines[end].startswith("## "):
        if lines[end].strip():
            last = end
        end += 1
    return _joined([*lines[: last + 1], *rendered, *lines[last + 1 :]])


def plan_log(log: str, *, body: str, ask: bool, now: datetime) -> Change:
    """The change of `tuku assistant log`: a line under today. `ask` marks it `- [ ]`.

    Idempotent: a line with the same text already under today is not written again.
    """
    new = add_log_lines(log, now.date(), [LogLine(body, needs_author=ask)], at=now.time())
    message = "anotado en la bitácora." if new != log else "ya estaba en la bitácora de hoy."
    return Change({LOG_FILE: new}, message)


# ---------------------------------------------------------- recording an emission


def record_emission(
    tasks: str | None,
    log: str | None,
    emission: cadence.Emission,
    *,
    now: datetime,
) -> tuple[str | None, str | None]:
    """The tasks and the log after noting what an emission opened or left waiting.

    A cadence that waits for its previous pending is noted once («no se completó …»): the
    first time, the log says it and the task `decidir qué hacer con el pendiente anterior
    de <cadencia>` opens, janitor level, due today. A `None` text is a file that does not
    exist and is left alone.
    """
    today = now.date()
    for item in emission.opened:
        if log is not None:
            body = (
                f"abrí el pendiente «{item.text}» (vence {item.due}) "
                f"por la cadencia «{item.cadence}»."
            )
            log = add_log_lines(log, today, [LogLine(body)], at=now.time())
    for stuck in emission.blocked:
        body = (
            f"no se completó «{stuck.text}» (vencía {stuck.previous_due}); "
            f"la ocurrencia del {stuck.due} de «{stuck.cadence}» espera."
        )
        if log is None or body in _bodies(log):
            continue
        log = add_log_lines(log, today, [LogLine(body)], at=now.time())
        if tasks is not None:
            tasks = _opened(tasks, decide_task(stuck.cadence), today)
    return tasks, log


def _opened(tasks: str, detail: str, today: date) -> str:
    """`tasks` with a janitor task due today, unless the table already has it."""
    plan = plan_task_open(
        tasks,
        detail=detail,
        due=today.isoformat(),
        level="janitor",
        now=datetime.combine(today, time()),
    )
    return plan.files.get(TASKS_FILE, tasks) if isinstance(plan, Change) else tasks


# ------------------------------------------------------------------------ the tick


def not_started(now: datetime, day_starts: time) -> Resultado | None:
    """The answer of the tick before the day starts, or `None` once it has."""
    if now.time().replace(second=0, microsecond=0) >= day_starts:
        return None
    return Resultado.hecho(
        f"antes de las {day_starts.strftime('%H:%M')} el día no empieza: "
        f"no proceso el {now.date().isoformat()} y no escribo nada."
    )


def plan_day(
    state: State,
    texts: Mapping[str, str],
    scopes: Mapping[str, str | None],
    tasks: str,
    log: str,
    *,
    window_days: int,
    day_starts: time,
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku assistant day`: today's emission, its log and the cursor.

    Before `day_starts` the day has not begun and nothing is decided. Otherwise only today
    is processed; if the cursor is two or more days behind, what those days would have
    emitted is not emitted: the log says how many days did not run and the task
    `preguntar cuánto ponerse al día` opens. The second run of a day changes nothing.
    """
    if early := not_started(now, day_starts):
        return early
    today = now.date()
    cursor = log_cursor(log)
    emit, emission = cadence.plan_emit(state, texts, scopes, window_days=window_days, now=now)
    new_tasks, new_log = record_emission(tasks, log, emission, now=now)
    assert new_tasks is not None and new_log is not None
    notes = (
        [f"pendientes abiertos: {'; '.join(map(str, emission.opened))}"]
        if emission.opened
        else []
    )
    if emission.blocked:
        notes.append(f"esperan al pendiente anterior: {'; '.join(map(str, emission.blocked))}")
    if cursor is not None and (today - cursor).days >= 2:
        skipped = (today - cursor).days - 1
        first, last = cursor + timedelta(days=1), today - timedelta(days=1)
        span = (
            first.isoformat()
            if skipped == 1
            else f"del {first.isoformat()} al {last.isoformat()}"
        )
        body = (
            f"TUKU no corrió {skipped} día(s) ({span}): no emití lo atrasado, "
            f"solo el {today.isoformat()}. "
            f"Falta decidir cuánto ponerse al día (tarea «{CATCH_UP_TASK}»)."
        )
        before = new_log
        new_log = add_log_lines(
            new_log, today, [LogLine(body, needs_author=True)], at=now.time()
        )
        if new_log != before:
            new_tasks = _opened(new_tasks, CATCH_UP_TASK, today)
            notes.append(f"{skipped} día(s) sin correr: no emití lo atrasado")
    if cursor is None or cursor < today:
        new_log = with_log_cursor(new_log, today)
        notes.append(f"día {today.isoformat()} procesado")
    files = {**emit.files, TASKS_FILE: new_tasks, LOG_FILE: new_log}
    message = (
        ". ".join(notes) + "." if notes else f"el día {today.isoformat()} ya estaba al día."
    )
    return Change(
        files,
        message,
        warnings=emit.warnings,
        regenerate=("AHORA.md", "PENDIENTES.md"),
    )
