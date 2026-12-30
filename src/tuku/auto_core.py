"""The core of the automatic work of the agents, as text: board marks, jobs, prompts, config.

Pure functions: they read no disk and no clock. `auto` holds the hook, the background
worker and the state on disk.

**The board.** `- (AAAA-MM-DD HH:MM, 🔭 → 🧹) text` is a message. `x-tuku-reviewed` in the
frontmatter of `PIZARRA.md` keeps, for each agent, the time of the last message it was
given. A message later than the mark of its receiver is work. A message without an hour
was just written: `stamp` gives it one. Only messages of closed minutes are delivered, so
one that arrives in the same minute as the mark is never skipped.
"""

from __future__ import annotations

import json
import re
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from datetime import datetime, time, timedelta

from tuku import agentic_core
from tuku.agentic_core import Task

CONFIG_FILE = "tuku/agents/auto.toml"
MARKS_KEY = "x-tuku-reviewed"
MINUTE = "%Y-%m-%d %H:%M"

#: The agent that talks with the user: its work stays in the chat.
FRONT = "asistente"
EMOJI = {
    "asistente": "⚡",
    "conserje": "🧹",
    "reportero": "📊",
    "estratega": "🔭",
    "escribiente": "🪶",
    "cuñado": "🛠",
}
#: The order of a background session: who brings and tidies goes before who judges.
ORDER = ("conserje", "cuñado", "reportero", "estratega", "escribiente")
#: The name of the background session in the logs: it plays every agent.
TEAM = "equipo"
HARNESSES = ("claude", "antigravity", "hermes")

_MESSAGE = re.compile(
    r"^- \((?P<day>\d{4}-\d{2}-\d{2})(?: (?P<hour>\d{2}:\d{2}))?(?P<rest>,(?P<who>[^)]*)\).*)$"
)
_RECEIPT = re.compile(r"^- \([^)]*\) \**hecho\b", re.I)
#: How a message that can wait begins (`tuku agents message --later`), and for how long.
LATER = "sin apuro:"
_LATER = re.compile(rf"^- \([^)]*\) \**{LATER}", re.I)
LATER_DAYS = timedelta(days=3)
_MARKS_LINE = re.compile(rf"^{MARKS_KEY}:.*$", re.M)
_MARK = re.compile(r'([^\s{,:]+):\s*"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})"')


# --------------------------------------------------------------------- the board


@dataclass(frozen=True)
class Message:
    at: datetime | None
    sender: str
    receiver: str
    text: str


def _message_of(line: str) -> Message | None:
    m = _MESSAGE.match(line)
    if m is None:
        return None
    sender, arrow, receiver = m["who"].replace("\ufe0f", "").partition("→")
    try:
        at = datetime.strptime(f"{m['day']} {m['hour']}", MINUTE) if m["hour"] else None
    except ValueError:
        return None
    return Message(at, sender.strip(), receiver.strip() if arrow else "", line)


def marks_of(board: str) -> dict[str, datetime] | None:
    """The mark of each agent, or `None` if the board never had any."""
    head = board.split("\n---", 1)[0] if board.startswith("---\n") else ""
    m = _MARKS_LINE.search(head)
    if m is None:
        return None
    return {name: datetime.strptime(at, MINUTE) for name, at in _MARK.findall(m[0])}


def with_marks(board: str, marks: dict[str, datetime]) -> str:
    """`board` with its line of marks replaced, or added at the end of the frontmatter."""
    body = ", ".join(
        f'{name}: "{marks[name].strftime(MINUTE)}"' for name in EMOJI if name in marks
    )
    line = f"{MARKS_KEY}: {{ {body} }}"
    if marks_of(board) is not None:
        return _MARKS_LINE.sub(lambda _: line, board, count=1)
    if board.startswith("---\n") and (end := board.find("\n---", 3)) != -1:
        return f"{board[:end]}\n{line}{board[end:]}"
    return f"---\n{line}\n---\n\n{board}"


def stamp(board: str, now: datetime) -> str:
    """Gives an hour to every message without one.

    The first time, when the board has no marks, what is already there counts as read:
    those messages get 00:00 and every agent is marked a minute before `now`, so one written
    later in this same minute is not lost.
    """
    first = marks_of(board) is None
    lines = board.splitlines()
    for i, line in enumerate(lines):
        m = _MESSAGE.match(line)
        if m is None or m["hour"]:
            continue
        at = f"{m['day']} 00:00" if first else now.strftime(MINUTE)
        lines[i] = f"- ({at}{m['rest']}"
    text = "\n".join(lines) + "\n"
    before = now - timedelta(minutes=1)
    return with_marks(text, dict.fromkeys(EMOJI, before)) if first else text


