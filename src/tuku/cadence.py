"""Cadences: rules that emit a pending with a date, read from `CADENCIAS.md` files.

A cadence is configuration; its pending is an act.
This module holds these parts:

- the **core**, pure text to text: `parse` reads the cadences of a `CADENCIAS.md`,
  `parse_when` turns its `Cuándo` into a `Schedule`, `Schedule.occurrences` lists the
  dates, and `with_cursor` moves the visible cursor `**Emitida hasta:**`;
- the **use case**, `emit_in_vault`: for every living cadence, it opens through
  `todo.plan_open` the pending of each occurrence that fell inside the horizon
  (`window_days`) since the cursor, and moves the cursor. Nothing is emitted for
  the past: a cadence with no cursor starts today, and one with an hour, now;
- the **use case** `create_in_vault` (`tuku cadence create`): writes the chapter of a new
  cadence in the `CADENCIAS.md` of its scope and opens its pending if it is in the horizon;
- `review`, what `tuku doctor cadence` says of one `CADENCIAS.md`.

Calendar grammar of `Cuándo` (lowercase, one of):

| Form | Example |
| --- | --- |
| `el día D de cada mes` | `el día 10 de cada mes` |
| `el día D de cada mes, de M a M` | `el día 5 de cada mes, de marzo a diciembre` |
| `el día D de M, M y M` | `el día 10 de abril, junio y noviembre` |
| `cada DÍA` | `cada jueves` |
| `del día D al día D de cada mes` | `del día 31 al día 4 de cada mes` |

Any of them may end in ` a las HH:MM` (`cada lunes a las 12:00`): the pending is due at
that hour. A day past the end of a month falls on the last day of that month (the 31st of
February is the 28th). In a window the pending is emitted when it opens and is due
when it closes. Any other text is a warning.

Event grammar of `Cuándo` (`parse_event`), which `tuku agents day` fires when a period
change is applied and the new period is the one named:

| Form | Example |
| --- | --- |
| `al entrar en PERÍODO` | `al entrar en vacaciones` |
| `al entrar en PERÍODO, el DÍA del período` | `al entrar en descanso, el jueves del período` |

The pending is due the day the period starts or, with a weekday, the first such weekday
from the start on (the start itself counts), so within the first 7 days. `PERÍODO` must
be in `periods` of the style book. An event is emitted once per entry, and never by
`cadence emit`: the entry is applied once, so no cursor is needed.

**What it reads and writes:** `CADENCIAS.md` of `tuku/agents/` and of every living scope
(`ambitos/`, not `ARCHIVADOS`), `AHORA.md`, `PENDIENTES.md` and `reportes/bitacoras/`; it writes
those same files. **By hand:** open the pending with `tuku todo open --due` and write
the date in `**Emitida hasta:**`.
"""

from __future__ import annotations

import calendar
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from pathlib import Path

from tuku import archive, archivo, capitulos, scope_tree, todo
from tuku.config import (
    archivo_vault,
    leer_config,
    periodos,
    semanas_de_archivo,
    ventana_de_dias,
)
from tuku.plan import Change, State, apply
from tuku.resultado import Resultado

ASSISTANT_FILE = "tuku/agents/CADENCIAS_AGENTES.md"
ARCHIVED = scope_tree.ARCHIVED

MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
WEEKDAYS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")

_MONTH = "(?:" + "|".join(MONTHS) + ")"
_WEEKDAY = "(?:" + "|".join(w.replace("é", "[eé]").replace("á", "[aá]") for w in WEEKDAYS) + ")"
_EVERY_MONTH = re.compile(
    rf"^el día (?P<d>\d{{1,2}}) de cada mes(?:, de (?P<a>{_MONTH}) a (?P<b>{_MONTH}))?$"
)
_SOME_MONTHS = re.compile(
    rf"^el día (?P<d>\d{{1,2}}) de (?P<m>{_MONTH}(?:(?:, | y ){_MONTH})*)$"
)
_WEEKLY = re.compile(rf"^cada (?P<w>{_WEEKDAY})$")
_WINDOW = re.compile(
    rf"^del día (?P<a>\d{{1,2}}) al día (?P<b>\d{{1,2}}) de cada mes"
    rf"(?:, de (?P<ma>{_MONTH}) a (?P<mb>{_MONTH}))?$"
)
_AT = re.compile(r"^(?P<days>.+?),? a las? (?P<h>\d{1,2}):(?P<m>\d{2})$")
_NUMBER = re.compile(r"^(?P<n>\d+)\. +")
_FIELD = re.compile(r"^\*\*(?P<key>[^:*]+):\*\*\s*(?P<value>.*?)\s*$")

