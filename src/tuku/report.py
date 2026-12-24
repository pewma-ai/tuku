"""Use cases of `plan`: the plan of a period and its review.

Each one reads the vault, hands the text to a planner and gives what it decided to
`plan.apply`. The planners are pure: they receive what was read and the clock (`now`).
Nothing here calls git: where a period starts and ends is read from `tuku/agents/BITACORA.md`.

**Closing backwards:** writing the plan opens, by itself, the pending `revisar el plan del
período X` for the author. It is opened once: if it is open, or the log says it was opened, it
is not opened again.

**What it reads and writes:** `reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md` (the plan
opens the file of the period; the CONTRALOR writes the report in it, by hand),
`tuku/agents/BITACORA.md` (what it opened), and what opening a pending touches (`AHORA.md`,
`PENDIENTES.md`, `reportes/bitacoras/`). It reads `tuku/agents/TAREAS.md`,
`CADENCIAS.md` and the
registers. **By hand:** see `report_core`.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, timedelta
from pathlib import Path

from tuku import archive, archivo, cadence, capitulos, todo, todo_core
from tuku import period as period_mod
from tuku import report_core as core
from tuku.agentic_core import LOG_FILE, TASKS_FILE, LogLine, add_log_lines, parse_tasks
from tuku.config import ambito_por_defecto, periodos, ventana_de_dias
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
    agent: str = "estratega",
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku agents plan`: the `Plan` chapter of the period and its review.

    The skeleton lists the open pendings dated within the period, the cadences that emit in
    it and what the previous period left late; the intention, what does not enter and the
    signals to watch wait as `Por redactar.`. A file that already has a `Plan` chapter is not
    touched, so what the agent wrote stays. The period runs to `end`, or `window_days` days
    from `start` if it is not known.
    """
    high = end if end is not None else start + timedelta(days=window_days - 1)
    target = core.report_path(start, high, name)
    ladder = todo_core.escalera_de(state.horizons)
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
            description=core.description_of(name, start, end),
            title=core.title_of(name, start, end),
            fresh={core.PLAN: plan_body},
            agent=agent,
            generated_at=now.date(),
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


def plan_in_vault(
    vault: Path, *, period_name: str | None, agent: str = "estratega", now: datetime
) -> Resultado:
    """`tuku agents plan`: the draft of the plan of the period that begins, and its review.

    Without a period it is the one in course. Where it ends comes from the period task that
    follows it in `tuku/agents/TAREAS.md`, if there is one.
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
    window_days = ventana_de_dias(vault)
    high = end if end is not None else start + timedelta(days=window_days - 1)
    plan = plan_plan(
        state,
        texts,
        scopes,
        name=name,
        start=start,
        end=end,
        log=log,
        existing=_read(vault, core.report_path(start, high, name)),
        periods=periods,
        window_days=window_days,
        scope=ambito_por_defecto(vault),
        agent=agent,
        now=now,
    )
    return apply(vault, plan, today=now.date())
