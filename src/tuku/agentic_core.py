"""The core of the agents' work: the tasks table, the agents' log and the daily tick, as text.

Pure functions from text to text: they read no disk and no clock. `agentic` holds the
use cases that read the vault, call these planners and hand the `Change` to `plan.apply`.

The agents' corner is `tuku/agents/`:

- `TAREAS.md`: their work plan, one table with the columns `Estado`, `Vence`, `Agente`,
  `Intentos`, `Skill` and `Detalle`. A done task leaves the table and stays in the log.
- `BITACORA.md`: what ran, when, and what failed or surprised them, one `## AAAA-MM-DD`
  section per day. `- [ ]` marks what needs the author until he ticks it. A visible
  cursor, `**Último día procesado:** AAAA-MM-DD`, tells the last day the tick ran.
- `PIZARRA.md`: the notices; the tick prunes the old ones.

**The tick** (`plan_day`, `tuku agents day`) applies the period, prunes the log and the
board, moves the cursor, asks to regenerate `AHORA.md` and `PENDIENTES.md`, and reports
what is wrong in `TAREAS.md`. It emits no cadence: the event ones are opened by `agentic`
when a period is entered, and the calendar ones by `tuku agents cadences`.

**The periods.** A task whose `Detalle` ends with `(período: descanso)` is a period task,
due the day the period starts. The tick applies the latest one due today or before: it
sets `period` in the frontmatter of `AHORA.md`, logs which period and since when, and
closes it. What entering it opens (`al entrar en descanso`) is up to `agentic`. Without a
period task the weekly rhythm of the book rules (`period_starts`: `semana laboral` starts on
Monday); a vault without one keeps yesterday's period. The days nobody opened the vault are
replayed, so the log says when each period began. `plan_switch` writes the period tasks.

**What it reads and writes:** `tuku/agents/TAREAS.md`, `tuku/agents/BITACORA.md`,
`tuku/agents/PIZARRA.md` and `AHORA.md` (its `period`). **By hand:** add or delete a row of
the table, write the line of the log under its day, and set the cursor.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta

from tuku import cadence, report_core, todo_core
from tuku import period as period_mod
from tuku.plan import Change
from tuku.resultado import Resultado

TASKS_FILE = "tuku/agents/TAREAS.md"
LOG_FILE = "tuku/agents/BITACORA.md"
BOARD_FILE = "tuku/agents/PIZARRA.md"
LOG_RETENTION_DAYS = 30
BOARD_RETENTION_DAYS = 14

#: The agents of the team; a task names the one that does it.
LEVELS = ("asistente", "conserje", "reportero", "estratega", "escribiente", "cuñado")
#: Former names, still read in the tables of a vault that was updated.
RENAMED = {"contralor": "reportero", "escriba": "escribiente"}

HEADER = "| Estado | Vence | Agente | Intentos | Skill (opcional) | Detalle (opcional) |"

#: The files as a new vault has them; `template/vanilla/tuku/agents/` holds the same text.
EMPTY_TASKS = f"""\
---
type: Tasks
description: "El trabajo del equipo de agentes: tareas, no pendientes."
---

> [!note] Formato
> Estados: `abierta`, `en curso`, `bloqueada`. Vence: `AAAA-MM-DD HH:MM` \
(sin hora: `day_starts`).

{HEADER}
| ------ | ----- | ------ | -------- | ---------------- | ------------------ |
"""

_LOG_NOTE = (
    "> [!note] Cómo se escribe\n"
    "> Una sección `## AAAA-MM-DD` por día (últimos 30 días). "
    "Entrada: `- (HH:MM) 🛠️ texto telegráfico` (solo emoji del agente)."
)

EMPTY_LOG = f"""\
---
type: "Agent Log"
description: "Qué hizo el equipo de agentes, cuándo, y lo que falló o lo sorprendió."
---

{_LOG_NOTE}

