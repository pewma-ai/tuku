"""When the periodic work of the agents is next due, as text: `CADENCIAS_AGENTES.md`.

Pure functions: they read no disk and no clock. A cadence is a `###` under the heading of
its agent, and its `Texto` names the skill. `close` takes a done task out of `TAREAS.md`
and writes its next row; `missing` writes the rows that no task has yet.

Grammar of `Cuándo` for the agents. What goes in parentheses is a comment, and without
hours the task is due when the day starts:

| Form | Example |
| --- | --- |
| `cada día` | `cada día a las 07:00, 13:00 y 23:30` |
| `cada N días` | `cada 2 días a las 12:00` |
| `cada DÍA` | `cada viernes temprano` |
| `los días D y D de cada mes` | `los días 1 y 15 de cada mes` |
| `cada día, cada hora entre las H y las H` | `… entre las 08:00 y las 20:00` |

and the monthly forms of `cadence`. An event (`al abrir cada período`) has no next date:
the round opens it the day it happens. **By hand:** add the row with its next `Vence`.
"""

from __future__ import annotations

import calendar
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from tuku import cadence
from tuku.agentic_core import LEVELS, Task, _table_columns, _table_end, _task_of, parse_tasks

_HOUR = r"\d{1,2}:\d{2}"
_HOURS = re.compile(
    rf"^(?P<days>.+?),? a las (?P<hours>{_HOUR}(?:(?:, | y | y las ){_HOUR})*)$"
)
_HOURLY = re.compile(rf"^cada día, cada hora entre las (?P<a>{_HOUR}) y las (?P<b>{_HOUR})$")
_EVERY_N = re.compile(r"^cada (?P<n>\d+) días$")
_MONTH_DAYS = re.compile(r"^los días (?P<d>\d{1,2}(?:(?:, | y )\d{1,2})*) de cada mes$")
_SKILL = re.compile(r"`([^`]+)`")
#: Far enough to find a day of a cadence that falls once a year.
_HORIZON = 366


@dataclass(frozen=True)
class AgentCadence:
    level: str
    name: str
    when: str
    skill: str

    @property
    def is_event(self) -> bool:
        return self.when.strip().lower().startswith("al ")


def parse(text: str) -> list[AgentCadence]:
    """The cadences that name an agent and a skill, in the order of the file."""
    found: list[AgentCadence] = []
    level = name = when = ""
    for line in text.splitlines():
        if line.startswith("## "):
            level = next((a for a in LEVELS if a in line.lower()), "")
            name = when = ""
        elif line.startswith("### "):
            name, when = line.removeprefix("### ").strip(), ""
        elif line.startswith("**Cuándo:**"):
            when = line.removeprefix("**Cuándo:**").strip()
        elif line.startswith("**Texto:**") and level and name and (m := _SKILL.search(line)):
            found.append(AgentCadence(level, name, when, m[1]))
    return found


def _time(text: str) -> time | None:
    try:
        return datetime.strptime(text, "%H:%M").time()
    except ValueError:
        return None


def _falls_on(days: str, today: date) -> Callable[[date], bool] | None:
    """Whether a day belongs to `days`, or `None` if the text is not understood."""
    if days == "cada día":
        return lambda _: True
    if m := _EVERY_N.match(days):
        step = int(m["n"])
        return (lambda d: (d - today).days >= step) if step else None
    if m := _MONTH_DAYS.match(days):
        wanted = [int(n) for n in re.findall(r"\d+", m["d"])]
        if not all(1 <= n <= 31 for n in wanted):
            return None
        return lambda d: (
            d.day in {min(n, calendar.monthrange(d.year, d.month)[1]) for n in wanted}
        )
    schedule = cadence.parse_when(days)
    if not isinstance(schedule, cadence.Schedule) or schedule.kind == "window":
        return None
    return lambda d: bool(schedule.occurrences(d, d))


def next_at(when: str, *, now: datetime, day_starts: time) -> datetime | None:
    """The first instant after `now` that `when` names, or `None` if it names none."""
    text = re.sub(r"\([^)]*\)", "", when).lower().replace("temprano", "")
    text = " ".join(text.split()).strip(" .,")
    hours: list[time | None] = [day_starts]
    if m := _HOURLY.match(text):
        text, first, last = "cada día", _time(m["a"]), _time(m["b"])
        if first is None or last is None:
            return None
        hours = [first.replace(hour=h) for h in range(first.hour, last.hour + 1)]
    elif m := _HOURS.match(text):
        text, hours = m["days"], [_time(h) for h in re.findall(_HOUR, m["hours"])]
    falls_on = _falls_on(text, now.date())
    known = sorted(h for h in hours if h is not None)
    if falls_on is None or len(known) != len(hours):
        return None
    for n in range(_HORIZON + 1):
        day = now.date() + timedelta(days=n)
        if falls_on(day):
            for hour in known:
                if (at := datetime.combine(day, hour)) > now:
                    return at
    return None


def _add_row(tasks: str, task: Task) -> str:
    lines = tasks.splitlines()
    if (end := _table_end(lines)) is None:
        return tasks
    lines.insert(end, task.line(_table_columns(tasks)))
    return "\n".join(lines) + "\n"


def _row(entry: AgentCadence, at: datetime) -> Task:
    return Task("abierta", f"{at:%Y-%m-%d %H:%M}", entry.level, 0, "", f"`{entry.skill}`")


def _scheduled(tasks: str, entry: AgentCadence) -> bool:
    return any(
        t.level == entry.level and t.skill.strip("`") == entry.skill and t.state != "bloqueada"
        for t in parse_tasks(tasks)
    )


def close(
    tasks: str, cadences: str, task: Task, *, now: datetime, day_starts: time
) -> tuple[str, datetime | None]:
    """`tasks` without `task`, and with its next row if it is periodic; and when that is.

    The older rows of the same skill that were also due go with it: one run serves them
    all. A row that somebody already wrote for later is kept, and no other is added.
    """

    def done(row: Task | None) -> bool:
        if row is None or (row.level, row.skill, row.detail) != (
            task.level,
            task.skill,
            task.detail,
        ):
            return False
        at = row.due_at(day_starts)
        late = bool(task.skill) and row.state == "abierta" and at is not None and at <= now
        return row.due == task.due or late

    kept = [line for line in tasks.splitlines() if not done(_task_of(line))]
    tasks = "\n".join(kept) + "\n"
    skill = task.skill.strip("`")
    for entry in parse(cadences):
        if (entry.level, entry.skill) != (task.level, skill) or _scheduled(tasks, entry):
            continue
        if at := next_at(entry.when, now=now, day_starts=day_starts):
            return _add_row(tasks, _row(entry, at)), at
    return tasks, None


def missing(
    tasks: str, cadences: str, *, now: datetime, day_starts: time
) -> tuple[str, list[AgentCadence], list[AgentCadence]]:
    """`tasks` with the rows no cadence had; which got one, and which nobody can date."""
    added: list[AgentCadence] = []
    unknown: list[AgentCadence] = []
    for entry in parse(cadences):
        if entry.is_event or _scheduled(tasks, entry):
            continue
        if at := next_at(entry.when, now=now, day_starts=day_starts):
            tasks = _add_row(tasks, _row(entry, at))
            added.append(entry)
        else:
            unknown.append(entry)
    return tasks, added, unknown