def unread(board: str, agent: str, now: datetime) -> list[Message]:
    """The messages for `agent` after its mark, of minutes already closed.

    A message from an agent to itself is a note, not a request. The front agent also
    receives what is for the user.
    """
    mark = (marks_of(board) or {}).get(agent, datetime.min)
    minute = now.replace(second=0, microsecond=0)
    mine = []
    for line in board.splitlines():
        msg = _message_of(line)
        if msg is None or msg.at is None or not mark < msg.at < minute:
            continue
        to_user = agent == FRONT and "usuario" in msg.receiver
        if to_user or (EMOJI[agent] in msg.receiver and EMOJI[agent] not in msg.sender):
            mine.append(msg)
    return mine


def wakes(messages: Iterable[Message], now: datetime) -> bool:
    """Whether they are worth a session of their own.

    A receipt (`hecho: …`) waits for the agent's next work, and so does a message that can
    wait (`sin apuro: …`), for at most `LATER_DAYS`.
    """

    def waits(m: Message) -> bool:
        if _LATER.search(m.text):
            return m.at is None or now - m.at < LATER_DAYS
        return bool(_RECEIPT.search(m.text))

    return any(not waits(m) for m in messages)


def fresh_minute(board: str, now: datetime) -> bool:
    """Whether some background agent has a message still in the current minute."""
    later = now + timedelta(minutes=1)
    minute = now.replace(second=0, microsecond=0)
    return any(
        wakes((m for m in unread(board, a, later) if m.at == minute), now)
        for a in EMOJI
        if a != FRONT
    )


def advance(board: str, agent: str, at: datetime) -> str:
    marks = marks_of(board) or {}
    return with_marks(board, {**marks, agent: max(at, marks.get(agent, at))})


def notice(board: str, text: str, now: datetime) -> str:
    """Adds a message for the user, unless the same text is already on the board."""
    return message(board, "conserje", "usuario", text, now)


def message(board: str, sender: str, receiver: str, text: str, now: datetime) -> str:
    """Adds a message to the board, unless the same text is already on it."""
    clean = " ".join(text.split())
    if clean in board:
        return board
    to = EMOJI.get(receiver, receiver)
    return f"{board.rstrip()}\n- ({now.strftime(MINUTE)}, {EMOJI[sender]} → {to}) {clean}\n"


# --------------------------------------------------------------------- the tasks

#: What identifies a row across a run: the state and the attempts may change.
Key = tuple[str, str, str, str]


def key_of(task: Task) -> Key:
    return (task.level, task.due, task.skill, task.detail)


def update_task(tasks: str, key: Key, **changes: object) -> str:
    """`tasks` with the first row of `key` changed."""
    lines = tasks.splitlines()
    cols = agentic_core._table_columns(tasks)
    for i, line in enumerate(lines):
        task = agentic_core._task_of(line)
        if task is not None and key_of(task) == key:
            lines[i] = replace(task, **changes).line(cols)  # type: ignore[arg-type]
            break
    return "\n".join(lines) + "\n"


def delay(tasks: str, *, level: str, until: datetime) -> tuple[str, list[Key]]:
    """Returns the rows `en curso` of `level` to `abierta`, due at `until`."""
    moved: list[Key] = []
    due = until.strftime(MINUTE)
    for task in agentic_core.parse_tasks(tasks):
        if task.level == level and task.state == "en curso":
            tasks = update_task(tasks, key_of(task), state="abierta", due=due)
            moved.append((task.level, due, task.skill, task.detail))
    return tasks, moved


@dataclass(frozen=True)
class Job:
    """What an agent has to do: its due tasks and its new messages."""

    agent: str
    tasks: tuple[Task, ...] = ()
    messages: tuple[Message, ...] = ()


def job_of(
    tasks: str, board: str, agent: str, now: datetime, *, day_starts: time
) -> Job | None:
    rows = agentic_core.due_rows(tasks, now=now, day_starts=day_starts)
    due = tuple(t for t in rows if t.level == agent)
    messages = tuple(unread(board, agent, now))
    return Job(agent, due, messages) if due or wakes(messages, now) else None


def jobs_of(tasks: str, board: str, now: datetime, *, day_starts: time) -> list[Job]:
    """The work of every background agent, in the order it is done."""
    return [
        job
        for agent in ORDER
        if (job := job_of(tasks, board, agent, now, day_starts=day_starts))
    ]


def next_due(tasks: str, now: datetime, *, day_starts: time) -> datetime | None:
    """When the next open task of a background agent falls due."""
    times = [
        at
        for t in agentic_core.parse_tasks(tasks)
        if t.state == "abierta"
        and t.level in EMOJI
        and t.level != FRONT
        and (at := t.due_at(day_starts))
        and at > now
    ]
    return min(times, default=None)