**Último día procesado:** nunca
"""

#: Failed attempts after which a task is blocked and waits for the author.
MAX_ATTEMPTS = 2


def plan_task(period_name: str) -> str:
    """The task that asks for the plan of the period that just began."""
    return f"redactar el plan del período {period_name}"


def decide_task(cadence_name: str) -> str:
    """The task of a cadence whose previous occurrence is still open."""
    return f"decidir qué hacer con el pendiente anterior de {cadence_name}"


# ---------------------------------------------------------------- the tasks table

_CELL = r"(?:[^|\n\\]|\\.)*"
_ROW_6 = re.compile(
    rf"^\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|\s*$"
)
_ROW_5 = re.compile(rf"^\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|({_CELL})\|\s*$")


@dataclass(frozen=True)
class Task:
    """A row of `TAREAS.md`."""

    state: str
    due: str
    level: str
    attempts: int
    detail: str
    skill: str = ""

    @property
    def summary(self) -> str:
        """Compact label combining optional `skill` and `detail`."""
        if self.skill and self.detail:
            return f"{self.skill}: {self.detail}"
        return self.skill or self.detail

    @property
    def period(self) -> str | None:
        """The `(período: X)` field of the detail: a period task, or `None`."""
        return period_mod.field_of(self.detail)

    def due_day(self) -> date | None:
        """The day of `Vence`, or `None` if it has none that can be read."""
        try:
            return date.fromisoformat(self.due.split()[0])
        except IndexError, ValueError:
            return None

    def due_at(self, day_starts: time) -> datetime | None:
        """The instant of `Vence`; a bare date falls due at `day_starts`."""
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", self.due):
            value = f"{self.due} {day_starts:%H:%M}"
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", self.due):
            value = self.due
        else:
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%d %H:%M")
        except ValueError:
            return None

    def line(self, columns: int = 6) -> str:
        detail = self.detail.replace("|", r"\|")
        if columns == 5:
            return f"| {self.state} | {self.due} | {self.level} | {self.attempts} | {detail} |"
        skill = self.skill.replace("|", r"\|")
        return (
            f"| {self.state} | {self.due} | {self.level} | {self.attempts} | "
            f"{skill} | {detail} |"
        )


def _is_separator(line: str) -> bool:
    return bool(line.strip()) and set(line.strip()) <= set("| -:")


def _table_columns(text: str) -> int:
    """Detect whether `TAREAS.md` uses the legacy 5-column header or the 6-column header."""
    for line in text.splitlines():
        if _ROW_6.match(line):
            m6 = _ROW_6.match(line)
            if m6 and m6.group(1).strip() == "Estado":
                return 6
        if _ROW_5.match(line):
            m5 = _ROW_5.match(line)
            if m5 and m5.group(1).strip() == "Estado":
                return 5
    return 6


def _task_of(line: str) -> Task | None:
    if _is_separator(line):
        return None
    if m6 := _ROW_6.match(line):
        state, due, level, attempts, skill, detail = (g.strip() for g in m6.groups())
        if state == "Estado" and detail.startswith("Detalle"):
            return None
        return Task(
            state,
            due,
            RENAMED.get(level, level),
            int(attempts) if attempts.isdigit() else 0,
            detail.replace(r"\|", "|"),
            skill.replace(r"\|", "|"),
        )
    if m5 := _ROW_5.match(line):
        state, due, level, attempts, detail = (g.strip() for g in m5.groups())
        if state == "Estado" and detail.startswith("Detalle"):
            return None
        return Task(
            state,
            due,
            RENAMED.get(level, level),
            int(attempts) if attempts.isdigit() else 0,
            detail.replace(r"\|", "|"),
        )
    return None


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


def _joined(lines: list[str]) -> str:
    return "\n".join(lines) + "\n"


def _same(a: str, b: str) -> bool:
    return todo_core.clave(a) == todo_core.clave(b)


def _declared(period_name: str, periods: tuple[str, ...]) -> str | Resultado:
    """The name of the period as the book writes it, or the rejection."""
    wanted = period_name.strip().lower()
    found = next((p for p in periods if p.lower() == wanted), None)
    if found is not None:
        return found
    if not periods:
        return Resultado.rechazo(
            "el libro de estilo no declara `periods`. Decláralos con "
            "`tuku agents stylebook set-periods VALOR…`."
        )
    return Resultado.rechazo(
        f"«{period_name}» no es un período del libro. "
        f"Usa uno de {', '.join(f'«{p}»' for p in periods)}."
    )


# ---------------------------------------------------------------------- the log

_CURSOR = re.compile(r"^\*\*Último día procesado:\*\*\s*(?P<v>.*?)\s*$")
_DAY = re.compile(r"^## (?P<d>\d{4}-\d{2}-\d{2})\s*$")
_BODY = re.compile(r"^- (?:\[[ xX]\] )?(?:\(\d{2}:\d{2}\) )?(?P<b>.*)$")


@dataclass(frozen=True)
class LogLine:
    """A line of the log."""

    body: str

    def render(self, at: time) -> str:
        return f"- ({at.strftime('%H:%M')}) {self.body}"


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


def plan_log(log: str, *, body: str, now: datetime) -> Change:
    """The change of `tuku agents log`: a line under today.

    Idempotent: a line with the same text already under today is not written again.
    """
    new = add_log_lines(log, now.date(), [LogLine(body)], at=now.time())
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
    de <cadencia>` opens, for the assistant, due today. A `None` text is a file that does not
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
            tasks = _opened(tasks, decide_task(stuck.cadence), today, "asistente")
    return tasks, log


def _opened(tasks: str, detail: str, today: date, level: str = "conserje") -> str:
    """`tasks` with a task due today (the janitor by default), unless the table has it."""
    if any(_same(t.detail, detail) for t in parse_tasks(tasks)):
        return tasks
    lines = tasks.splitlines()
    end = _table_end(lines)
    if end is None:
        return tasks
    row = Task("abierta", today.isoformat(), level, 0, detail).line(_table_columns(tasks))
    return _joined([*lines[:end], row, *lines[end:]])


# ------------------------------------------------------------------------ the tick


def not_started(now: datetime, day_starts: time) -> Resultado | None:
    """The answer of the tick before the day starts, or `None` once it has."""
    if now.time().replace(second=0, microsecond=0) >= day_starts:
        return None
    return Resultado.hecho(
        f"antes de las {day_starts.strftime('%H:%M')} el día no empieza: "
        f"no proceso el {now.date().isoformat()} y no escribo nada."
    )


@dataclass(frozen=True)
class PeriodStep:
    """What the tick decided about the period: the tasks and log after it, the period entered.

    `entered` is `(name, since, before)` when the period changes, else `None`.
    """

    tasks: str
    log: str
    entered: tuple[str, date, str | None] | None
    notes: tuple[str, ...] = ()


def _drop(tasks: str, task: Task) -> str:
    """`tasks` without the first row that matches `task`."""
    lines = tasks.splitlines()
    for i, line in enumerate(lines):
        if _task_of(line) == task:
            del lines[i]
            break
    return _joined(lines)


def _block(tasks: str, task: Task) -> str:
    """`tasks` with the first row that matches `task` set to `bloqueada`."""
    cols = _table_columns(tasks)
    lines = tasks.splitlines()
    for i, line in enumerate(lines):
        if _task_of(line) == task:
            lines[i] = replace(task, state="bloqueada").line(cols)
            break
    return _joined(lines)


def plan_period(
    tasks: str,
    log: str,
    ahora: str,
    *,
    periods: tuple[str, ...],
    starts: Mapping[int, str] | None = None,
    now: datetime,
) -> PeriodStep:
    """The period step of the tick: apply the period tasks due and the rhythm of the book.

    The latest period task due today or before wins (the last row of the table among the
    same day); every other one due is closed as superseded. A task whose period the book no
    longer declares is blocked and logged. Between tasks the rhythm (`starts`) rules
    (`period.changes`); without one, the current period stays as is.
    """
    today = now.date()
    current = period_mod.read(ahora)
    rows = [t for t in parse_tasks(tasks) if t.period is not None and t.state != "bloqueada"]
    notes: list[str] = []
    due: list[Task] = []
    for t in rows:
        day = t.due_day()
        if day is not None and day > today:
            continue
        assert t.period is not None
        if isinstance(rejected := _declared(t.period, periods), Resultado):
            body = (
                f"la tarea «{t.detail}» pide un período que el libro no declara: "
                f"{rejected.mensaje} Corrige `periods` o la tarea."
            )
            log = add_log_lines(log, today, [LogLine(body)], at=now.time())
            tasks = _block(tasks, t)
            notes.append(f"período «{t.period}» no declarado")
            continue
        due.append(t)
    marks: dict[date, str] = {}
    if due:
        ordered = sorted(enumerate(due), key=lambda p: (p[1].due_day() or today, p[0]))
        winner = ordered[-1][1]
        for _, t in ordered:
            name = _declared(t.period or "", periods)
            assert isinstance(name, str)
            marks[t.due_day() or today] = name
            tasks = _drop(tasks, t)
            reason = "aplicada" if t is winner else f"reemplazada por «{winner.period}»"
            log = add_log_lines(
                log,
                today,
                [LogLine(f"tarea cerrada: {t.detail}. {reason}")],
                at=now.time(),
            )
    entered = None
    for name, day in period_mod.changes(
        current, report_core.since(log, current), marks, starts or {}, today
    ):
        before = f" (antes: {current})" if current else ""
        body = f"período: {name} desde {day.isoformat()}{before}"
        log = add_log_lines(log, today, [LogLine(body)], at=now.time())
        notes.append(f"período {name} desde {day.isoformat()}")
        entered = (name, day, current)
        current = name
    return PeriodStep(tasks, log, entered, tuple(notes))


def plan_switch(
    tasks: str,
    *,
    name: str,
    start: date,
    until: date | None,
    then: str | None,
    current: str | None,
    periods: tuple[str, ...],
    starts: Mapping[int, str],
    day_starts: time,
) -> Change | Resultado:
    """The change of `tuku agents period`: the task that starts `name` and the one that ends it.

    `until` is its last day, so the way back starts the day after. Which period that is comes
    from `then`; without it, from the period tasks already written, the rhythm or `current`.
    The tasks they replace, from `start` to the way back, are dropped.
    """
    chosen = _declared(name, periods)
    if isinstance(chosen, Resultado):
        return chosen
    if until is not None and until < start:
        return Resultado.rechazo(f"--until: el {until} es antes de que empiece ({start}).")
    if then is not None and until is None:
        return Resultado.rechazo("--then dice qué período sigue: indica el último con --until.")
    back = until + timedelta(days=1) if until else start
    rows = [
        (day, t)
        for t in parse_tasks(tasks)
        if t.period and t.state != "bloqueada" and (day := t.due_day())
    ]
    new = [(start, chosen)]
    if until is not None:
        if then is not None:
            following = _declared(then, periods)
            if isinstance(following, Resultado):
                return following
        else:
            written = sorted((r for r in rows if r[0] <= back), key=lambda r: r[0])
            before = written[-1][1].period if written else current
            if period_mod.governs(starts, before) or (starts and before == chosen):
                following = starts[period_mod.last_start(starts, back).weekday()]
            elif before is None or before == chosen:
                return Resultado.rechazo(
                    f"no sé qué período sigue a «{chosen}» el {back}: indícalo con --then."
                )
            else:
                following = before
        new.append((back, following))
    dropped = [(day, t) for day, t in rows if start <= day <= back]
    for _, t in dropped:
        tasks = _drop(tasks, t)
    lines = tasks.splitlines()
    end = _table_end(lines)
    if end is None:
        return Resultado.rechazo(f"{TASKS_FILE} no tiene su tabla: revísalo.")
    cols = _table_columns(tasks)
    added = [
        Task(
            "abierta",
            f"{day.isoformat()} {day_starts:%H:%M}",
            "conserje",
            0,
            period_mod.with_field(f"iniciar {p}", p),
        ).line(cols)
        for day, p in new
    ]
    message = "; después, ".join(f"{p} desde el {day.isoformat()}" for day, p in new) + "."
    replaced = [f"{t.period} ({day})" for day, t in dropped if (day, t.period) not in new]
    if replaced:
        message += f" Reemplaza lo que estaba anotado: {', '.join(replaced)}."
    return Change({TASKS_FILE: _joined([*lines[:end], *added, *lines[end:]])}, message)


_LOG_DAY_HEADING = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
_BOARD_DATED_LINE = re.compile(r"^- \((\d{4}-\d{2}-\d{2})(?: \d{2}:\d{2})?(?:,|\))")


def prune_log(log: str, *, today: date, keep_days: int = LOG_RETENTION_DAYS) -> tuple[str, int]:
    """Drops `## AAAA-MM-DD` sections strictly older than `today - keep_days`."""
    cutoff = today - timedelta(days=keep_days)
    lines = log.splitlines()
    out: list[str] = []
    skipping = False
    removed = 0
    for line in lines:
        if m := _LOG_DAY_HEADING.match(line):
            try:
                day = date.fromisoformat(m.group(1))
            except ValueError:
                skipping = False
            else:
                if day < cutoff:
                    skipping = True
                    removed += 1
                    continue
                skipping = False
        if not skipping:
            out.append(line)
    if removed == 0:
        return log, 0
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n", removed


def prune_board(
    board: str, *, today: date, keep_days: int = BOARD_RETENTION_DAYS
) -> tuple[str, list[str]]:
    """Drops `- (AAAA-MM-DD, ...)` entries strictly older than `today - keep_days`."""
    cutoff = today - timedelta(days=keep_days)
    lines = board.splitlines()
    out: list[str] = []
    removed: list[str] = []
    for line in lines:
        if m := _BOARD_DATED_LINE.match(line):
            try:
                day = date.fromisoformat(m.group(1))
            except ValueError:
                pass
            else:
                if day < cutoff:
                    removed.append(line)
                    continue
        out.append(line)
    if not removed:
        return board, []
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n", removed


def normalize_task_hours(tasks: str, *, day_starts: time) -> tuple[str, int]:
    """Ensures every dated row in `TAREAS.md` has `HH:MM` (defaulting to `day_starts`)."""
    cols = _table_columns(tasks)
    lines = tasks.splitlines()
    changed = 0
    for i, line in enumerate(lines):
        t = _task_of(line)
        if t is None:
            continue
        parts = t.due.split()
        if len(parts) == 1 and t.due_day() is not None:
            lines[i] = replace(t, due=f"{parts[0]} {day_starts:%H:%M}").line(cols)
            changed += 1
    if not changed:
        return tasks, 0
    return _joined(lines), changed


def due_rows(tasks: str, *, now: datetime, day_starts: time) -> list[Task]:
    """The open rows whose due instant has arrived, in file order."""
    rows = []
    for task in parse_tasks(tasks):
        due_at = task.due_at(day_starts)
        if task.state == "abierta" and due_at is not None and due_at <= now:
            rows.append(task)
    return rows


def _with_state(tasks: str, rows: list[Task], state: str) -> tuple[str, int]:
    """Rewrite the selected rows to `state`, preserving every other line."""
    cols = _table_columns(tasks)
    pending = list(rows)
    lines = tasks.splitlines()
    changed = 0
    for i, line in enumerate(lines):
        task = _task_of(line)
        if task is None or task not in pending:
            continue
        pending.remove(task)
        lines[i] = replace(task, state=state).line(cols)
        changed += 1
    if not changed:
        return tasks, 0
    return _joined(lines), changed


def claim(tasks: str, *, level: str, now: datetime, day_starts: time) -> tuple[str, int]:
    """Mark the agent's due rows as `en curso` and return the new text and count."""
    due = due_rows(tasks, now=now, day_starts=day_starts)
    rows = [task for task in due if task.level == level]
    return _with_state(tasks, rows, "en curso")