CURSOR_KEY = "Emitida hasta"


@dataclass(frozen=True)
class Occurrence:
    """A date the cadence falls on: it opens at `start` and is due at `due`."""

    start: date
    due: date


@dataclass(frozen=True)
class Schedule:
    """The calendar form of a `Cuándo`: monthly, weekly or a window that crosses months."""

    kind: str  # "monthly" | "weekly" | "window"
    day: int = 0
    end_day: int = 0
    months: frozenset[int] = frozenset(range(1, 13))
    weekday: int = 0
    hour: str = ""  # "HH:MM", or empty when only the day matters

    def due(self, occurrence: Occurrence) -> str:
        """The `Vence` of its pending: `AAAA-MM-DD`, with ` HH:MM` if there is an hour."""
        return f"{occurrence.due.isoformat()} {self.hour}".rstrip()

    def occurrences(self, low: date, high: date) -> list[Occurrence]:
        """The occurrences due on or after `low` that start on or before `high`."""
        found: list[Occurrence] = []
        if self.kind == "weekly":
            day = low + timedelta(days=(self.weekday - low.weekday()) % 7)
            while day <= high:
                found.append(Occurrence(day, day))
                day += timedelta(days=7)
            return found
        year, month = low.year, low.month
        while (year, month) <= (high.year, high.month):
            if month in self.months:
                start = _clamp(year, month, self.day)
                if self.kind == "monthly":
                    due = start
                else:
                    ny, nm = (year, month) if self.end_day >= self.day else _next(year, month)
                    due = _clamp(ny, nm, self.end_day)
                if due >= low and start <= high:
                    found.append(Occurrence(start, due))
            year, month = _next(year, month)
        return found


def _next(year: int, month: int) -> tuple[int, int]:
    return (year + 1, 1) if month == 12 else (year, month + 1)


def _clamp(year: int, month: int, day: int) -> date:
    return date(year, month, min(day, calendar.monthrange(year, month)[1]))


@dataclass(frozen=True)
class Cadence:
    """One `##` chapter of a `CADENCIAS.md`. `scope` is `None` for those of the assistant."""

    name: str
    path: str
    scope: str | None
    when: str
    emits: str
    text: str
    until: date | None
    emitted_until: date | None


def parse_when(text: str) -> Schedule | str | None:
    """The `Schedule` of a calendar `Cuándo`; `None` for an event; else why it fails."""
    clean = text.strip().rstrip(".").lower()
    if clean.startswith("al "):
        return None
    if m := _AT.match(clean):
        if int(m["h"]) > 23 or int(m["m"]) > 59:
            return f"la hora {m['h']}:{m['m']} no existe: va de 00:00 a 23:59."
        schedule = parse_when(m["days"])
        if isinstance(schedule, Schedule):
            return replace(schedule, hour=f"{int(m['h']):02d}:{m['m']}")
    if m := _EVERY_MONTH.match(clean):
        day = _day(m["d"])
        months = _month_range(m["a"], m["b"])
        return Schedule("monthly", day=day, months=months) if day else _bad_day(m["d"])
    if m := _SOME_MONTHS.match(clean):
        day = _day(m["d"])
        months = frozenset(MONTHS.index(n) + 1 for n in re.findall(_MONTH, m["m"]))
        return Schedule("monthly", day=day, months=months) if day else _bad_day(m["d"])
    if m := _WEEKLY.match(clean):
        names = [w.replace("é", "e").replace("á", "a") for w in WEEKDAYS]
        key = m["w"].replace("é", "e").replace("á", "a")
        return Schedule("weekly", weekday=names.index(key))
    if m := _WINDOW.match(clean):
        a, b = _day(m["a"]), _day(m["b"])
        months = _month_range(m["ma"], m["mb"])
        return (
            Schedule("window", day=a, end_day=b, months=months)
            if a and b
            else _bad_day(f"{m['a']} o {m['b']}")
        )
    return (
        f"no entiendo «{text.strip()}». Las formas son: «el día 10 de cada mes», "
        "«el día 10 de abril, junio y noviembre», «cada jueves», "
        "«del día 31 al día 4 de cada mes»; todas admiten la hora al final: "
        "«cada lunes a las 12:00»."
    )


