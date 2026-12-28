"""The core of `plan`: the plan of a period as text.

Pure functions from text to text: they read no disk and no clock. `report` holds the
planner and the use case that read the vault.

The plan opens the file of the period,
`reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md` (the dates
are the day the period starts and the day it ends), with `type: Report`, `description`,
`period`, `from` and `to` in its frontmatter and the `Plan` chapter (`tuku agents plan`,
written when the period starts). The
rest of the report is written by hand, with judgment, by the REPORTERO, after
`template_reporte.md`.

**Where a period starts and ends** is read from the log of the assistant: the tick writes
`período: X desde FECHA (antes: Y)` when it applies a period task, and a period ends the day
before the next one starts (`spans`). Nothing here reads git.

**Idempotent.** Writing the plan again keeps every chapter as it is, so what the agent wrote
stays. `Por redactar.` is the visible marker of a
chapter or section that still waits for the agent.

**What it reads and writes:** only the text it is given. **By hand:** write the chapters
under their `##` heading and replace each `Por redactar.` with the text.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from tuku import capitulos, link, todo_core
from tuku.resultado import Resultado
from tuku.todo_core import Fila

REPORT_DIR = "reportes"
#: The folder of the plan and report of each period.
PERIOD_DIR = f"{REPORT_DIR}/periodos"

PLAN = "Plan"

#: The chapters the tool writes, in order; any other chapter of the file follows, untouched.
CHAPTERS = (PLAN,)

#: The chapters rebuilt every time: none, what the plan wrote stays.
DERIVED: tuple[str, ...] = ()

#: What waits for the agent.
TO_WRITE = "Por redactar."

_LOG_BODY = re.compile(r"^- (?:\[[ xX]\] )?(?:\(\d{2}:\d{2}\) )?(?P<b>.*)$")

_SPAN = re.compile(
    r"^- (?:\[[ xX]\] )?(?:\(\d{2}:\d{2}\) )?período: (?P<n>.+?) "
    r"desde (?P<d>\d{4}-\d{2}-\d{2})(?: \(antes: (?P<b>.+)\))?$"
)


# ------------------------------------------------------------------- where a period lies


@dataclass(frozen=True)
class Span:
    """A period as the log tells it; `end` is `None` while it is still in course."""

    name: str
    start: date
    end: date | None
    before: str | None = None


def spans(log: str) -> list[Span]:
    """The periods the log has applied, oldest first. A period ends the day before the next.

    Two lines with the same period and day are one. A log without `período: …` lines gives `[]`.
    """
    found: dict[tuple[str, date], str | None] = {}
    for line in log.splitlines():
        if m := _SPAN.match(line):
            try:
                day = date.fromisoformat(m["d"])
            except ValueError:
                continue
            found.setdefault((m["n"].strip(), day), m["b"])
    ordered = sorted(found.items(), key=lambda kv: kv[0][1])
    return [
        Span(
            name,
            start,
            ordered[i + 1][0][1] - timedelta(days=1) if i + 1 < len(ordered) else None,
            before,
        )
        for i, ((name, start), before) in enumerate(ordered)
    ]


def since(log: str, name: str | None) -> date | None:
    """When the period in course, `name`, began; `None` if the log ends in another."""
    found = spans(log)
    return found[-1].start if found and found[-1].name == name else None


def declared(name: str, periods: tuple[str, ...]) -> str | Resultado:
    """`name` as `periods` writes it; any name is valid if the book declares none."""
    wanted = name.strip().lower()
    if not periods:
        return name.strip()
    found = next((p for p in periods if p.lower() == wanted), None)
    if found is not None:
        return found
    return Resultado.rechazo(
        f"«{name}» no es un período del libro. "
        f"Usa uno de {', '.join(f'«{p}»' for p in periods)}."
    )


def plan_span(
    log: str,
    current: str | None,
    *,
    name: str | None,
    today: date,
    periods: tuple[str, ...] = (),
) -> tuple[str, date, date | None] | Resultado:
    """The period to plan as `(name, start, end)`; `end` is `None` while it is unknown.

    Without `name`, the period in course (`AHORA.md`), from the day the log says or today.
    With it, the last time the log applied that period, or today if it never did.
    """
    if name is None and current is None:
        return Resultado.rechazo(
            "el vault no tiene `period` en `AHORA.md`: no sé qué período planear. "
            "Indícalo con `--period VALOR`."
        )
    wanted = name if name is not None else current
    assert wanted is not None
    chosen = declared(wanted, periods)
    if isinstance(chosen, Resultado):
        return chosen
    same = [s for s in spans(log) if s.name.lower() == chosen.lower()]
    if not same:
        return chosen, today, None
    last = max(same, key=lambda s: s.start)
    return last.name, last.start, last.end


def report_path(start: date, end: date, period_name: str) -> str:
    """`reportes/periodos/2026-12-17_2026-12-22_turno.md`: the report from `start` to `end`."""
    return (
        f"{PERIOD_DIR}/{start.isoformat()}_{end.isoformat()}_{todo_core.slug(period_name)}.md"
    )


# ------------------------------------------------------------------ pendings as lines


def _scope_link(scope: str | None, target: str, rutas: Mapping[str, str]) -> str:
    if scope is None:
        return "Sin ámbito"
    return link.enlace_ambito(scope, target, rutas) if scope in rutas else scope


def row_line(
    row: Fila, target: str, rutas: Mapping[str, str] | None = None, *, scope: bool = False
) -> str:
    """A pending of `PENDIENTES.md` as a list item, its links seen from `target`.

    With `scope` it names the scope after the deadline.
    """
    when = f"vence {row.vence}" if row.vence else row.horizonte
    if scope and row.ambito:
        when += f"; {_scope_link(row.ambito, target, rutas or {})}"
    return f"- {link.rebasar(row.cuerpo, 'PENDIENTES.md', target)} ({when})"


# ---------------------------------------------------------------------- the plan


def plan_chapter(
    *,
    late: Sequence[str],
) -> list[str]:
    """The body of `Plan`: the late list and `Por redactar.` where judgment is due."""

    def listed(title: str, lines: Sequence[str]) -> list[str]:
        return [f"### {title}", "", *(lines or ["Ninguno."]), ""]

    def to_write(title: str) -> list[str]:
        return [f"### {title}", "", TO_WRITE, ""]

    body = [
        *to_write("Intención del período"),
        *listed("Atrasado del período anterior", late),
        *to_write("Lo que no entra"),
        *to_write("Señales a vigilar"),
    ]
    return body[:-1]


# ------------------------------------------------------------------ the file itself


def clean(lines: Sequence[str]) -> list[str]:
    """`lines` without the blank lines at both ends."""
    out = list(lines)
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def front_of(text: str) -> tuple[list[str], list[str]]:
    """The lines between the `---` of the frontmatter and the lines after it."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return [], lines
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return [], lines
    return lines[1:end], lines[end + 1 :]