def release(tasks: str, *, level: str) -> tuple[str, int]:
    """Return the agent's rows `en curso` to `abierta`."""
    rows = [
        task for task in parse_tasks(tasks) if task.level == level and task.state == "en curso"
    ]
    return _with_state(tasks, rows, "abierta")


def diagnose_tasks(
    tasks: str,
    *,
    now: datetime,
    day_starts: time,
    periods: tuple[str, ...] = (),
    rhythm: bool = False,
) -> list[str]:
    """Deterministic checks over `TAREAS.md` for the CONSERJE.

    With `rhythm` the weekly rhythm rules today: the next period needs no task.
    """
    rows = parse_tasks(tasks)
    findings: list[str] = []
    has_future_period = False
    today = now.date()
    for t in rows:
        if t.level not in LEVELS:
            findings.append(f"sin agente válido («{t.level}»): {t.summary}")
        due_day = t.due_day()
        due_at = t.due_at(day_starts)
        if (
            t.period is not None
            and t.state != "bloqueada"
            and due_day is not None
            and due_day > today
        ):
            has_future_period = True
        if t.state == "bloqueada" or t.attempts >= MAX_ATTEMPTS:
            findings.append(
                f"bloqueada ({t.attempts} intentos, agente: {t.level}): {t.summary}"
            )
        elif t.state == "abierta" and due_at is not None and due_at <= now:
            findings.append(
                f"vencida desde {t.due} ({t.state}, agente: {t.level}): {t.summary}"
            )
    if periods and not has_future_period and not rhythm:
        findings.append("falta tarea futura de próximo período `(período: ...)` en TAREAS.md")
    return findings


