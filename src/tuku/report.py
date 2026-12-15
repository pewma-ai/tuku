"""Use cases of `report`: the report of a period and its plan, with their reviews.

Each one reads the vault, hands the text to a planner and gives what it decided to
`plan.apply`. The planners are pure: they receive what was read and the clock (`now`).
Nothing here calls git: where a period starts and ends is read from `asistente/BITACORA.md`,
and what happened in it from `AHORA.md` and `bitacoras/`.

**The upper levels** (`mes`, `trimestre`, `año`, `level_core`) are one file per unit,
`reportes/2026-T4.md`, built from the reports of the level below and closed backwards too:
`revisar el reporte del trimestre 2026-T4`.

**Closing backwards:** writing the report opens, by itself, the pending `revisar el reporte
del período X` for the author, and writing the plan opens `revisar el plan del período X`.
Each is opened once: if it is open, or the log says it was opened, it is not opened again.

**What it reads and writes:** `reportes/AAAA-MM-DD-<período>.md` (the report and the plan of a
period share the file), `asistente/BITACORA.md` (what it opened), and what opening a pending
touches (`AHORA.md`, `PENDIENTES.md`, `bitacoras/`). It reads `asistente/TAREAS.md`,
`CADENCIAS.md` and the registers. **By hand:** see `report_core`.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, timedelta
from pathlib import Path

from tuku import archive, archivo, cadence, capitulos, context, todo, todo_core
from tuku import level_core as lv
from tuku import period as period_mod
from tuku import report_core as core
from tuku.assistant_core import LOG_FILE, TASKS_FILE, LogLine, add_log_lines, parse_tasks
from tuku.config import ambito_por_defecto, periodos, reportes, ventana_de_dias
from tuku.plan import Change, State, apply
from tuku.resultado import Resultado


def _read(vault: Path, rel: str) -> str | None:
    path = vault / rel
    return archivo.leer(path) if path.is_file() else None


def _opened_already(state: State, log: str | None, text: str) -> bool:
    """Whether the pending `text` is open, or the log says it was opened once."""
    same = any(
        todo_core.clave(f.cuerpo) == todo_core.clave(text) for f in todo.filas(state.todo)
    )
    return same or core.logged_open(log, text)


def _open_review(
    state: State,
    log: str | None,
    text: str,
    *,
    why: str,
    scope: str | None,
    now: datetime,
) -> tuple[Change | None, str | None] | Resultado:
    """The change that opens the review pending and the log after it; `None` if nothing opens.

    The scope is the default of the book; if the vault cannot resolve it, the pending has none.
    """
    if _opened_already(state, log, text):
        return None, log
    change = todo.plan_open(
        state, body=text, scope=scope, horizon=None, due="", day=None, hour=None, now=now
    )
    if isinstance(change, Resultado) and scope is not None:
        change = todo.plan_open(
            state, body=text, scope=None, horizon=None, due="", day=None, hour=None, now=now
        )
    if isinstance(change, Resultado):
        return change
    if log is not None:
        log = add_log_lines(
            log, now.date(), [LogLine(f"abrí el pendiente «{text}» {why}.")], at=now.time()
        )
    return change, log


def _merged(target: str, text: str, review: Change | None, log: str | None) -> dict[str, str]:
    files: dict[str, str] = {target: text}
    if review is not None:
        files |= review.files
    if log is not None:
        files[LOG_FILE] = log
    return files


def _pending_note(text: str) -> str:
    chapters = core.pending_chapters(text)
    if not chapters:
        return "Nada por redactar."
    return f"Por redactar en {', '.join(f'«{c}»' for c in chapters)}."


def plan_report(
    state: State,
    *,
    rng: core.Range,
    log: str | None,
    existing: str | None,
    items: list[core.Item],
    scope: str | None,
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku assistant report`: the file of the period and its review pending.

    The derived chapters are rebuilt from `items` (the records of the range) and the open
    pendings of `state`; every other chapter stays as `existing` has it. The review pending
    opens once.
    """
    target = core.report_path(rng.start, rng.name)
    found = core.activity_of(
        items,
        todo_core.filas(state.todo),
        end=rng.end,
        escalera=todo_core.escalera_de(state.horizons),
    )
    text = core.build(
        existing,
        name=rng.name,
        start=rng.start,
        end=rng.end,
        description=core.description_of(rng.name, rng.start, rng.end, plan=False),
        title=core.title_of(rng.name, rng.start, rng.end),
        fresh={
            core.TLDR: [core.TO_WRITE],
            core.PLAN: ["El período no tuvo plan."],
            core.INTENTIONS: [core.TO_WRITE],
            core.BREAKDOWN: core.breakdown(found, target, state.tree.paths),
            core.EMERGENT: [core.TO_WRITE],
            core.WINS: core.scope_lines(found, target, state.tree.paths),
        },
    )
    review_text = core.review_report_text(rng.name, rng.start)
    reviewed = _open_review(
        state,
        log,
        review_text,
        why=f"al escribir el reporte del período {rng.name}",
        scope=scope,
        now=now,
    )
    if isinstance(reviewed, Resultado):
        return reviewed
    review, new_log = reviewed
    span = f"{rng.start.isoformat()} al {rng.end.isoformat()}"
    head = (
        f"reporte del período {rng.name} ({span}) en {target}"
        if text != existing or review is not None
        else f"el reporte del período {rng.name} ({span}) ya estaba al día en {target}"
    )
    message = f"{head}. {_pending_note(text)}"
    if review is not None:
        message += f" Abrí el pendiente «{review_text}»."
    return Change(
        _merged(target, text, review, new_log),
        message,
        regenerate=review.regenerate if review else (),
    )