def _merge_front(old: list[str], known: Mapping[str, str]) -> list[str]:
    """The frontmatter: the keys in `known` set, every other key of `old` kept in its place."""
    out: list[str] = []
    seen: set[str] = set()
    for line in old:
        key = line.split(":", 1)[0].strip() if ":" in line else ""
        if key in known:
            out.append(f"{key}: {known[key]}")
            seen.add(key)
        else:
            out.append(line)
    out += [f"{k}: {v}" for k, v in known.items() if k not in seen]
    return out


def build_with(
    old: str | None,
    *,
    known: Mapping[str, str],
    title: str,
    fresh: Mapping[str, Sequence[str]],
    chapters: Sequence[str],
    derived: Sequence[str],
) -> str:
    """The text of a report file: `old` with `fresh` applied, under the frontmatter `known`.

    A derived chapter in `fresh` replaces the one in `old`; any other chapter of `fresh` is
    written only if `old` lacks it, so what the agent wrote stays. Chapters come in the order
    of `chapters`; the ones `old` has and the report does not know follow, untouched.
    """
    front_old, rest = front_of(old or "")
    first = next((i for i, x in enumerate(rest) if x.startswith("## ")), len(rest))
    extra = [x for x in rest[:first] if x.strip() and not x.startswith("# ")]
    kept = {c.nombre: clean(c.cuerpo) for c in capitulos.separar("\n".join(rest))}
    lines = ["---", *_merge_front(front_old, known), "---", "", f"# {title}", ""]
    if extra:
        lines += [*extra, ""]
    for chapter in chapters:
        if chapter in fresh and (chapter in derived or chapter not in kept):
            body = clean(fresh[chapter])
        elif chapter in kept:
            body = kept[chapter]
        else:
            continue
        lines += [f"## {chapter}", "", *body, ""]
    for chapter, body in kept.items():
        if chapter not in chapters:
            lines += [f"## {chapter}", "", *body, ""]
    return "\n".join(lines).rstrip("\n") + "\n"