def plan_day(
    ahora: str,
    tasks: str,
    log: str,
    *,
    day_starts: time,
    now: datetime,
    periods: tuple[str, ...] = (),
    starts: Mapping[int, str] | None = None,
    board: str | None = None,
) -> Change | Resultado:
    """The change of `tuku agents day`: period, retention prunes, cursor, views and diagnostics.

    Before `day_starts` the day has not begun and nothing is written. Otherwise it applies
    any period task due today or earlier (removing the task from `TAREAS.md`), prunes
    `BITACORA.md` (>30 days) and `PIZARRA.md` (>14 days), updates the `cursor`, requests
    regeneration of `AHORA.md` and `PENDIENTES.md`, and appends a deterministic `TAREAS.md`
    diagnostic for the CONSERJE when needed. The second run of a day writes nothing.
    """
    if early := not_started(now, day_starts):
        return early
    today = now.date()
    cursor = log_cursor(log)
    step = plan_period(tasks, log, ahora, periods=periods, starts=starts, now=now)
    normalized_tasks, _ = normalize_task_hours(step.tasks, day_starts=day_starts)
    files: dict[str, str] = {}
    if step.entered is not None:
        files["AHORA.md"] = period_mod.with_period(ahora, step.entered[0])
    new_log = step.log
    notes = list(step.notes)
    if board is not None:
        new_board, dropped = prune_board(board, today=today)
        if dropped:
            files[BOARD_FILE] = new_board
            new_log = add_log_lines(
                new_log,
                today,
                [LogLine(f"borré de la pizarra (>14 días): {item}") for item in dropped],
                at=now.time(),
            )
            notes.append(f"pizarra podada ({len(dropped)} aviso(s) >14 días)")
    new_log, pruned_days = prune_log(new_log, today=today)
    if pruned_days:
        notes.append(f"bitácora podada ({pruned_days} día(s) >30 días)")
    if cursor is None or cursor < today:
        new_log = with_log_cursor(new_log, today)
        notes.append(f"día {today.isoformat()} procesado")
    files |= {TASKS_FILE: normalized_tasks, LOG_FILE: new_log}
    summary = (
        ". ".join(notes) + "." if notes else f"el día {today.isoformat()} ya estaba al día."
    )
    in_course = step.entered[0] if step.entered else period_mod.read(ahora)
    findings = diagnose_tasks(
        normalized_tasks,
        now=now,
        day_starts=day_starts,
        periods=periods,
        rhythm=period_mod.governs(starts or {}, in_course),
    )
    if findings:
        diag = "\n".join(["Diagnóstico de TAREAS.md:", *(f"- {f}" for f in findings)])
        message = f"{summary}\n\n{diag}"
    else:
        message = summary
    return Change(
        files,
        message,
        regenerate=("AHORA.md", "PENDIENTES.md"),
    )