def _month_range(start: str | None, end: str | None) -> frozenset[int]:
    if not start or not end:
        return frozenset(range(1, 13))
    a, b = MONTHS.index(start) + 1, MONTHS.index(end) + 1
    return frozenset(range(a, b + 1) if a <= b else [*range(a, 13), *range(1, b + 1)])


def _day(value: str) -> int:
    return int(value) if 1 <= int(value) <= 31 else 0


def _bad_day(value: str) -> str:
    return f"el día {value} no existe en ningún mes: va de 1 a 31."


def parse(text: str, path: str, scope: str | None) -> list[Cadence]:
    """The cadences of one `CADENCIAS.md`: a `##` chapter each, fields before `###`."""
    cadences = []
    for chapter in capitulos.separar(text):
        fields: dict[str, str] = {}
        for line in chapter.cuerpo:
            if line.startswith("### "):
                break
            if m := _FIELD.match(line):
                fields[m["key"]] = m["value"]
        cadences.append(
            Cadence(
                name=chapter.nombre,
                path=path,
                scope=scope,
                when=fields.get("Cuándo", ""),
                emits=fields.get("Emite", ""),
                text=fields.get("Texto", ""),
                until=_date(fields.get("Hasta", "")),
                emitted_until=_date(fields.get(CURSOR_KEY, "")),
            )
        )
    return cadences


def _date(value: str) -> date | None:
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def with_cursor(text: str, name: str, cursor: date) -> str:
    """`text` with `**Emitida hasta:**` of the cadence `name` set to `cursor`.

    The line is replaced if there, or added after the last field of the cadence.
    """
    lines = text.splitlines()
    chapter = next((c for c in capitulos.separar(text) if c.nombre == name), None)
    if chapter is None:
        return text
    first = chapter.linea  # 0-based index of the first body line
    last_field = first - 1
    for i in range(first, first + len(chapter.cuerpo)):
        if lines[i].startswith("### "):
            break
        if m := _FIELD.match(lines[i]):
            last_field = i
            if m["key"] == CURSOR_KEY:
                lines[i] = f"**{CURSOR_KEY}:** {cursor.isoformat()}"
                return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    lines.insert(last_field + 1, f"**{CURSOR_KEY}:** {cursor.isoformat()}")
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def files(vault: Path) -> list[Path]:
    """Every `CADENCIAS.md` of living scopes, shallow to deep.

    A scope archived in `ambitos/ARCHIVADOS/` is dead and its cadences with it.
    Agent cadences live in `tuku/agents/CADENCIAS_AGENTES.md` and are managed by agents.
    """
    root = vault / "ambitos"
    return sorted(
        (
            p
            for p in (root.rglob("CADENCIAS.md") if root.is_dir() else [])
            if not scope_tree.is_archived(p, root)
        ),
        key=lambda p: (len(p.relative_to(vault).parts), p.relative_to(vault).as_posix()),
    )


def _scope_of(vault: Path, path: Path) -> str | None:
    return path.relative_to(vault).parent.name


@dataclass(frozen=True)
class Opened:
    """A pending a cadence opened, with its `due` (`AAAA-MM-DD`, or with ` HH:MM`)."""

    cadence: str
    text: str
    due: str

    def __str__(self) -> str:
        return f"{self.text} ({self.due})"


@dataclass(frozen=True)
class Stuck:
    """An occurrence that waits: the pending of the previous one is still open."""

    cadence: str
    text: str
    due: str
    previous_due: str

    def __str__(self) -> str:
        return f"{self.text} ({self.due})"


@dataclass(frozen=True)
class Emission:
    """What `plan_emit` decided for the cadences."""

    opened: tuple[Opened, ...]
    blocked: tuple[Stuck, ...]