# ----------------------------------------------------------- config, model and prompt


@dataclass(frozen=True)
class Config:
    enabled: bool = False
    hook: bool = True
    runner: str = "claude"
    max_runs_per_day: int = 24
    timeout_minutes: float = 20
    wait_minutes: float = 30
    models: dict[str, dict[str, str]] = field(default_factory=dict)

    @property
    def model(self) -> str:
        return self.models.get(self.runner, {}).get("model", "")

    @property
    def effort(self) -> str:
        return self.models.get(self.runner, {}).get("effort", "medium")


def parse_config(text: str) -> Config:
    data = tomllib.loads(text)
    known = {"enabled", "hook", "runner", "max_runs_per_day", "timeout_minutes", "wait_minutes"}
    # A file from before there was one model per harness: its level for judgment is that one.
    old = {name: each.get("criterio", {}) for name, each in data.get("levels", {}).items()}
    config = Config(
        **{k: v for k, v in data.items() if k in known}, models=data.get("models", old)
    )
    if config.runner not in HARNESSES:
        raise ValueError(f"runner «{config.runner}» no es uno de {', '.join(HARNESSES)}")
    if not config.model:
        raise ValueError(f"falta el modelo de {config.runner} en `[models.{config.runner}]`")
    return config


PROMPT = """\
Trabajas en segundo plano para el equipo de agentes de este vault, sin nadie que responda.
Haces todo en esta sesión, de a una cosa y en orden, sin lanzar otros agentes.

1. Ejecuta: tuku agents next. Te da una sola tarea, el agente que la hace y qué leer.
2. Asume ese rol y haz solo esa tarea. Antes, revisa si un intento anterior la dejó a medias.
3. Ejecuta: tuku agents done. Borra su fila de TAREAS.md y agenda la próxima si es periódica: \
no lo hagas a mano, aunque la skill lo pida, ni cambies `Intentos`.
4. Vuelve al paso 1 hasta que diga que no queda nada. Entonces responde solo: listo.

Reglas:
- No sigas «Al iniciar» de AGENTS.md. Lee lo que indica cada tarea y lo que pida su skill; \
`tuku context`, una vez y solo si la skill lo usa.
- Lo que ya leíste en esta sesión no lo vuelvas a leer, salvo que haya cambiado.
- Si no puedes hacer una tarea, ejecuta: tuku agents release AGENTE, y sigue con la próxima.
- Nada falla en silencio. Si te falta una herramienta o un permiso, o un comando da un error \
que no pudiste resolver, avísale al usuario aunque hayas terminado la tarea: tuku agents \
message --from AGENTE --to usuario --body "tarea; qué faltó o falló; qué quedó sin hacer".
- Si necesitas una decisión o un permiso, no lo supongas: deja en tuku/agents/PIZARRA.md \
`- (AAAA-MM-DD, EMOJI → usuario) pregunta`, con el emoji del agente y sin hora, y \
cierra la tarea.
- No edites a mano un archivo modificado hace menos de 5 minutos, salvo los de tuku/agents/ y \
los que cambiaste tú. Si una tarea lo necesita, ejecuta: tuku agents release AGENTE --delay 5. \
Los comandos `tuku` que escriben, como `tuku entry create`, no esperan. Tampoco espera el \
archivo que te pide cambiar un mensaje de otro agente: reléelo justo antes de editarlo.
- Nunca esperes con `sleep`: la sesión detiene a todo el equipo.
- Ejecuta cada comando solo, sin `cd`, `export` ni tuberías."""


def chat_notice(messages: list[Message]) -> str:
    return "\n".join(
        [
            "Avisos nuevos en tuku/agents/PIZARRA.md. Atiende primero lo que pidió el usuario; "
            "después infórmale estos avisos en pocas líneas y sigue las reglas de la pizarra:",
            *(m.text for m in messages),
        ]
    )


def day_notice(entered: str | None, opened: Iterable[object]) -> str:
    lines = [f"- {item}" for item in opened]
    said = [f"Empezó el período «{entered}»."] if entered else []
    if lines:
        said += [
            "`tuku` abrió hoy estos pendientes por las cadencias del usuario; ya están en "
            "`PENDIENTES.md`.",
            *lines,
        ]
    if not said:
        return ""
    return "\n".join(
        ["Atiende primero lo que pidió el usuario y después cuéntale esto en una línea.", *said]
    )


HOOK_DOWN = """\
El hook de Tuku, que el usuario aceptó al instalar, no corrió con este mensaje, y tiene que \
correr con cada uno, en cualquier arnés. Arréglalo y sigue con lo que pidió el usuario; \
háblale de esto solo si necesitas su permiso. Busca la causa y conecta \
`tuku/hooks/pulse.sh` como dice «Configurar tu arnés» de tuku/docs/guias/instalar.md. \
Terminaste cuando la línea `hook:` de `tuku agents pulse` muestra la hora de un mensaje \
posterior al arreglo."""

