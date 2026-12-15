"""The core of the upper levels of `report`: month, quarter and year, as text.

Pure functions from text to text: they read no disk and no clock. `report` holds the use
cases that read the vault (`devel/borradores/asistente.md`, «Fase 5»).

A level above the period summarizes the one below: `reportes/2026-T4.md` is built from the
period reports of the quarter, and `reportes/2026.md` from the quarterly ones. The level
below is the nearest lower one that `reports` of the book asks for (`lower_level`). A report
belongs to the unit where it started (its `from`). Files, by name:

| Level | File | Frontmatter |
| --- | --- | --- |
| `mes` | `reportes/2026-12.md` | `type: Report`, `level`, `from`, `to` |
| `trimestre` | `reportes/2026-T4.md` | the same |
| `año` | `reportes/2026.md` | the same |

Chapters, in this order: `TL;DR` and `Lecciones` ask for judgment (`Por redactar.`);
`Reportes incluidos` and `Sin reporte` are derived and rebuilt every run, so what the agent
wrote stays. **By hand:** write the chapters under their `##` heading.

**The tick** opens a task per level when it crosses the end of a unit (`finished_between`).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from tuku import capitulos
from tuku import report_core as core
from tuku.resultado import Resultado

#: The calendar levels, from the lowest to the highest.
CALENDAR = ("mes", "trimestre", "año")

#: Every level the book can ask for, from the lowest to the highest.
ORDER = ("período", *CALENDAR)

INCLUDED = "Reportes incluidos"
MISSING = "Sin reporte"
LESSONS = "Lecciones"

#: The chapters of an upper report, in order.
CHAPTERS = (core.TLDR, INCLUDED, MISSING, LESSONS)

#: The chapters rebuilt every time.
DERIVED = (INCLUDED, MISSING)

_NAME = {
    "mes": re.compile(r"^(?P<y>\d{4})-(?P<m>\d{2})$"),
    "trimestre": re.compile(r"^(?P<y>\d{4})-[Tt](?P<q>[1-4])$"),
    "año": re.compile(r"^(?P<y>\d{4})$"),
}
EXAMPLES = {"mes": "2026-12", "trimestre": "2026-T4", "año": "2026"}
_PERIOD_FILE = re.compile(r"^(?P<d>\d{4}-\d{2}-\d{2})-(?P<slug>.+)\.md$")


# ------------------------------------------------------------------ calendar units


@dataclass(frozen=True)
class Unit:
    """A calendar unit: `name` is `2026-12`, `2026-T4` or `2026`; both ends are included."""

    level: str
    name: str
    start: date
    end: date

    @property
    def path(self) -> str:
        """`reportes/2026-T4.md`."""
        return f"{core.REPORT_DIR}/{self.name}.md"

    def label(self) -> str:
        """`trimestre 2026-T4`."""
        return f"{self.level} {self.name}"


def unit_of(level: str, day: date) -> Unit:
    """The unit of `level` that holds `day`."""
    if level == "año":
        return Unit(level, f"{day.year}", date(day.year, 1, 1), date(day.year, 12, 31))
    if level == "trimestre":
        q = (day.month - 1) // 3 + 1
        start = date(day.year, 3 * q - 2, 1)
        following = date(day.year + (q == 4), 1 if q == 4 else 3 * q + 1, 1)
        return Unit(level, f"{day.year}-T{q}", start, following - timedelta(days=1))
    if level == "mes":
        start = date(day.year, day.month, 1)
        following = date(day.year + (day.month == 12), day.month % 12 + 1, 1)
        return Unit(level, f"{day.year}-{day.month:02d}", start, following - timedelta(days=1))
    raise ValueError(f"`{level}` no es un nivel de calendario: usa {', '.join(CALENDAR)}.")


def parse_unit(level: str, text: str) -> Unit | Resultado:
    """The unit `--for` names (`2026-T4`, `2026`, `2026-12`), or the rejection with the form."""
    m = _NAME[level].match(text.strip())
    fix = Resultado.rechazo(
        f"«{text}» no es un {level}: escríbelo como `--for {EXAMPLES[level]}`."
    )
    if m is None:
        return fix
    year = int(m["y"])
    if year < 1:
        return fix
    if level == "año":
        return unit_of(level, date(year, 1, 1))
    if level == "trimestre":
        return unit_of(level, date(year, 3 * int(m["q"]) - 2, 1))
    month = int(m["m"])
    if not 1 <= month <= 12:
        return fix
    return unit_of(level, date(year, month, 1))


def last_finished(level: str, today: date) -> Unit:
    """The unit of `level` that ended before `today`, the latest one."""
    return unit_of(level, unit_of(level, today).start - timedelta(days=1))


def finished_between(level: str, cursor: date, today: date) -> list[Unit]:
    """The units of `level` that ended since the tick last ran, oldest first.

    A unit counts if it holds `cursor` or comes after it and ends before `today`. With the
    cursor on `today` or later nothing finished.
    """
    found: list[Unit] = []
    if cursor >= today:
        return found
    unit = unit_of(level, cursor)
    while unit.end < today:
        found.append(unit)
        unit = unit_of(level, unit.end + timedelta(days=1))
    return found


def units_in(level: str, start: date, end: date) -> list[Unit]:
    """The units of `level` that start between `start` and `end`, oldest first."""
    found: list[Unit] = []
    unit = unit_of(level, start)
    if unit.start < start:
        unit = unit_of(level, unit.end + timedelta(days=1))
    while unit.start <= end:
        found.append(unit)
        unit = unit_of(level, unit.end + timedelta(days=1))
    return found


def lower_level(level: str, reports: Sequence[str]) -> str:
    """The level `level` summarizes: the highest one of `reports` below it, else `período`."""
    below = [x for x in ORDER[: ORDER.index(level)] if x in reports]
    return below[-1] if below else "período"


# ----------------------------------------------------------------- tasks and reviews


def task_text(unit: Unit) -> str:
    """The task the tick opens at the end of a unit."""
    return f"redactar el reporte del {unit.label()}"


def review_text(unit: Unit) -> str:
    """The pending the author gets once the report is written."""
    return f"revisar el reporte del {unit.label()}"


def skipped_note(skipped: Sequence[Unit], chosen: Unit) -> str:
    """The line for the reports that did not run because TUKU slept."""
    names = [u.name for u in skipped]
    listed = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} y {names[-1]}"
    what = "no corrió el reporte" if len(names) == 1 else "no corrieron los reportes"
    return f"{what} del {chosen.level} {listed}: solo abrí el del {chosen.name}."


def title_of(unit: Unit) -> str:
    """The `# Título`: `Trimestre 2026-T4, del 2026-10-01 al 2026-12-31`."""
    return (
        f"{unit.level.capitalize()} {unit.name}, "
        f"del {unit.start.isoformat()} al {unit.end.isoformat()}"
    )


def description_of(unit: Unit) -> str:
    """The `description` of the frontmatter."""
    return (
        f"Reporte del {unit.label()}, del {unit.start.isoformat()} al {unit.end.isoformat()}."
    )


# ------------------------------------------------------------------ the lower reports


@dataclass(frozen=True)
class Lower:
    """A report of the level below: `text` is `None` while its file does not exist."""

    label: str
    start: date
    path: str
    text: str | None

    def reported(self) -> bool:
        """Whether the file holds a report (a plan alone is not one)."""
        return self.text is not None and any(
            c.nombre in (core.TLDR, core.BREAKDOWN) for c in capitulos.separar(self.text)
        )


def period_files(files: Mapping[str, str]) -> dict[str, date]:
    """The files of `reportes/` that are period reports, by path, with the day they start."""
    found: dict[str, date] = {}
    for path in files:
        m = _PERIOD_FILE.match(path.rsplit("/", 1)[-1])
        if m is None:
            continue
        try:
            found[path] = date.fromisoformat(m["d"])
        except ValueError:
            continue
    return found


def lowers(
    unit: Unit,
    lower: str,
    *,
    files: Mapping[str, str],
    spans: Sequence[core.Span],
    today: date,
) -> list[Lower]:
    """The reports of the level below that belong to `unit`, expected ones included.

    Of periods: the closed ones the log says started in the unit, and any period report file
    that starts in it. Of calendar levels: every unit that started in it and has ended.
    """
    found: dict[str, Lower] = {}
    if lower == "período":
        for s in spans:
            if s.end is not None and unit.start <= s.start <= unit.end:
                path = core.report_path(s.start, s.name)
                found[path] = Lower(f"período {s.name}", s.start, path, files.get(path))
        for path, start in period_files(files).items():
            if unit.start <= start <= unit.end and path not in found:
                text = files[path]
                name = _front_value(text, "period") or path.rsplit("/", 1)[-1]
                found[path] = Lower(f"período {name}", start, path, text)
    else:
        for u in units_in(lower, unit.start, unit.end):
            if u.end < today:
                found[u.path] = Lower(u.label(), u.start, u.path, files.get(u.path))
    return sorted(found.values(), key=lambda x: (x.start, x.path))


def _front_value(text: str, key: str) -> str | None:
    front, _ = core.front_of(text)
    for line in front:
        if line.split(":", 1)[0].strip() == key and ":" in line:
            return line.split(":", 1)[1].strip().strip('"')
    return None


def _title_of(text: str, fallback: str) -> str:
    return next((x[2:].strip() for x in text.splitlines() if x.startswith("# ")), fallback)


def _chapter(text: str, name: str) -> list[str] | None:
    """The body of the chapter `name` if it is written, else `None`."""
    found = capitulos.capitulo(text, name)
    if found is None:
        return None
    body = core.clean(found.cuerpo)
    if not body or any(core.TO_WRITE in x for x in body):
        return None
    return body


def included_chapter(items: Sequence[Lower], target: str) -> list[str]:
    """The body of `Reportes incluidos`: a `###` per lower report, with what it says.

    Each one links to its file (paths relative to `target`, which lives in the same folder) and
    brings its `TL;DR` and, if written, its `Wins y Señales` or its `Lecciones`.
    """
    out: list[str] = []
    for item in items:
        if not item.reported() or item.text is None:
            continue
        name = item.path.rsplit("/", 1)[-1]
        out += [f"### [{_title_of(item.text, item.label)}]({name})", ""]
        tldr = _chapter(item.text, core.TLDR)
        out += ["**TL;DR**", "", *(tldr or ["TL;DR sin redactar."]), ""]
        extra = _chapter(item.text, core.WINS) or _chapter(item.text, LESSONS)
        if extra:
            title = core.WINS if _chapter(item.text, core.WINS) else LESSONS
            out += [f"**{title}**", "", *extra, ""]
    return core.clean(out) or ["Ningún reporte de nivel inferior en el rango."]


def missing_chapter(items: Sequence[Lower]) -> list[str]:
    """The body of `Sin reporte`: the expected lower reports that were never written."""
    lines = [
        f"- {x.label}, desde {x.start.isoformat()} (falta `{x.path}`)."
        for x in items
        if not x.reported()
    ]
    return lines or ["Ninguno."]


# ------------------------------------------------------------------------- the file


def build(old: str | None, unit: Unit, *, items: Sequence[Lower], target: str) -> str:
    """The text of the upper report: `old` with the derived chapters rebuilt.

    `TL;DR` and `Lecciones` are written once as `Por redactar.` and then left as they are.
    """
    return core.build_with(
        old,
        known={
            "type": "Report",
            "description": f'"{description_of(unit)}"',
            "level": unit.level,
            "from": unit.start.isoformat(),
            "to": unit.end.isoformat(),
        },
        title=title_of(unit),
        fresh={
            core.TLDR: [core.TO_WRITE],
            INCLUDED: included_chapter(items, target),
            MISSING: missing_chapter(items),
            LESSONS: [core.TO_WRITE],
        },
        chapters=CHAPTERS,
        derived=DERIVED,
    )