def plan_emit(
    state: State,
    texts: Mapping[str, str],
    scopes: Mapping[str, str | None],
    *,
    window_days: int,
    now: datetime,
    periods: tuple[str, ...] = (),
) -> tuple[Change, Emission]:
    """The change of `tuku agents cadence emit`, and what it opened and left blocked.

    For each cadence with a calendar `Cuándo` and `Emite: pendiente con fecha`, every
    occurrence due today or later, opening up to `today + horizon` and after the cursor,
    is opened as a pending with `Texto`, due on its date. If a pending with the same
    text and another date is still open, the cadence stops there: the agent decides
    whether the old one is replaced or accumulated, and the cursor stays before it.
    """
    today = now.date()
    horizon = today + timedelta(days=window_days)
    changed = dict(texts)
    warnings: list[str] = []
    opened: list[Opened] = []
    blocked: list[Stuck] = []
    for_agent: list[Cadence] = []
    for path, text in texts.items():
        for cadence in parse(text, path, scopes.get(path)):
            schedule = parse_when(cadence.when)
            if schedule is None or isinstance(schedule, str):
                # What a period opens is opened by the tick when it begins.
                if isinstance(parse_event(cadence.when, periods), Event):
                    continue
                if cadence.until is None or cadence.until >= today:
                    for_agent.append(cadence)
                continue
            outcome = _emit_one(state, cadence, schedule, now, horizon, warnings)
            if outcome is None:
                continue
            state, cursor, new, stuck = outcome
            opened += new
            blocked += stuck
            if cursor is not None and (
                cadence.emitted_until is None or cursor > cadence.emitted_until
            ):
                changed[path] = with_cursor(changed[path], cadence.name, cursor)
    files_out = {**changed, **state_files(state)}
    if not opened and not blocked and changed == dict(texts):
        summary = "sin cadencias automáticas que emitir."
    else:
        parts = []
        if opened:
            parts.append("pendientes abiertos: " + "; ".join(map(str, opened)))
        if blocked:
            parts.append("esperan al pendiente anterior: " + "; ".join(map(str, blocked)))
        summary = ". ".join(parts) or "cadencias al día."
    message = summary
    if for_agent:
        message = summary + "\n\n" + _format_agent_prompt(for_agent, today, horizon)
    change = Change(
        files_out,
        message,
        warnings=tuple(warnings),
        regenerate=("AHORA.md", "PENDIENTES.md") if opened else (),
    )
    return change, Emission(tuple(opened), tuple(blocked))


def _format_agent_prompt(cadences: list[Cadence], today: date, horizon: date) -> str:
    lines = [
        f"Cadencias para evaluar con criterio (hoy es {today.isoformat()}, "
        f"ventana hasta {horizon.isoformat()}):",
        "Si alguna aplica hoy o en la ventana según el contexto del vault, abre el pendiente "
        'con `tuku todo open --body "<texto>" --scope <ámbito> --due <fecha>`.',
        "",
    ]
    for c in cadences:
        scope = c.scope or "sin ámbito"
        lines.append(f"- [{scope}] {c.name} ({c.path})")
        lines.append(f"  Cuándo: {c.when}")
        if c.text:
            lines.append(f"  Texto: {c.text}")
        elif c.emits:
            lines.append(f"  Emite: {c.emits}")
        if c.emitted_until is not None:
            lines.append(f"  Emitida hasta: {c.emitted_until.isoformat()}")
        if c.until is not None:
            lines.append(f"  Hasta: {c.until.isoformat()}")
    return "\n".join(lines)


def state_files(state: State) -> dict[str, str]:
    """The files of the state that an emission touches, by path."""
    return {"AHORA.md": state.logbook, "PENDIENTES.md": state.todo, **dict(state.history)}


def _try_open(
    state: State, cadence: Cadence, due: str, now: datetime, warnings: list[str]
) -> tuple[State, Opened | None, Stuck | None, bool]:
    """Opens the pending of the occurrence due on `due`, if it is not open already.

    Returns the new state, what it opened, what it left waiting (the pending of the
    previous occurrence is still open) and whether the cadence must stop here.
    """
    same = [
        f for f in todo.filas(state.todo) if todo.clave(f.cuerpo) == todo.clave(cadence.text)
    ]
    if any(f.vence[:10] == due[:10] for f in same):
        return state, None, None, False
    if same:
        prev_due = same[0].vence[:10]
        if prev_due >= now.date().isoformat():
            return state, None, None, True
        return state, None, Stuck(cadence.name, cadence.text, due, prev_due), True
    plan = todo.plan_open(
        state,
        body=cadence.text,
        scope=cadence.scope,
        horizon=None,
        due=due,
        day=None,
        hour=None,
        now=now,
    )
    if isinstance(plan, Resultado):
        warnings.append(f"{cadence.path}: «{cadence.name}»: {plan.mensaje}")
        return state, None, None, True
    state = replace(
        state,
        todo=plan.files["PENDIENTES.md"],
    )
    return state, Opened(cadence.name, cadence.text, due), None, False


