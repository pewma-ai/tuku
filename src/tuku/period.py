"""The period in course: the `period` of `AHORA.md` and the `período` field of a task.

Pure text to text, no disk and no clock.
The vocabulary is declared by the style book in `Valores` (`periods`), and so is the weekly
rhythm, if there is one (`period_starts`: the weekday each period starts). `changes` says
which periods began; the rest reads and writes the two places where one is written.

- **`AHORA.md`** carries `period: descanso` in its frontmatter. `without_period` and
  `with_period` read and set it; every other key of the frontmatter is left alone, and
  archiving never drops it (`archive.without_cycle` only drops `cycle`, `from`, `to`).
- **A period task** is a row of `tuku/agents/TAREAS.md` whose `Detalle` ends with the field
  `(período: descanso)`. The task is due the day the period starts. The field is plain
  text in the table, so it can be written or fixed with an editor. It beats the rhythm:
  a period out of it (vacations) lasts until another task ends it, and one of the rhythm
  until its next weekday.

**What it reads and writes:** only the text it is given. **By hand:** write
`period: NOMBRE` between the `---` of `AHORA.md`, and end the `Detalle` of a task with
`(período: NOMBRE)`.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Mapping
from datetime import date, timedelta

FIELD = "period"

_PLAIN = re.compile(r"[\wáéíóúüñÁÉÍÓÚÜÑ][\wáéíóúüñÁÉÍÓÚÜÑ ]*")
_LINE = re.compile(rf"^{FIELD}:\s*(?P<v>.*?)\s*$")
_TASK_FIELD = re.compile(r"\s*\(período:\s*(?P<p>[^()]*?)\s*\)\s*$")


WEEKDAYS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")

#: How far back a rhythm is replayed when nobody opened the vault: what the log keeps.
MAX_REPLAY = timedelta(days=30)


def weekday_of(text: str) -> int | None:
    """`sábado` or `sabado` as 5, or `None` if it is not a weekday."""

    def bare(s: str) -> str:
        return (
            unicodedata.normalize("NFD", s.strip().lower()).encode("ascii", "ignore").decode()
        )

    return next((i for i, day in enumerate(WEEKDAYS) if bare(day) == bare(text)), None)


def governs(starts: Mapping[int, str], current: str | None) -> bool:
    """Whether the weekly rhythm rules `current`: it has none yet, or one of the rhythm."""
    return bool(starts) and (current is None or current in starts.values())


def last_start(starts: Mapping[int, str], day: date) -> date:
    """The latest day up to `day` in which the rhythm starts a period."""
    return max(day - timedelta(days=(day.weekday() - w) % 7) for w in starts)


def next_start(starts: Mapping[int, str], day: date) -> date:
    """The first day after `day` in which the rhythm starts a period."""
    return min(day + timedelta(days=(w - day.weekday() - 1) % 7 + 1) for w in starts)


def changes(
    current: str | None,
    since: date | None,
    marks: Mapping[date, str],
    starts: Mapping[int, str],
    today: date,
) -> list[tuple[str, date]]:
    """The periods that began up to `today` and are not applied yet, as `(name, day)`.

    `since` is when `current` began, if it is known; `marks` are the period tasks due. Every
    day is walked, so a week without opening the vault leaves no hole in the log.
    """
    first = list(marks)
    if governs(starts, current):
        begin = since + timedelta(days=1) if since else last_start(starts, today)
        first.append(max(begin, today - MAX_REPLAY))
    if not first:
        return []
    found: list[tuple[str, date]] = []
    day = min(first)
    while day <= today:
        name = marks.get(day)
        if name is None and governs(starts, current):
            name = starts.get(day.weekday())
        if name is not None and name != current:
            found.append((name, day))
            current = name
        day += timedelta(days=1)
    return found


def quote(name: str) -> str:
    """`name` as a YAML scalar: plain if it is words and spaces, else double-quoted."""
    return (
        name
        if _PLAIN.fullmatch(name) and name == name.strip()
        else json.dumps(name, ensure_ascii=False)
    )


def flow_list(names: list[str]) -> str:
    """`[turno, descanso]`: a YAML flow list of the names, quoted where needed."""
    return "[" + ", ".join(quote(n) for n in names) + "]"


def _frontmatter_end(lines: list[str]) -> int | None:
    """Index of the closing `---`, or `None` if the text has no frontmatter."""
    if not lines or lines[0].strip() != "---":
        return None
    return next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)


def read(ahora: str) -> str | None:
    """The `period` of the frontmatter of `AHORA.md`, or `None` if it has none."""
    lines = ahora.splitlines()
    end = _frontmatter_end(lines)
    if end is None:
        return None
    for line in lines[1:end]:
        if m := _LINE.match(line):
            value = m["v"].strip().strip("\"'").strip()
            return value or None
    return None


def with_period(ahora: str, name: str) -> str:
    """`ahora` with `period: NAME` in its frontmatter: replaced if there, else added last.

    Without frontmatter one is created. The rest of the text is untouched.
    """
    lines = ahora.splitlines()
    new = f"{FIELD}: {quote(name)}"
    end = _frontmatter_end(lines)
    if end is None:
        return "\n".join(["---", new, "---", *lines]) + "\n"
    for i in range(1, end):
        if _LINE.match(lines[i]):
            lines[i] = new
            break
    else:
        lines.insert(end, new)
    return "\n".join(lines) + "\n"


def field_of(detail: str) -> str | None:
    """The `período` field at the end of the `Detalle` of a task, or `None`."""
    m = _TASK_FIELD.search(detail)
    return (m["p"] or None) if m else None


def text_of(detail: str) -> str:
    """The `Detalle` without its `período` field."""
    return _TASK_FIELD.sub("", detail)


def with_field(detail: str, name: str) -> str:
    """`detail` ending in `(período: NAME)`, replacing the field it had."""
    return f"{text_of(detail).rstrip()} (período: {name})"
