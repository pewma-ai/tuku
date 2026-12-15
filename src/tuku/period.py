"""The period in course: the `period` of `AHORA.md` and the `período` field of a task.

Pure text to text, no disk and no clock (`devel/borradores/asistente.md`, «Períodos»).
The vocabulary is declared by the style book in `Valores` (`periods`); the rhythm is
prose in its chapter `Capacidad y restricciones`. Nothing here decides a period: it only
reads and writes the two places where one is written.

- **`AHORA.md`** carries `period: descanso` in its frontmatter. `without_period` and
  `with_period` read and set it; every other key of the frontmatter is left alone, and
  archiving never drops it (`archive.without_cycle` only drops `cycle`, `from`, `to`).
- **A period task** is a row of `asistente/TAREAS.md` whose `Detalle` ends with the field
  `(período: descanso)`. The task is due the day the period starts. The field is plain
  text in the table, so it can be written or fixed with an editor.

**What it reads and writes:** only the text it is given. **By hand:** write
`period: NOMBRE` between the `---` of `AHORA.md`, and end the `Detalle` of a task with
`(período: NOMBRE)`.
"""

from __future__ import annotations

import json
import re

FIELD = "period"

_PLAIN = re.compile(r"[\wáéíóúüñÁÉÍÓÚÜÑ][\wáéíóúüñÁÉÍÓÚÜÑ ]*")
_LINE = re.compile(rf"^{FIELD}:\s*(?P<v>.*?)\s*$")
_TASK_FIELD = re.compile(r"\s*\(período:\s*(?P<p>[^()]*?)\s*\)\s*$")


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