def _emits_a_pending(cadence: Cadence, warnings: list[str]) -> bool:
    if "pendiente" in cadence.emits.lower() and cadence.text:
        return True
    warnings.append(
        f"{cadence.path}: «{cadence.name}»: solo emite «pendiente con fecha», con `Texto`."
    )
    return False


def _emit_one(
    state: State,
    cadence: Cadence,
    schedule: Schedule,
    now: datetime,
    horizon: date,
    warnings: list[str],
) -> tuple[State, date | None, list[Opened], list[Stuck]] | None:
    if not _emits_a_pending(cadence, warnings):
        return None
    today = now.date()
    opened: list[Opened] = []
    stuck: list[Stuck] = []
    cursor = horizon
    for occ in schedule.occurrences(today, horizon):
        if cadence.until is not None and occ.due > cadence.until:
            break
        if cadence.emitted_until is not None and occ.start <= cadence.emitted_until:
            continue
        due = schedule.due(occ)
        if cadence.emitted_until is None and schedule.hour and due < f"{now:%Y-%m-%d %H:%M}":
            continue
        state, new, waits, stop = _try_open(state, cadence, due, now, warnings)
        if new:
            opened.append(new)
        if waits:
            stuck.append(waits)
        if stop:
            cursor = occ.start - timedelta(days=1)
            break
    return state, cursor, opened, stuck


@dataclass(frozen=True)
class Event:
    """The event form of a `Cuándo`: entering `period`, optionally on a weekday of it."""

    period: str
    weekday: int | None = None

    def due(self, start: date) -> date:
        """The day its pending is due, given the day the period starts."""
        if self.weekday is None:
            return start
        return start + timedelta(days=(self.weekday - start.weekday()) % 7)


_EVENT = re.compile(rf"^al entrar en (?P<p>[^,]+?)(?:, el (?P<w>{_WEEKDAY}) del período)?$")


def parse_event(text: str, periods: tuple[str, ...]) -> Event | str | None:
    """The `Event` of a `Cuándo` that starts with `al `; `None` if it is not one; else why not.

    The period is matched against `periods` of the style book, ignoring case, and the
    returned `Event` carries the name as the book writes it.
    """
    clean = text.strip().rstrip(".")
    if not clean.lower().startswith("al "):
        return None
    m = _EVENT.match(clean.lower())
    if m is None:
        return (
            f"no entiendo «{text.strip()}». Las formas de evento son: "
            "«al entrar en vacaciones» y «al entrar en descanso, el jueves del período»."
        )
    wanted = m["p"].strip()
    declared = next((p for p in periods if p.lower() == wanted), None)
    if declared is None:
        known = ", ".join(f"«{p}»" for p in periods)
        return (
            f"el período «{wanted}» no está en `periods` del libro de estilo ({known})."
            if periods
            else f"el libro de estilo no declara `periods`, y «{wanted}» no es un período."
        )
    weekday = None
    if m["w"]:
        names = [w.replace("é", "e").replace("á", "a") for w in WEEKDAYS]
        weekday = names.index(m["w"].replace("é", "e").replace("á", "a"))
    return Event(declared, weekday)