def _parse_inline_list(raw: str) -> list[str] | None:
    """Parse a single-line YAML flow list like `["a", "b"]`, or `None` if not one."""
    stripped = raw.strip()
    if not (stripped.startswith("[") and stripped.endswith("]")):
        return None
    inner = stripped[1:-1].strip()
    if not inner:
        return []
    return [item.strip().strip("\"'") for item in inner.split(",") if item.strip().strip("\"'")]


def _updated_authors_value(front_old: list[str], agent: str | None) -> str | None:
    """Return the updated inline `x-tuku-authors` value if `agent:<agent>` is missing."""
    if not agent:
        return None
    author = f"agent:{agent}"
    for line in front_old:
        key, sep, rest = line.partition(":")
        if not sep or key.strip() != "x-tuku-authors":
            continue
        items = _parse_inline_list(rest)
        if items is None or author in items:
            return None
        return "[" + ", ".join(f'"{item}"' for item in (*items, author)) + "]"
    return None


def build(
    old: str | None,
    *,
    name: str,
    start: date,
    end: date | None,
    description: str,
    title: str,
    fresh: Mapping[str, Sequence[str]],
    agent: str | None = None,
    generated_at: date | None = None,
) -> str:
    """The text of the report of a period: `old` with `fresh` applied (`build_with`).

    When creating a new file (`old is None`) and `generated_at` is provided, writes
    `generated` (with `agent:<agent>` or `tuku`) and `x-tuku-authors` when `agent` is
    set. When updating an existing file (`old is not None`), `generated` is never
    touched or invented; if a new chapter is written and `x-tuku-authors` already
    exists as an inline list without `agent:<agent>`, it is appended without duplicates.
    """
    known: dict[str, str] = {
        "type": "Report",
        "description": f'"{description}"',
        "period": name if re.fullmatch(r"[\wáéíóúüñÁÉÍÓÚÜÑ ]+", name) else f'"{name}"',
        "from": start.isoformat(),
        **({"to": end.isoformat()} if end is not None else {}),
    }
    if old is None:
        if generated_at is not None:
            by = f"agent:{agent}" if agent else "tuku"
            known["generated"] = f'{{ by: "{by}", at: {generated_at.isoformat()} }}'
            if agent:
                known["x-tuku-authors"] = f'["agent:{agent}"]'
    else:
        front_old, rest = front_of(old)
        kept = {c.nombre for c in capitulos.separar("\n".join(rest))}
        wrote_chapter = any(c in fresh and (c in DERIVED or c not in kept) for c in CHAPTERS)
        if wrote_chapter and (updated := _updated_authors_value(front_old, agent)) is not None:
            known["x-tuku-authors"] = updated
    return build_with(
        old,
        known=known,
        title=title,
        fresh=fresh,
        chapters=CHAPTERS,
        derived=DERIVED,
    )


def pending_chapters(text: str) -> list[str]:
    """The chapters of `text` that still hold `Por redactar.`, in the order of the file."""
    return [c.nombre for c in capitulos.separar(text) if any(TO_WRITE in x for x in c.cuerpo)]


def title_of(name: str, start: date, end: date | None) -> str:
    """The `# Título` of the file: `Período vacaciones, del 2026-10-10 al 2026-10-22`."""
    span = (
        f"del {start.isoformat()} al {end.isoformat()}"
        if end is not None
        else f"desde {start.isoformat()}"
    )
    return f"Período {name}, {span}"


def description_of(name: str, start: date, end: date | None) -> str:
    """The `description` of the frontmatter."""
    span = (
        f"del {start.isoformat()} al {end.isoformat()}"
        if end is not None
        else f"desde {start.isoformat()}"
    )
    return f"Plan del período {name}, {span}."


# --------------------------------------------------------------------- the reviews


def review_plan_text(name: str, start: date) -> str:
    """The pending the author gets once the plan is written."""
    return f"revisar el plan del período {name} (desde {start.isoformat()})"


def logged_open(log: str | None, text: str) -> bool:
    """Whether the log already says it opened the pending `text` (it may be closed by now)."""
    prefix = f"abrí el pendiente «{text}»"
    return log is not None and any(
        (m := _LOG_BODY.match(x)) is not None and m["b"].startswith(prefix)
        for x in log.splitlines()
    )