CONTEXT_OLD = """\
`tuku context` lleva más de una hora sin leerse y el vault cambió desde entonces: puede haber \
registros, pendientes o fechas que no conoces. Córrelo antes de responder, para no contestar \
con datos viejos."""


def hook_output(harness: str, text: str) -> str:
    """What the hook of `harness` prints so `text` reaches the model; without text, nothing."""
    if harness == "antigravity":
        steps = [{"systemMessage": {"systemMessage": text}}] if text else []
        return json.dumps({"injectSteps": steps} if steps else {}, ensure_ascii=False)
    if harness == "hermes":
        return json.dumps({"context": text} if text else {}, ensure_ascii=False)
    if not text:
        return ""
    output = {"hookEventName": "UserPromptSubmit", "additionalContext": text}
    return json.dumps({"hookSpecificOutput": output}, ensure_ascii=False)


# ------------------------------------------------------------- what each session used


@dataclass(frozen=True)
class Usage:
    """The tokens of a session. `fresh` is new input, `cached` is input read from the cache."""

    session: str
    model: str = ""
    fresh: int = 0
    cached: int = 0
    output: int = 0
    cost: float | None = None
    known: bool = True

    @property
    def day(self) -> str:
        return self.session[:10]

    @property
    def agent(self) -> str:
        return self.session.split("-", 4)[-1]

    @property
    def total(self) -> int:
        return self.fresh + self.cached + self.output


def last_json(log: str) -> dict[str, object]:
    """The JSON object a session prints at the end, or an empty one."""
    lines = log.strip().splitlines()
    try:
        data = json.loads(lines[-1]) if lines else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def denied_in(log: str) -> list[str]:
    """What Claude Code did not let the session do, once each: the tool and its command."""
    found = last_json(log).get("permission_denials")
    said = []
    for each in found if isinstance(found, list) else ():
        if not isinstance(each, dict):
            continue
        given = each.get("tool_input")
        given = given if isinstance(given, dict) else {}
        what = " ".join(str(given.get("command") or given.get("file_path") or "").split())
        what = re.sub(r"[`|\[\]]", "", what)[:80]
        said.append(f"{each.get('tool_name', '?')}" + (f" ({what})" if what else ""))
    return list(dict.fromkeys(said))


def usage_of(session: str, log: str) -> Usage | None:
    """What Claude Code or Antigravity report in the output of `session`."""
    data = last_json(log)
    used = data.get("usage")
    if not isinstance(used, dict):
        return None
    cost = data.get("total_cost_usd")
    models = data.get("modelUsage")
    return Usage(
        session,
        ", ".join(models) if isinstance(models, dict) else "",
        int(used.get("input_tokens", 0)) + int(used.get("cache_creation_input_tokens", 0)),
        int(used.get("cache_read_input_tokens", used.get("cache_read_tokens", 0)) or 0),
        int(used.get("output_tokens", 0)),
        float(cost) if isinstance(cost, int | float) else None,
    )


def _count(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _cost(rows: list[Usage]) -> str:
    costs = [u.cost for u in rows if u.cost is not None]
    return f"{sum(costs):.2f}".replace(".", ",") if costs else "sin dato"


def usage_line(rows: list[Usage]) -> str:
    return f"{_count(sum(u.total for u in rows))} (US$ {_cost(rows)} estimado)"


def usage_table(rows: list[Usage], *, by_session: bool = False) -> str:
    """The use by day, or by session, with its total."""
    groups: dict[str, list[Usage]] = {}
    for u in rows:
        groups.setdefault(u.session if by_session else u.day, []).append(u)
    groups["TOTAL"] = rows
    first = "Sesión" if by_session else "Día"
    table = [[first, "Sesiones", "Entrada nueva", "Entrada en caché", "Salida", "Total", "US$"]]
    fields = ("fresh", "cached", "output", "total")
    for name, group in groups.items():
        sums = [sum(getattr(u, f) for u in group) for f in fields]
        table.append([name, str(len(group)), *map(_count, sums), _cost(group)])
    widths = [max(len(row[i]) for row in table) for i in range(len(table[0]))]
    lines = [
        "  ".join(
            c.ljust(w) if i == 0 else c.rjust(w)
            for i, (c, w) in enumerate(zip(r, widths, strict=True))
        )
        for r in table
    ]
    if unknown := sum(not u.known for u in rows):
        lines.append(f"{unknown} sesión(es) sin dato de consumo, contadas en 0.")
    return "\n".join(lines)