def plan_events(
    state: State,
    texts: Mapping[str, str],
    scopes: Mapping[str, str | None],
    *,
    entering: str,
    start: date,
    periods: tuple[str, ...],
    now: datetime,
) -> tuple[State, Emission, list[str]]:
    """The state after emitting the event cadences of the period `entering`, from `start`.

    Each cadence whose `Cuándo` is `al entrar en <entering>` opens its pending through
    `todo.plan_open`, due on `Event.due(start)` (never in the past: a period applied late
    is due today). If the pending of the previous entry is still open the cadence waits,
    as a calendar one does. Calling it again with the same state opens nothing.
    """
    warnings: list[str] = []
    opened: list[Opened] = []
    blocked: list[Stuck] = []
    for path, text in texts.items():
        for cadence in parse(text, path, scopes.get(path)):
            event = parse_event(cadence.when, periods)
            if isinstance(event, str):
                warnings.append(f"{cadence.path}: «{cadence.name}»: {event}")
                continue
            if event is None or event.period != entering:
                continue
            if cadence.until is not None and start > cadence.until:
                continue
            if not _emits_a_pending(cadence, warnings):
                continue
            due = max(event.due(start), now.date()).isoformat()
            state, new, waits, _ = _try_open(state, cadence, due, now, warnings)
            if new:
                opened.append(new)
            if waits:
                blocked.append(waits)
    return state, Emission(tuple(opened), tuple(blocked)), warnings


def read_inputs(vault: Path) -> tuple[State, dict[str, str], dict[str, str | None]]:
    """What `plan_emit` reads: the state, the `CADENCIAS.md` texts and their scopes."""
    paths = files(vault)
    texts = {p.relative_to(vault).as_posix(): archivo.leer(p) for p in paths}
    scopes = {p.relative_to(vault).as_posix(): _scope_of(vault, p) for p in paths}
    state = State(
        scope_tree.read_tree(vault),
        logbook=archivo.leer(archivo_vault(vault, "AHORA.md")),
        todo=archivo.leer(archivo_vault(vault, "PENDIENTES.md")),
        horizons=tuple(leer_config(vault).horizontes),
        history=archive.read_history(vault),
        weeks=semanas_de_archivo(vault),
    )
    return state, texts, scopes


def emit_in_vault(vault: Path, *, now: datetime) -> Resultado:
    """Opens the pendings of the cadences that fell in the horizon and moves their cursors."""
    archive.archivar_en_vault(vault, now.date())
    state, texts, scopes = read_inputs(vault)
    plan, _ = plan_emit(
        state,
        texts,
        scopes,
        window_days=ventana_de_dias(vault),
        now=now,
        periods=periodos(vault),
    )
    return apply(vault, plan, today=now.date())


def _bare(name: str) -> str:
    """The name of a cadence without its number, to compare."""
    return _NUMBER.sub("", name.strip()).casefold()


def add_chapter(
    text: str | None, scope: str, *, name: str, when: str, body: str, until: date | None
) -> tuple[str, str]:
    """`text` with the cadence as its last chapter, and the heading it got.

    A file that does not exist (`None`) starts with its frontmatter. The chapter is
    numbered after the highest one, unless the file has chapters and none has a number.
    """
    if text is None:
        text = (
            f"---\ntype: Cadences\nscope: {scope}\n"
            f'description: "Lo que vuelve en {scope}."\n---\n'
        )
    chapters = capitulos.separar(text)
    numbers = [int(m["n"]) for c in chapters if (m := _NUMBER.match(c.nombre))]
    title = _NUMBER.sub("", name.strip())
    if numbers or not chapters:
        title = f"{max(numbers, default=0) + 1}. {title}"
    lines = [
        f"## {title}",
        "",
        f"**Cuándo:** {when.strip()}",
        "**Emite:** pendiente con fecha",
        f"**Texto:** {body.strip()}",
    ]
    if until is not None:
        lines.append(f"**Hasta:** {until.isoformat()}")
    return text.rstrip() + "\n\n" + "\n".join(lines) + "\n", title


