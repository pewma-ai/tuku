"""The core of `report`: the report of a period and its plan, as text.

Pure functions from text to text: they read no disk and no clock. `report` holds the
planners and the use cases that read the vault (`devel/borradores/asistente.md`, «El reporte
del período»).

A report is one file per period, `reportes/AAAA-MM-DD-<período>.md` (the date is the day the
period starts), with `type: Report`, `description`, `period`, `from` and `to` in its
frontmatter and these chapters, in this order:

| Chapter | Who writes it |
| --- | --- |
| `TL;DR`, `Intenciones`, `Emergentes` | the agent: they ask for judgment (`Por redactar.`) |
| `Plan` | the plan of the period (`tuku assistant plan`), written when the period starts |
| `Desglose por ámbito`, `Wins y Señales` | `tuku assistant report`, from records and pendings |

**Where a period starts and ends** is read from the log of the assistant: the tick writes
`período: X desde FECHA (antes: Y)` when it applies a period task, and a period ends the day
before the next one starts (`spans`). Nothing here reads git.

**Idempotent.** Writing a report again rebuilds the derived chapters and keeps every other
chapter as it is, so what the agent wrote stays. `Por redactar.` is the visible marker of a
chapter or section that still waits for the agent.

**What it reads and writes:** only the text it is given. **By hand:** write the chapters
under their `##` heading and replace each `Por redactar.` with the text.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta

from tuku import capitulos, link, todo_core
from tuku.resultado import Resultado
from tuku.todo_core import Fila, Marca

REPORT_DIR = "reportes"

TLDR = "TL;DR"
PLAN = "Plan"
INTENTIONS = "Intenciones"
BREAKDOWN = "Desglose por ámbito"
EMERGENT = "Emergentes"
WINS = "Wins y Señales"

#: The chapters of a report, in order.
CHAPTERS = (TLDR, PLAN, INTENTIONS, BREAKDOWN, EMERGENT, WINS)

#: The chapters rebuilt every time: they depend only on the records and the pendings.
DERIVED = (BREAKDOWN, WINS)

#: What waits for the agent.
TO_WRITE = "Por redactar."

SIGNAL = "**Señal:**"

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


@dataclass(frozen=True)
class Range:
    """What a report covers: the period `name`, from `start` to `end` both included."""

    name: str
    start: date
    end: date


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


def _day(value: str, flag: str) -> date | Resultado:
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return Resultado.rechazo(
            f"`{flag} {value}` no es una fecha: escríbela como `{flag} AAAA-MM-DD`."
        )


def report_range(
    log: str,
    current: str | None,
    *,
    start: str | None,
    end: str | None,
    name: str | None,
    today: date,
    periods: tuple[str, ...] = (),
) -> Range | Resultado:
    """The range of `tuku assistant report`, or the rejection with how to fix it.

    Without `start` and `end`: the last closed period of the log (of the period `name`, if
    given). With them: that range, named `name`, or else the period the log says was in
    course on `start`, or else the period of `AHORA.md`. A lone `end` is rejected; a lone
    `start` runs to today.
    """
    if name is not None:
        chosen = declared(name, periods)
        if isinstance(chosen, Resultado):
            return chosen
        name = chosen
    if start is None and end is None:
        closed = [s for s in spans(log) if s.end is not None]
        if name is not None:
            closed = [s for s in closed if s.name.lower() == name.lower()]
        if not closed:
            if current is None and not spans(log) and name is None:
                return Resultado.rechazo(
                    "el vault no tiene `period` en `AHORA.md` ni un rango: no sé qué reportar. "
                    "Pasa el rango, `tuku assistant report --from AAAA-MM-DD --to AAAA-MM-DD "
                    "--period VALOR`, o deja que una tarea de período marque el primero."
                )
            of = f" de «{name}»" if name else ""
            return Resultado.rechazo(
                f"la bitácora del asistente no registra un período cerrado{of}: un período se "
                "cierra cuando empieza el siguiente. Pasa el rango, "
                "`tuku assistant report --from AAAA-MM-DD --to AAAA-MM-DD`."
            )
        last = max(closed, key=lambda s: s.start)
        assert last.end is not None
        return Range(last.name, last.start, last.end)
    if start is None:
        return Resultado.rechazo(
            "`--to` va con `--from`: indica desde cuándo, `--from AAAA-MM-DD --to AAAA-MM-DD`."
        )
    first = _day(start, "--from")
    if isinstance(first, Resultado):
        return first
    last_day = _day(end, "--to") if end is not None else today
    if isinstance(last_day, Resultado):
        return last_day
    if last_day < first:
        return Resultado.rechazo(
            f"el rango termina antes de empezar ({first.isoformat()} a "
            f"{last_day.isoformat()}): "
            "`--to` no puede ser anterior a `--from`."
        )
    if name is None:
        at = next(
            (
                s.name
                for s in spans(log)
                if s.start <= first and (s.end is None or first <= s.end)
            ),
            None,
        )
        name = at or current
    if name is None:
        return Resultado.rechazo(
            "no sé a qué período pertenece el rango: la bitácora no lo dice y `AHORA.md` no "
            "tiene `period`. Indícalo con `--period VALOR`."
        )
    return Range(name, first, last_day)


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


def report_path(start: date, period_name: str) -> str:
    """`reportes/2026-12-01-turno.md`: the report of the period that starts on `start`."""
    return f"{REPORT_DIR}/{start.isoformat()}-{todo_core.slug(period_name)}.md"


# --------------------------------------------------------------- what a range contains


@dataclass(frozen=True)
class Item:
    """A record of the range: day, scope and text, with its links seen from `target`."""

    day: date
    scope: str | None
    hour: str
    body: str
    mark: Marca | None


def item_of(day: date, line: str, origin: str, target: str) -> Item | None:
    """The `Item` of a record `line` of the file `origin`, or `None` if it is not a record.

    Its links are rewritten to resolve from `target`.
    """
    moved = link.rebasar(line, origin, target)
    m = link.REGISTRO.match(moved)
    if m is None:
        return None
    enlace = m.group("ambito")
    return Item(
        day,
        link.nombre_de(enlace) if enlace else None,
        m.group("hora") or "",
        m.group("cuerpo"),
        todo_core.parsear(moved),
    )


@dataclass
class Activity:
    """What one scope did in the range, and what it still has open."""

    facts: list[Item] = field(default_factory=list)
    signals: list[Item] = field(default_factory=list)
    closed: list[Item] = field(default_factory=list)
    opened: list[Item] = field(default_factory=list)
    open_rows: list[Fila] = field(default_factory=list)
    late_rows: list[Fila] = field(default_factory=list)

    def active(self) -> bool:
        """Whether the scope did anything in the range (open rows alone are not activity)."""
        return bool(self.facts or self.signals or self.closed or self.opened)


def activity_of(
    items: Sequence[Item],
    rows: Sequence[Fila],
    *,
    end: date,
    escalera: tuple[str, ...],
) -> dict[str | None, Activity]:
    """The records and the open pendings of the range grouped by scope.

    A row counts if it was created on or before `end`; it is late if its deadline had passed on
    `end`. A record is a closed pending (`**Pendiente:** ~~…~~`), an opened one, a signal
    (`**Señal:**`) or a fact.
    """
    found: dict[str | None, Activity] = {}
    for item in sorted(items, key=lambda i: (i.day, i.hour)):
        act = found.setdefault(item.scope, Activity())
        if item.mark is not None:
            (act.closed if item.mark.marca == todo_core.CIERRA else act.opened).append(item)
        elif item.body.startswith(SIGNAL):
            act.signals.append(item)
        else:
            act.facts.append(item)
    for row in rows:
        if (made := row.creado_dia) is not None and made > end:
            continue
        act = found.setdefault(row.ambito, Activity())
        (act.late_rows if todo_core.atrasada(row, end, escalera) else act.open_rows).append(row)
    return found


def _order(scope: str | None) -> tuple[int, str]:
    return (scope is None, scope or "")


def _scope_link(scope: str | None, target: str, rutas: Mapping[str, str]) -> str:
    if scope is None:
        return "Sin ámbito"
    return link.enlace_ambito(scope, target, rutas) if scope in rutas else scope


def _stamp(item: Item) -> str:
    hour = f" ({item.hour})" if item.hour else ""
    return f"{item.day.isoformat()}{hour}"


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


def _closed_line(item: Item) -> str:
    assert item.mark is not None
    explanation = f": {item.mark.explicacion}" if item.mark.explicacion else ""
    return f"- {_stamp(item)} {item.mark.cuerpo}{explanation}"


def _opened_line(item: Item) -> str:
    assert item.mark is not None
    return f"- {_stamp(item)} {item.mark.cuerpo}"


def breakdown(
    found: Mapping[str | None, Activity], target: str, rutas: Mapping[str, str]
) -> list[str]:
    """The body of `Desglose por ámbito`: one `###` per scope, with what it did and has open.

    Only the parts that have something are written. Links resolve from `target`.
    """
    out: list[str] = []
    for scope in sorted(found, key=_order):
        act = found[scope]
        parts: list[tuple[str, list[str]]] = [
            ("Registros", [f"- {_stamp(i)} {i.body}" for i in act.facts]),
            ("Señales", [f"- {_stamp(i)} {i.body}" for i in act.signals]),
            ("Pendientes cerrados (wins)", [_closed_line(i) for i in act.closed]),
            ("Pendientes abiertos en el período", [_opened_line(i) for i in act.opened]),
            ("Pendientes abiertos", [row_line(r, target) for r in act.open_rows]),
            ("Pendientes atrasados", [row_line(r, target) for r in act.late_rows]),
        ]
        parts = [(title, lines) for title, lines in parts if lines]
        if not parts:
            continue
        out += [f"### {_scope_link(scope, target, rutas)}", ""]
        for title, lines in parts:
            out += [f"**{title}**", "", *lines, ""]
    return out[:-1] if out else ["Sin actividad ni pendientes en el período."]


def _count(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def scope_lines(
    found: Mapping[str | None, Activity], target: str, rutas: Mapping[str, str]
) -> list[str]:
    """The body of `Wins y Señales`: one line per scope with activity, with its counts."""
    out: list[str] = []
    for scope in sorted(found, key=_order):
        act = found[scope]
        if not act.active():
            continue
        counts = [
            (len(act.facts), "registro", "registros"),
            (len(act.signals), "señal", "señales"),
            (len(act.closed), "pendiente cerrado", "pendientes cerrados"),
            (len(act.opened), "pendiente abierto", "pendientes abiertos"),
            (len(act.late_rows), "pendiente atrasado", "pendientes atrasados"),
        ]
        shown = [_count(n, one, many) for n, one, many in counts if n]
        out.append(f"- {_scope_link(scope, target, rutas)}: {', '.join(shown)}.")
    return out or ["Sin actividad registrada en el período."]


# ---------------------------------------------------------------------- the plan


def plan_chapter(
    *,
    dated: Sequence[str],
    cadences: Sequence[str],
    late: Sequence[str],
) -> list[str]:
    """The body of `Plan`: the deterministic lists and `Por redactar.` where judgment is due."""

    def listed(title: str, lines: Sequence[str]) -> list[str]:
        return [f"### {title}", "", *(lines or ["Ninguno."]), ""]

    def to_write(title: str) -> list[str]:
        return [f"### {title}", "", TO_WRITE, ""]

    body = [
        *to_write("Intención del período"),
        *listed("Pendientes con fecha en el período", dated),
        *listed("Cadencias que emiten en el período", cadences),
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


def build(
    old: str | None,
    *,
    name: str,
    start: date,
    end: date | None,
    description: str,
    title: str,
    fresh: Mapping[str, Sequence[str]],
) -> str:
    """The text of the report of a period: `old` with `fresh` applied (`build_with`)."""
    return build_with(
        old,
        known={
            "type": "Report",
            "description": f'"{description}"',
            "period": name if re.fullmatch(r"[\wáéíóúüñÁÉÍÓÚÜÑ ]+", name) else f'"{name}"',
            "from": start.isoformat(),
            **({"to": end.isoformat()} if end is not None else {}),
        },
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


def description_of(name: str, start: date, end: date | None, *, plan: bool) -> str:
    """The `description` of the frontmatter."""
    span = (
        f"del {start.isoformat()} al {end.isoformat()}"
        if end is not None
        else f"desde {start.isoformat()}"
    )
    return f"{'Plan' if plan else 'Reporte'} del período {name}, {span}."


# --------------------------------------------------------------------- the reviews


def review_report_text(name: str, start: date) -> str:
    """The pending the author gets once the report is written."""
    return f"revisar el reporte del período {name} (desde {start.isoformat()})"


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