def plan_level(
    state: State,
    *,
    unit: lv.Unit,
    items: list[lv.Lower],
    log: str | None,
    existing: str | None,
    scope: str | None,
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku assistant report --level`: the file of the unit and its review.

    The chapters that summarize the level below are rebuilt from `items`; `TL;DR` and
    `Lecciones` stay as `existing` has them. The review pending opens once.
    """
    target = unit.path
    text = lv.build(existing, unit, items=items, target=target)
    review_text = lv.review_text(unit)
    reviewed = _open_review(
        state,
        log,
        review_text,
        why=f"al escribir el reporte del {unit.label()}",
        scope=scope,
        now=now,
    )
    if isinstance(reviewed, Resultado):
        return reviewed
    review, new_log = reviewed
    span = f"{unit.start.isoformat()} al {unit.end.isoformat()}"
    head = (
        f"reporte del {unit.label()} ({span}) en {target}"
        if text != existing or review is not None
        else f"el reporte del {unit.label()} ({span}) ya estaba al día en {target}"
    )
    message = f"{head}. {_pending_note(text)}"
    missing = [x for x in items if not x.reported()]
    if missing:
        message += f" Faltan {len(missing)} reporte(s) de nivel inferior."
    if review is not None:
        message += f" Abrí el pendiente «{review_text}»."
    return Change(
        _merged(target, text, review, new_log),
        message,
        regenerate=review.regenerate if review else (),
    )


def plan_plan(
    state: State,
    texts: Mapping[str, str],
    scopes: Mapping[str, str | None],
    *,
    name: str,
    start: date,
    end: date | None,
    log: str | None,
    existing: str | None,
    periods: tuple[str, ...],
    window_days: int,
    scope: str | None,
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku assistant plan`: the `Plan` chapter of the period and its review.

    The skeleton lists the open pendings dated within the period, the cadences that emit in
    it and what the previous period left late; the intention, what does not enter and the
    signals to watch wait as `Por redactar.`. A file that already has a `Plan` chapter is not
    touched, so what the agent wrote stays. The period runs to `end`, or `window_days` days
    from `start` if it is not known.
    """
    target = core.report_path(start, name)
    ladder = todo_core.escalera_de(state.horizons)
    high = end if end is not None else start + timedelta(days=window_days - 1)
    rows = todo_core.filas(state.todo)
    paths = state.tree.paths
    dated = sorted(
        (r for r in rows if r.dia is not None and start <= r.dia <= high),
        key=lambda r: (r.dia, r.hora or ""),
    )
    late = [
        r
        for r in rows
        if todo_core.atrasada(r, start, ladder)
        and ((made := r.creado_dia) is None or made <= start)
    ]
    plan_body = core.plan_chapter(
        dated=[core.row_line(r, target, paths, scope=True) for r in dated],
        cadences=_cadence_lines(texts, scopes, name, start, high, periods, target, paths),
        late=[core.row_line(r, target, paths, scope=True) for r in late],
    )
    has_plan = existing is not None and any(
        c.nombre == core.PLAN for c in capitulos.separar(existing)
    )
    text = (
        existing
        if has_plan and existing is not None
        else core.build(
            existing,
            name=name,
            start=start,
            end=end,
            description=core.description_of(name, start, end, plan=True),
            title=core.title_of(name, start, end),
            fresh={core.PLAN: plan_body},
        )
    )
    review_text = core.review_plan_text(name, start)
    reviewed = _open_review(
        state,
        log,
        review_text,
        why=f"al escribir el plan del período {name}",
        scope=scope,
        now=now,
    )
    if isinstance(reviewed, Resultado):
        return reviewed
    review, new_log = reviewed
    head = (
        f"plan del período {name} (desde {start.isoformat()}) en {target}"
        if text != existing or review is not None
        else f"el plan del período {name} ya estaba al día: {target}"
    )
    message = f"{head}. {_pending_note(text)}"
    if review is not None:
        message += f" Abrí el pendiente «{review_text}»."
    return Change(
        _merged(target, text, review, new_log),
        message,
        regenerate=review.regenerate if review else (),
    )


def _cadence_lines(
    texts: Mapping[str, str],
    scopes: Mapping[str, str | None],
    name: str,
    start: date,
    high: date,
    periods: tuple[str, ...],
    target: str,
    paths: Mapping[str, str],
) -> list[str]:
    """The cadences that emit a pending within the period, calendar ones and entering `name`."""
    lines: list[tuple[date, str]] = []
    for path, text in texts.items():
        for c in cadence.parse(text, path, scopes.get(path)):
            if "pendiente" not in c.emits.lower() or not c.text:
                continue
            due: list[date] = []
            schedule = cadence.parse_when(c.when)
            if isinstance(schedule, cadence.Schedule):
                due = [o.due for o in schedule.occurrences(start, high) if o.due <= high]
            elif schedule is None:
                event = cadence.parse_event(c.when, periods)
                if isinstance(event, cadence.Event) and event.period.lower() == name.lower():
                    due = [event.due(start)]
            if c.until is not None:
                due = [d for d in due if d <= c.until]
            where = f"; {c.scope}" if c.scope else ""
            lines += [
                (d, f"- «{c.name}»: {c.text} (vence {d.isoformat()}{where})") for d in due
            ]
    return [line for _, line in sorted(lines)]


def write_level_in_vault(
    vault: Path, *, level: str, ref: str | None, now: datetime
) -> Resultado:
    """`tuku assistant report --level`: the report of a month, quarter or year, and its review.

    Without `ref` it is the last unit of the level that ended before today. It summarizes the
    reports of the nearest lower level the book asks for in `reports`.
    """
    archive.archivar_en_vault(vault, now.date())
    state, _, _ = cadence.read_inputs(vault)
    unit = lv.parse_unit(level, ref) if ref else lv.last_finished(level, now.date())
    if isinstance(unit, Resultado):
        return unit
    log = _read(vault, LOG_FILE)
    folder = vault / core.REPORT_DIR
    files = {
        f"{core.REPORT_DIR}/{p.name}": archivo.leer(p) for p in sorted(folder.glob("*.md"))
    }
    items = lv.lowers(
        unit,
        lv.lower_level(level, reportes(vault)),
        files=files,
        spans=core.spans(log or ""),
        today=now.date(),
    )
    plan = plan_level(
        state,
        unit=unit,
        items=items,
        log=log,
        existing=files.get(unit.path),
        scope=ambito_por_defecto(vault),
        now=now,
    )
    return apply(vault, plan, today=now.date())


def write_in_vault(
    vault: Path,
    *,
    start: str | None,
    end: str | None,
    period_name: str | None,
    now: datetime,
    level: str = "período",
    ref: str | None = None,
) -> Resultado:
    """`tuku assistant report`: writes the report of a period and opens its review pending.

    Without a range it is the last closed period of `asistente/BITACORA.md`. The chapters that
    ask for judgment are left as `Por redactar.`; running it again rebuilds only the derived
    ones. With `level` (`mes`, `trimestre`, `año`) and `ref` (`--for`) it is the report of that
    calendar unit instead (`write_level_in_vault`); the options of a period do not go with it.
    """
    if level != "período":
        if start or end or period_name:
            return Resultado.rechazo(
                f"`--level {level}` no lleva `--from`, `--to` ni `--period`: "
                f"indica el {level} con `--for {lv.EXAMPLES[level]}`, o nada para el último "
                f"{level} terminado."
            )
        return write_level_in_vault(vault, level=level, ref=ref, now=now)
    if ref is not None:
        return Resultado.rechazo(
            "`--for` nombra un mes, un trimestre o un año: agrégale "
            "`--level mes`, `--level trimestre` o `--level año`."
        )
    archive.archivar_en_vault(vault, now.date())
    state, _, _ = cadence.read_inputs(vault)
    log = _read(vault, LOG_FILE)
    rng = core.report_range(
        log or "",
        period_mod.read(state.logbook),
        start=start,
        end=end,
        name=period_name,
        today=now.date(),
        periods=periodos(vault),
    )
    if isinstance(rng, Resultado):
        return rng
    target = core.report_path(rng.start, rng.name)
    items = [
        item
        for day, _, line, origin in context.registros_con_origen(vault, rng.start, now.date())
        if day <= rng.end and (item := core.item_of(day, line, origin, target)) is not None
    ]
    plan = plan_report(
        state,
        rng=rng,
        log=log,
        existing=_read(vault, target),
        items=items,
        scope=ambito_por_defecto(vault),
        now=now,
    )
    return apply(vault, plan, today=now.date())


def plan_in_vault(vault: Path, *, period_name: str | None, now: datetime) -> Resultado:
    """`tuku assistant plan`: the draft of the plan of the period that begins, and its review.

    Without a period it is the one in course. Where it ends comes from the period task that
    follows it in `asistente/TAREAS.md`, if there is one.
    """
    archive.archivar_en_vault(vault, now.date())
    state, texts, scopes = cadence.read_inputs(vault)
    log = _read(vault, LOG_FILE)
    periods = periodos(vault)
    span = core.plan_span(
        log or "",
        period_mod.read(state.logbook),
        name=period_name,
        today=now.date(),
        periods=periods,
    )
    if isinstance(span, Resultado):
        return span
    name, start, end = span
    if end is None:
        later = sorted(
            d - timedelta(days=1)
            for t in parse_tasks(_read(vault, TASKS_FILE) or "")
            if t.period is not None and (d := t.due_day()) is not None and d > start
        )
        end = later[0] if later else None
    plan = plan_plan(
        state,
        texts,
        scopes,
        name=name,
        start=start,
        end=end,
        log=log,
        existing=_read(vault, core.report_path(start, name)),
        periods=periods,
        window_days=ventana_de_dias(vault),
        scope=ambito_por_defecto(vault),
        now=now,
    )
    return apply(vault, plan, today=now.date())