def plan_create(
    state: State,
    texts: Mapping[str, str],
    *,
    name: str,
    when: str,
    body: str,
    scope: str,
    until: date | None,
    window_days: int,
    periods: tuple[str, ...],
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku cadence create`, or the rejection.

    Only the new cadence emits: the rest of the file keeps its cursors.
    """
    resolved = scope_tree.resolve_scope(state.tree, scope)
    if isinstance(resolved, Resultado):
        return resolved
    if not _bare(name) or "\n" in name:
        return Resultado.rechazo("el nombre de la cadencia es una línea, y no puede ir vacío.")
    schedule = parse_when(when)
    if isinstance(schedule, str):
        return Resultado.rechazo(f"--when: {schedule}")
    if schedule is None and isinstance(event := parse_event(when, periods), str):
        return Resultado.rechazo(f"--when: {event}")
    if until is not None and until < now.date():
        return Resultado.rechazo(f"--until: el {until.isoformat()} ya pasó.")
    page = Path(state.tree.paths[resolved])
    folder = page.parent if page.suffix == ".md" else page
    path = (folder / "CADENCIAS.md").as_posix()
    text = texts.get(path)
    if any(_bare(c.nombre) == _bare(name) for c in capitulos.separar(text or "")):
        return Resultado.rechazo(
            f"ya existe la cadencia «{name.strip()}» en {path}. Corrígela ahí, o usa otro "
            "nombre."
        )
    text, title = add_chapter(text, folder.name, name=name, when=when, body=body, until=until)
    message = f"cadencia creada en {path}: «{title}», {when.strip()}."
    if schedule is None:
        return Change({path: text}, f"{message} Su pendiente se abre al empezar el período.")
    cadence = next(c for c in parse(text, path, folder.name) if c.name == title)
    warnings: list[str] = []
    horizon = now.date() + timedelta(days=window_days)
    outcome = _emit_one(state, cadence, schedule, now, horizon, warnings)
    assert outcome is not None  # the chapter was just written with `Emite` and `Texto`
    state, cursor, opened, stuck = outcome
    if cursor is not None:
        text = with_cursor(text, title, cursor)
    if opened:
        message += " Pendientes abiertos: " + "; ".join(map(str, opened)) + "."
    elif stuck:
        message += f" Espera al pendiente anterior, que venció el {stuck[0].previous_due}."
    else:
        message += f" No abrí ningún pendiente hasta el {horizon.isoformat()}."
    return Change(
        {path: text, **(state_files(state) if opened else {})},
        message,
        warnings=tuple(warnings),
        regenerate=("AHORA.md", "PENDIENTES.md") if opened else (),
    )


def create_in_vault(
    vault: Path,
    *,
    name: str,
    when: str,
    body: str,
    scope: str,
    until: date | None = None,
    now: datetime,
) -> Resultado:
    """Writes a new cadence and opens its pending if it falls in the horizon."""
    archive.archivar_en_vault(vault, now.date())
    state, texts, _ = read_inputs(vault)
    plan = plan_create(
        state,
        texts,
        name=name,
        when=when,
        body=body,
        scope=scope,
        until=until,
        window_days=ventana_de_dias(vault),
        periods=periodos(vault),
        now=now,
    )
    return apply(vault, plan, today=now.date())


def review(text: str, path: str, periods: tuple[str, ...]) -> tuple[list[str], list[str]]:
    """The errors and the warnings of one `CADENCIAS.md`, each with its line and its fix.

    A `Cuándo` in plain words is a warning: the janitor reads it with judgment. A cadence
    with `Emite: ninguno` only informs, and nothing is asked of it.
    """
    errors: list[str] = []
    warnings: list[str] = []
    seen: set[str] = set()
    for chapter, cadence in zip(capitulos.separar(text), parse(text, path, None), strict=True):
        where = f"{path}:{chapter.linea}"
        if _bare(cadence.name) in seen:
            errors.append(
                f"{where}: error: la cadencia «{cadence.name}» está repetida. Deja una."
            )
        seen.add(_bare(cadence.name))
        if "ningun" in cadence.emits.lower():
            continue
        fields = (("Cuándo", cadence.when), ("Emite", cadence.emits), ("Texto", cadence.text))
        if missing := [f"`{field}`" for field, value in fields if not value]:
            errors.append(
                f"{where}: error: a «{cadence.name}» le falta {', '.join(missing)}. "
                "Agrégalo como `**Campo:** valor`."
            )
            continue
        until = next(
            (
                m["value"]
                for x in chapter.cuerpo
                if (m := _FIELD.match(x)) and m["key"] == "Hasta"
            ),
            "",
        )
        if until and cadence.until is None:
            errors.append(
                f"{where}: error: el `Hasta` de «{cadence.name}» no es una fecha AAAA-MM-DD."
            )
        schedule = parse_when(cadence.when)
        if schedule is None:
            if isinstance(event := parse_event(cadence.when, periods), str):
                errors.append(f"{where}: error: «{cadence.name}»: {event}")
        elif isinstance(schedule, str):
            warnings.append(
                f"{where}: aviso: «{cadence.name}» no abre pendientes sola: {schedule}"
            )
    return errors, warnings
