"""`tuku agents gate`: is there anything in a skill that needs a model today?

A gate runs without a model, before a session opens. It does the part of the skill that is
a rule, and prints what is left for judgment; if it prints nothing, no session opens. A
skill names its own in the `x-tuku-gate` of its `SKILL.md`, which may be any command that
follows the same contract. The worker also skips a gate that prints the same as the last
time the skill was done, so what must be looked at again every day carries the date.

**What it reads and writes:** `ronda-del-dia` runs `tuku agents day`; `revisar-cadencias`
runs `tuku agents cadences` and adds to `TAREAS.md` the rows `CADENCIAS_AGENTES.md` lacks;
`consolidar` and `radar` only read. **By hand:** follow the `SKILL.md`.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path

from tuku import (
    agent_schedule,
    agentic,
    agentic_core,
    cadence,
    context,
    entry,
    link,
    report_core,
    todo,
)
from tuku import period as period_mod
from tuku.agentic_core import TASKS_FILE
from tuku.config import inicio_del_dia, periodos, ritmo
from tuku.plan import Change, apply
from tuku.resultado import Resultado

#: Records of one scope in a day that are worth offering to join.
MANY = 3
_RADAR = re.compile(r"^(\d{4}-\d{2}-\d{2})-radar\.md$")


def _text(vault: Path, rel: str) -> str:
    return agentic._read(vault, rel, "") or ""


def _round(vault: Path, now: datetime) -> str:
    """The daily tick, and what it cannot decide by itself."""
    result = agentic.day_in_vault(vault, now=now)
    if not result.ok:
        return result.mensaje
    if now.time() < inicio_del_dia(vault):
        return ""
    lines = []
    # The first message of the day may have applied it already: the log is what tells.
    current = period_mod.read(_text(vault, "AHORA.md"))
    if report_core.since(_text(vault, agentic_core.LOG_FILE), current) == now.date():
        lines.append(
            f"Hoy {now.date()} empezó el período «{current}»: "
            "abre las cadencias de agentes de ese evento."
        )
    tasks = _text(vault, TASKS_FILE)
    # What is due for the other agents is about to be done; only the chat's can be forgotten.
    lines += [
        f"- {finding}"
        for finding in agentic_core.diagnose_tasks(
            tasks,
            now=now,
            day_starts=inicio_del_dia(vault),
            periods=periodos(vault),
            rhythm=bool(ritmo(vault)),
        )
        if not finding.startswith("vencida")
    ]
    lines += [
        f"- atrasada desde {t.due} (agente: asistente): {t.summary}"
        for t in agentic_core.due_rows(tasks, now=now, day_starts=inicio_del_dia(vault))
        if t.level == "asistente" and (day := t.due_day()) and day < now.date()
    ]
    return "\n".join(lines)


def _cadences(vault: Path, now: datetime) -> str:
    """Emits what has a date; leaves the cadences written in plain words."""
    emitted = agentic.emit_in_vault(vault, now=now)
    if not emitted.ok:
        return emitted.mensaje
    lines = [f"- {warning}" for warning in emitted.avisos]
    tasks, added, unknown = agent_schedule.missing(
        _text(vault, TASKS_FILE),
        _text(vault, cadence.ASSISTANT_FILE),
        now=now,
        day_starts=inicio_del_dia(vault),
    )
    if added:
        apply(vault, Change({TASKS_FILE: tasks}, "tareas agendadas."))
    lines += [
        f"- cadencia de agentes sin tarea futura: {c.level}, `{c.skill}`, «{c.when}»"
        for c in unknown
    ]
    _, texts, scopes = cadence.read_inputs(vault)
    for path, text in texts.items():
        for c in cadence.parse(text, path, scopes.get(path)):
            if c.until is not None and c.until < now.date():
                continue
            if "ningun" in c.emits.lower():
                continue
            if isinstance(cadence.parse_when(c.when), cadence.Schedule):
                continue
            # What a period opens, the tick opens when it begins.
            if isinstance(cadence.parse_event(c.when, periodos(vault)), cadence.Event):
                continue
            # Its condition may come true any day: with the date, it is never «the same».
            lines.append(
                f"- [{c.scope}] «{c.name}», evaluar hoy {now.date()}: {c.when}. Texto: {c.text}"
            )
    return "\n".join(lines)


def _merge(vault: Path, now: datetime) -> str:
    """The scopes with many records yesterday, or with the same one twice."""
    yesterday = now.date() - timedelta(days=1)
    counts: Counter[str] = Counter()
    bodies: Counter[tuple[str, str]] = Counter()
    for day, _, lines in context.registros_desde(vault, yesterday, now.date()):
        if day != yesterday:
            continue
        for m in filter(None, map(link.REGISTRO.match, lines)):
            scope = (link.nombre_de(m["ambito"]) if m["ambito"] else None) or ""
            counts[scope] += 1
            bodies[scope, entry._comparable(m["cuerpo"])] += 1
    repeated = {scope for (scope, _), n in bodies.items() if n > 1}
    return "\n".join(
        f"- {yesterday}, {scope or 'sin ámbito'}: {n} registros"
        for scope, n in counts.items()
        if n >= MANY or scope in repeated
    )


def _radar(vault: Path, now: datetime) -> str:
    """What happened since the last radar; nothing if today already has one."""
    folder = vault / "reportes" / "radar"
    days = [m[1] for p in folder.glob("*.md") if (m := _RADAR.match(p.name))]
    last = date.fromisoformat(max(days)) if days else now.date() - timedelta(days=7)
    today = now.date()
    if last >= today:
        return ""
    since = last + timedelta(days=1)
    records = sum(len(d[2]) for d in context.registros_desde(vault, since, today))
    late = [
        row.cuerpo
        for row in todo.filas(_text(vault, "PENDIENTES.md"))
        if last.isoformat() <= row.vence[:10] < today.isoformat()
    ]
    if not records and not late:
        return ""
    return f"Desde el {since}: {records} registros y {len(late)} pendientes que se atrasaron."


GATES: dict[str, Callable[[Path, datetime], str]] = {
    "ronda-del-dia": _round,
    "revisar-cadencias": _cadences,
    "consolidar": _merge,
    "radar": _radar,
}


def gate_in_vault(vault: Path, *, skill: str, now: datetime) -> Resultado:
    return Resultado.hecho(GATES[skill](vault, now))
