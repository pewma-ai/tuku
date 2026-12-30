"""The automatic work of the agents: the hook, the background worker and its state.

`pulse` runs in a hook of the harness, on every message of the user. It uses no model. The
first one of each day changes the period and opens the pendings of the user's cadences
(`start_day`), even with the automatic work off: those are rules and cost nothing. Then, if
it is on and an agent has a due task or a new message, it leaves `work` running and returns.
`work` passes each task through its gate, without a model, and opens one session for whatever
is left of every agent. The session does it in order, one thing at a time: `tuku agents next`
hands it a task and `tuku agents done` closes it, so a session that dies only costs the task
it was doing.

**What it reads and writes:** `tuku/agents/auto.toml` (reads), `TAREAS.md`, `PIZARRA.md`,
and `tuku/.runs/`: the lock, the state, one log per session, kept 7 days, the tokens of each
one in `usage.jsonl`, kept for good, and in `day` the last day started. The hook touches
`<vault>_hook` in the temporary folder of the system, at most every five minutes; inside, it
says when the chat last read `tuku context` and the hash of what it said. What
`start_day` does is written by `agentic.tick_in_vault` and `emission_in_vault`. The lock is
held by the operating system for the life of the process, so a dead worker never leaves it.

**Gates.** A `SKILL.md` may declare `x-tuku-gate`, a command that prints what needs a model;
if it prints nothing, or the same as the last time the skill was done, the task is closed
without a session. A gate that fails lets the task through. With `x-tuku-enabled: false`
the skill never opens one.

**Success is checked in the vault, not in the exit code.** The file named by `TUKU_RUN`
holds the queue of the session and what became of each task: if nothing was asked of it,
and with an error, the session never opened.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from tuku import (
    agent_schedule,
    agentic,
    agentic_core,
    archivo,
    auto_core,
    cadence,
    context,
    period,
)
from tuku.agentic_core import BOARD_FILE, MAX_ATTEMPTS, TASKS_FILE, Task
from tuku.auto_core import FRONT, Config, Job, Key, Usage
from tuku.cadence import ASSISTANT_FILE
from tuku.config import inicio_del_dia, periodos, ritmo
from tuku.resultado import Resultado

RUN_VAR = "TUKU_RUN"
#: Set by `tuku/hooks/pulse.sh`: the harness ran it, and not an agent by hand.
HOOK_VAR = "TUKU_HOOK"
#: A mark younger than this is not touched again: a busy chat writes it once in a while.
HOOK_RENEW = timedelta(minutes=5)
#: Older than this, the hook is down. It leaves an agent, which calls `pulse --hook` when it
#: starts, at least five minutes since the message that woke it.
HOOK_FRESH = timedelta(minutes=10)
#: The chat reads `tuku context` again after this long, if it changed.
CONTEXT_FRESH = timedelta(hours=1)
RUNS = "tuku/.runs"
KEEP_DAYS = 7
#: Minutes before trying again a session that did not open; after the last one, it pauses.
OPEN_RETRIES = (5, 15, 60)
#: Minutes an agent waits after a failed session.
FAILED_WAIT = 5
#: Times a task may be put off because a file is being edited.
MAX_DELAYS = 6
#: Seconds a gate may take, and what of its output reaches the session.
GATE_SECONDS = 60
GATE_CHARS = 3000
#: The skill whose gate also applies a change of period, which has no skill of its own.
ROUND = "ronda-del-dia"

Clock = Callable[[], datetime]


# ------------------------------------------------------------------ files and state


def _runs(vault: Path) -> Path:
    folder = vault / RUNS
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _text(vault: Path, rel: str) -> str:
    path = vault / rel
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _change(vault: Path, rel: str, edit: Callable[[str], str]) -> None:
    """Edits a file of the vault, trying again if another program changed it meanwhile."""

    def once() -> None:
        path = vault / rel
        if path.is_file() and (new := edit(old := archivo.leer(path))) != old:
            archivo.escribir(path, new)

    archivo.con_reintentos(once)


def load_config(vault: Path) -> Config:
    text = _text(vault, auto_core.CONFIG_FILE)
    return auto_core.parse_config(text) if text else Config()


def load_state(vault: Path) -> dict[str, Any]:
    try:
        data = json.loads((_runs(vault) / "state.json").read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except FileNotFoundError, ValueError:
        return {}


def save_state(vault: Path, state: dict[str, Any]) -> None:
    archivo.escribir(
        _runs(vault) / "state.json", json.dumps(state, ensure_ascii=False, indent=2) + "\n"
    )


@contextmanager
def lock(vault: Path) -> Iterator[bool]:
    """Yields whether this process got the only turn of the vault."""
    with (_runs(vault) / "lock").open("a+") as f:
        try:
            if os.name == "nt":
                import msvcrt

                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)  # type: ignore[attr-defined]
            else:
                import fcntl

                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
            return
        yield True


def _notify(vault: Path, text: str, now: datetime) -> None:
    _change(vault, BOARD_FILE, lambda board: auto_core.notice(board, text, now))


# ------------------------------------------------------- the marks a session leaves


def _run_data() -> dict[str, Any] | None:
    """What the session of this process knows of itself, or `None` outside of one."""
    if not (name := os.environ.get(RUN_VAR)):
        return None
    try:
        data = json.loads(Path(name).read_text(encoding="utf-8"))
    except FileNotFoundError, ValueError:
        data = {}
    empty: dict[str, Any] = {"queue": [], "closed": [], "failed": [], "delayed": []}
    return {**empty, "opened": False, "current": None, **data}


def _save_run(data: dict[str, Any]) -> None:
    Path(os.environ[RUN_VAR]).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def mark_open() -> None:
    """Leaves in the file of `TUKU_RUN` that the session opened and may run `tuku`."""
    if (data := _run_data()) is not None:
        _save_run({**data, "opened": True})


def in_session() -> bool:
    return bool(os.environ.get(RUN_VAR))


def close_task(vault: Path, task: Task, now: datetime) -> datetime | None:
    """Takes `task` out of `TAREAS.md` and writes its next row; returns when that is due."""
    cadences, start = _text(vault, ASSISTANT_FILE), inicio_del_dia(vault)
    at: datetime | None = None

    def edit(tasks: str) -> str:
        nonlocal at
        tasks, at = agent_schedule.close(tasks, cadences, task, now=now, day_starts=start)
        return tasks

    _change(vault, TASKS_FILE, edit)
    return at


def _task_of_key(key: list[str]) -> Task:
    level, due, skill, detail = key
    return Task("en curso", due, level, 0, detail, skill)


_ONLY_INSIDE = Resultado.rechazo(
    "solo funciona dentro de una sesión de `tuku agents work`. En una conversación, toma tus "
    "tareas con `tuku agents take AGENTE` y cierra cada una con `tuku agents done AGENTE`."
)


def _done_in_chat(vault: Path, level: str | None, match: str, now: datetime) -> Resultado:
    """Closes one task `level` took with `take`, chosen by a fragment of its skill or detail."""
    if level is None:
        return Resultado.rechazo("di de quién es la tarea: `tuku agents done AGENTE`.")
    rows = [
        task
        for task in agentic_core.parse_tasks(_text(vault, TASKS_FILE))
        if task.level == level and task.state == "en curso"
    ]
    found = [t for t in rows if match.casefold() in t.summary.casefold()]
    if not found:
        return Resultado.rechazo(
            f"{level} no tiene una tarea en curso que diga «{match}»."
            if match
            else f"{level} no tiene tareas en curso: tómalas con `tuku agents take {level}`."
        )
    if len(found) > 1:
        names = "; ".join(t.summary for t in found)
        return Resultado.rechazo(f"hay {len(found)} en curso ({names}): elige con `--match`.")
    at = close_task(vault, found[0], now)
    then = f"; la próxima vence {at:%Y-%m-%d %H:%M}." if at else "."
    return Resultado.hecho(f"tarea cerrada: {found[0].summary}{then}")


def next_in_vault(vault: Path) -> Resultado:
    """`tuku agents next`: hands the session its next task or messages, and nothing else."""
    if (data := _run_data()) is None:
        return _ONLY_INSIDE
    data["opened"] = True
    if data["current"]:
        _save_run(data)
        return Resultado.rechazo(
            "queda una tarea sin cerrar. Ciérrala con `tuku agents done` o devuélvela con "
            f"`tuku agents release {data['current']['agent']}`."
        )
    while data["queue"]:
        item = data["queue"].pop(0)
        if key := item["key"]:
            rows = agentic_core.parse_tasks(_text(vault, TASKS_FILE))
            row = next((t for t in rows if auto_core.key_of(t) == tuple(key)), None)
            # Its own gate may have taken the row out: a change of period does.
            if row.state != "abierta" if row else not item["gate"]:
                continue
            _change(
                vault,
                TASKS_FILE,
                lambda tasks, k=tuple(key): auto_core.update_task(  # type: ignore[misc]
                    tasks, k, state="en curso"
                ),
            )
        data["current"] = item
        _save_run(data)
        left = f"\n\nDespués quedan {n}." if (n := len(data["queue"])) else ""
        return Resultado.hecho(item["text"] + left)
    _save_run(data)
    return Resultado.hecho("no queda nada. Termina la sesión.")


def done_in_vault(
    vault: Path, *, now: datetime, level: str | None = None, match: str = ""
) -> Resultado:
    """`tuku agents done`: closes what `next` handed out or, in a chat, what `take` did."""
    if (data := _run_data()) is None:
        return _done_in_chat(vault, level, match, now)
    if not (item := data["current"]):
        return Resultado.rechazo("no hay una tarea en curso. Pide una con `tuku agents next`.")
    said = "mensajes leídos."
    if item["key"]:
        at = close_task(vault, _task_of_key(item["key"]), now)
        said = "tarea cerrada" + (f"; la próxima vence {at:%Y-%m-%d %H:%M}." if at else ".")
    else:
        until = datetime.strptime(item["until"], auto_core.MINUTE)
        _change(vault, BOARD_FILE, lambda b: auto_core.advance(b, item["agent"], until))
    data["closed"].append(item)
    data["current"] = None
    _save_run(data)
    return Resultado.hecho(f"{said} Sigue con `tuku agents next`.")


def release_in_vault(vault: Path, *, level: str) -> Resultado:
    """`tuku agents release`; in a session, what it was doing counts as not done."""
    result = agentic.release_in_vault(vault, level=level)
    data = _run_data()
    if data and data["current"] and data["current"]["agent"] == level:
        data["failed"].append(data["current"])
        data["current"] = None
        _save_run(data)
    return result


def delay_in_vault(vault: Path, *, level: str, minutes: int, now: datetime) -> Resultado:
    """`tuku agents release --delay`: gives the tasks back, due in some minutes."""
    path = vault / TASKS_FILE
    if not path.is_file():
        return Resultado.hecho("sin tareas en curso que postergar.")
    # A minute more: `Vence` has no seconds, and the wait must not be shorter than asked.
    until = now + timedelta(minutes=minutes + (1 if now.second else 0))
    text, moved = auto_core.delay(archivo.leer(path), level=level, until=until)
    if not moved:
        return Resultado.hecho("sin tareas en curso que postergar.")
    archivo.escribir(path, text)
    if data := _run_data():
        data["delayed"] += [list(key) for key in moved]
        if data["current"] and data["current"]["agent"] == level:
            data["current"] = None
        _save_run(data)
    return Resultado.hecho(
        f"{level}: {len(moved)} tarea(s) para las {until.strftime('%H:%M')}."
    )


# ------------------------------------------------------------------------- the hook


def _spawn(vault: Path) -> None:
    """Leaves the worker running on its own: it outlives the hook and the chat."""
    options: dict[str, Any] = (
        {"creationflags": 0x00000208}  # new process group, detached
        if os.name == "nt"
        else {"start_new_session": True}
    )
    with (_runs(vault) / "worker.log").open("a") as log:
        subprocess.Popen(
            [sys.executable, "-m", "tuku.cli", "agents", "work", "--vault", str(vault)],
            cwd=vault,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=log,
            **options,
        )


def _has_work(vault: Path, now: datetime) -> bool:
    tasks, board = _text(vault, TASKS_FILE), _text(vault, BOARD_FILE)
    return auto_core.fresh_minute(board, now) or bool(
        auto_core.jobs_of(tasks, board, now, day_starts=inicio_del_dia(vault))
    )


def start_day(vault: Path, *, now: datetime) -> str:
    """Once a day, the period and the cadences of the user. Returns what the chat has to know.

    Every agent calls it when it starts (`tuku agents take`), for the harnesses without a hook.
    The day begins at `day_starts`, and is noted after it works, so a failure is tried again on
    the next message.
    """
    mark, today = _runs(vault) / "day", now.date().isoformat()
    if in_session() or now.time() < inicio_del_dia(vault):
        return ""
    if mark.is_file() and mark.read_text(encoding="utf-8").strip() == today:
        return ""
    if not (periodos(vault) or cadence.files(vault)):
        return ""
    before = period.read(_text(vault, "AHORA.md"))
    result, entered = agentic.tick_in_vault(vault, now=now)
    if not result.ok:
        return result.mensaje
    opened = entered.opened
    if cadence.files(vault):
        result, emission = agentic.emission_in_vault(vault, now=now)
        if not result.ok:
            return result.mensaje
        opened += emission.opened
    archivo.escribir(mark, today + "\n")
    current = period.read(_text(vault, "AHORA.md"))
    starts = ritmo(vault)
    # The weekly round goes without saying: only what breaks it is news.
    weekly = period.governs(starts, before) and period.governs(starts, current)
    news = current if current != before and not weekly else None
    return auto_core.day_notice(news, opened)


def pulse(
    vault: Path,
    *,
    now: datetime,
    chat: bool = False,
    spawn: Callable[[Path], None] = _spawn,
) -> str:
    """One look at the vault. Returns what the chat has to know, usually nothing.

    `chat` delivers the notices for the user, which moves the mark of the front agent.
    Inside a background session it does nothing: its own hooks must not open another.
    """
    if in_session():
        return ""
    news_of_day = start_day(vault, now=now)
    if not load_config(vault).enabled:
        return news_of_day
    _change(vault, BOARD_FILE, lambda board: auto_core.stamp(board, now))
    text = ""
    if chat and (news := auto_core.unread(_text(vault, BOARD_FILE), FRONT, now)):
        last = max(m.at for m in news if m.at)
        _change(vault, BOARD_FILE, lambda board: auto_core.advance(board, FRONT, last))
        text = auto_core.chat_notice(news)
    if not load_state(vault).get("paused") and _has_work(vault, now):
        with lock(vault) as free:
            pass
        if free:
            spawn(vault)
    return "\n\n".join(filter(None, (news_of_day, text)))


def _hook_mark(vault: Path) -> Path:
    return Path(tempfile.gettempdir()) / f"{vault.resolve().name}_hook"


def _hook_ran(vault: Path) -> datetime | None:
    """When the harness last ran the hook, by the clock and not by `TUKU_NOW`."""
    try:
        at = _hook_mark(vault).stat().st_mtime
    except FileNotFoundError:
        return None
    return datetime.fromtimestamp(at) if at else None  # 0: only `context_shown` wrote it


def _hook_older(vault: Path, age: timedelta) -> bool:
    ran = _hook_ran(vault)
    return ran is None or datetime.now() - ran > age


def _hook_down(vault: Path) -> bool:
    """Whether an agent called `pulse --hook` by hand and the harness had not just done it."""
    if os.environ.get(HOOK_VAR) or in_session() or not load_config(vault).hook:
        return False
    return _hook_older(vault, HOOK_FRESH)


def _context_print(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def context_shown(vault: Path, text: str) -> None:
    """Notes that the chat read `text`, without passing for a run of the hook."""
    if not in_session():
        _note_context(vault, _context_print(text))


def _note_context(vault: Path, print_: str) -> None:
    mark = _hook_mark(vault)
    with suppress(OSError):
        ran = mark.stat().st_mtime_ns if mark.exists() else 0
        at = datetime.now().isoformat(timespec="seconds")
        mark.write_text(f"{at} {print_}", encoding="utf-8")
        os.utime(mark, ns=(ran, ran))


def _context_old(vault: Path, now: datetime) -> bool:
    """Whether the chat has not read `tuku context` in an hour, and it says something else.

    It compares the text and not the dates of the files: `tuku` keeps the date of what it
    derives, and a new day moves the window of records with no file touched.
    """
    print_ = ""
    with suppress(OSError, ValueError):
        at, print_ = _hook_mark(vault).read_text(encoding="utf-8").split()
        if datetime.now() - datetime.fromisoformat(at) <= CONTEXT_FRESH:
            return False
    if print_ != _context_print(context.del_vault(vault, now=now).mensaje):
        return True
    _note_context(vault, print_)
    return False


def hook(vault: Path, *, harness: str, payload: str, now: datetime) -> str:
    """`pulse` as the hook of `harness`: reads its JSON and answers in its format."""
    try:
        data = json.loads(payload) if payload.strip() else {}
    except ValueError:
        data = {}
    # Antigravity calls the hook before every call to the model, not once per message.
    if harness == "antigravity" and data.get("invocationNum", 0) != 0:
        return auto_core.hook_output(harness, "")
    # The hook of Hermes belongs to a profile: it may fire for another folder.
    if (
        harness == "hermes"
        and (cwd := data.get("cwd"))
        and not Path(cwd).resolve().is_relative_to(vault.resolve())
    ):
        return auto_core.hook_output(harness, "")
    by_harness = bool(os.environ.get(HOOK_VAR))
    if by_harness and _hook_older(vault, HOOK_RENEW):
        with suppress(OSError):  # without the mark, the message still gets its pulse
            _hook_mark(vault).touch()
    said = [pulse(vault, now=now, chat=True)]
    if _hook_down(vault):
        said.append(auto_core.HOOK_DOWN)
    if by_harness and not in_session() and _context_old(vault, now):
        said.append(auto_core.CONTEXT_OLD)  # after `pulse`, which may open pendings
    return auto_core.hook_output(harness, "\n\n".join(filter(None, said)))


# ------------------------------------------------------------------ opening a session


@dataclass(frozen=True)
class Session:
    code: int | None  # None: it never started or was closed for taking too long
    run: dict[str, Any]  # its queue, and what became of each part
    error: str

    @property
    def opened(self) -> bool:
        return bool(self.run.get("opened"))


def _skill_meta(vault: Path, agent: str, skill: str) -> dict[str, Any]:
    if not skill:
        return {}
    text = _text(vault, f"tuku/agents/{agent}/skills/{skill.strip('`')}/SKILL.md")
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}
    try:
        meta = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return {}
    return meta if isinstance(meta, dict) else {}


def run_gate(vault: Path, command: str) -> str | None:
    """What the gate prints, or `None` if it could not say: then the task goes through."""
    argv = shlex.split(command)
    if argv[:1] == ["tuku"]:
        argv = [sys.executable, "-m", "tuku.cli", *argv[1:]]
    try:
        done = subprocess.run(
            argv,
            cwd=vault,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=GATE_SECONDS,
            check=False,
        )
    except OSError, ValueError, subprocess.TimeoutExpired:
        return None
    return done.stdout.decode("utf-8", "replace").strip() if done.returncode == 0 else None


#: Only for a skill with `web: true`, a task without a skill or a message of the board.
WEB_TOOLS = ("WebSearch", "WebFetch")


def _claude(vault: Path, config: Config, metas: list[dict[str, Any]]) -> list[str]:
    """Only reads, edits the vault and runs `tuku`, plus what each skill declares.

    The session starts with just these tools: the definitions of all the others weigh
    three times as much as everything it needs to begin.
    """
    root = f"/{vault.resolve().as_posix()}"
    allow = ["Bash(tuku *)", f"Read({root}/**)", f"Edit({root}/**)", "Glob", "Grep"]
    for meta in metas:
        allow += [f"Read(/{path}/**)" for path in meta.get("reads") or []]
        allow += [f"Bash({command})" for command in meta.get("x-tuku-commands") or []]
    tools = ["Bash", "Read", "Edit", "Write", "Glob", "Grep"]
    if any(meta.get("web") is True for meta in metas):
        tools += WEB_TOOLS
        allow += WEB_TOOLS
    protected = (
        ".claude/**",
        ".agents/**",
        ".hermes/**",
        "tuku/src/**",
        "tuku/hooks/**",
        "tuku/.runs/**",
        auto_core.CONFIG_FILE,
        "**/AGENTS.md",
        "**/SKILL.md",
        "reportes/bitacoras/**",
    )
    return [
        *("--model", config.model, "--effort", config.effort),
        *("--permission-mode", "dontAsk", "--setting-sources", "project"),
        *("--strict-mcp-config", "--no-session-persistence", "--output-format", "json"),
        *("--tools", ",".join(tools)),
        *("--allowedTools", *dict.fromkeys(allow)),
        *("--disallowedTools", *(f"Edit({root}/{path})" for path in protected)),
    ]


def command(vault: Path, config: Config, text: str, metas: list[dict[str, Any]]) -> list[str]:
    model = config.model
    if config.runner == "claude":
        return ["claude", "-p", text, *_claude(vault, config, metas)]
    if config.runner == "antigravity":
        options = ["--model", model, "--mode", "accept-edits", "--output-format", "json"]
        return ["agy", "-p", text, *options]
    profile = re.sub(r"[^a-z0-9_-]+", "-", vault.resolve().name.lower())
    call = ["hermes", "-p", profile, "chat", "-q", text, "--oneshot", "-Q"]
    return [*call, "--in", str(vault), "-m", model, "--reasoning", config.effort]


def _close(process: subprocess.Popen[bytes]) -> None:
    """Ends the session and whatever it left running."""
    for sig in (signal.SIGTERM, getattr(signal, "SIGKILL", signal.SIGTERM)):
        try:
            if os.name == "nt":
                process.kill()
            else:
                os.killpg(process.pid, sig)
            process.wait(timeout=10)
            return
        except ProcessLookupError:
            return
        except subprocess.TimeoutExpired:
            continue


def _why(log: str) -> str:
    """One short line of the output that says what failed."""
    data = auto_core.last_json(log)
    log = str(data.get("result") or data.get("response") or log)
    lines = [line.strip() for line in log.splitlines() if line.strip()]
    chosen = next((s for s in lines if "error" in s.lower()), lines[0] if lines else "")
    return re.sub(r"[`|\[\]]", "", chosen)[:160] or "sin mensaje de error"


def _wait_for(process: subprocess.Popen[bytes], mark: Path, minutes: float) -> int | None:
    """Its exit code, or `None` if `minutes` pass without it closing or taking a task."""
    seen, since = mark.stat().st_mtime_ns, time.monotonic()
    while (left := since + minutes * 60 - time.monotonic()) > 0:
        try:
            return process.wait(timeout=min(left, 5))
        except subprocess.TimeoutExpired:
            if (now := mark.stat().st_mtime_ns) != seen:
                seen, since = now, time.monotonic()
    return None


def open_session(
    argv: list[str],
    vault: Path,
    *,
    name: str,
    minutes: float,
    queue: list[dict[str, Any]] | None = None,
) -> Session:
    runs = _runs(vault)
    mark, log = runs / f"{name}.json", runs / f"{name}.log"
    mark.write_text(json.dumps({"queue": queue or []}, ensure_ascii=False), encoding="utf-8")
    # Claude Code keeps its cache for an hour, which costs more to write; a session of
    # these never stops for five minutes.
    env = {**os.environ, RUN_VAR: str(mark), "FORCE_PROMPT_CACHING_5M": "1"}
    code: int | None = None
    error = ""
    with log.open("wb") as out:
        try:
            process = subprocess.Popen(
                argv,
                cwd=vault,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=subprocess.STDOUT,
                start_new_session=os.name != "nt",
            )
        except OSError as e:
            error = f"no pude ejecutar {argv[0]}: {e.strerror}"
        else:
            code = _wait_for(process, mark, minutes)
            if code is None:
                _close(process)
                error = f"pasó {minutes:g} minutos en una tarea"
    if code:
        error = _why(log.read_text(encoding="utf-8", errors="replace"))
    try:
        run = json.loads(mark.read_text(encoding="utf-8"))
    except FileNotFoundError, ValueError:
        run = {}
    mark.unlink(missing_ok=True)
    return Session(code, run, error)


# ------------------------------------------------------------- what each session used


def load_usage(vault: Path) -> list[Usage]:
    """Every session on record, once each and in order."""
    path = _runs(vault) / "usage.jsonl"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    rows = [Usage(**json.loads(line)) for line in text.splitlines() if line.strip()]
    return sorted({u.session: u for u in rows}.values(), key=lambda u: u.session)


def record_usage(vault: Path, *, finished: str | None = None) -> None:
    """Notes the tokens of the sessions whose log is not on record yet.

    `finished` names one that ended: if its output says nothing, that is noted too.
    """
    known = {u.session for u in load_usage(vault)}
    new = []
    for path in sorted(_runs(vault).glob("20*.log")):
        if path.stem in known:
            continue
        used = auto_core.usage_of(path.stem, path.read_text(encoding="utf-8", errors="replace"))
        if used is None and path.stem == finished:
            used = Usage(path.stem, known=False)
        if used is not None:
            new.append(json.dumps(asdict(used), ensure_ascii=False) + "\n")
    if new:
        with (_runs(vault) / "usage.jsonl").open("a", encoding="utf-8") as f:
            f.write("".join(new))


def usage_in_vault(vault: Path, *, days: int, by_session: bool, now: datetime) -> Resultado:
    record_usage(vault)
    since = (now.date() - timedelta(days=max(days, 1) - 1)).isoformat()
    rows = [u for u in load_usage(vault) if u.day >= since]
    if not rows:
        return Resultado.hecho(f"sin sesiones automáticas desde {since}.")
    table = auto_core.usage_table(rows, by_session=by_session)
    return Resultado.hecho(f"sesiones automáticas desde {since}\n\n{table}")


# ----------------------------------------------------------------------- the worker


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _skill_of(task: Task) -> str:
    return task.skill.strip("`") or (ROUND if task.period else "")


def _name_of(task: Task) -> str:
    """What names a task in the state: the same one, whatever its date."""
    return json.dumps([task.level, task.skill, task.detail], ensure_ascii=False)


#: Every how many seconds a waiting worker looks whether something arrived.
NAP = 5.0


class Worker:
    """Does the work of the vault, one session at a time, until there is none."""

    def __init__(
        self,
        vault: Path,
        clock: Clock,
        *,
        sleep: Callable[[float], None] = time.sleep,
        build: Callable[..., list[str]] = command,
    ) -> None:
        self.vault, self.clock, self.sleep, self.build = vault, clock, sleep, build
        self.nap = self._nap if sleep is time.sleep else sleep
        self.state = load_state(vault)

    def run(self) -> None:
        with lock(self.vault) as mine:
            if not mine:
                return
            self.state = load_state(self.vault)
            self._recover()
            self._prune()
            while self._step():
                pass

    # -- one turn

    def _step(self) -> bool:
        config = load_config(self.vault)
        if not config.enabled or self.state.get("paused"):
            return False
        now = self.clock()
        _change(self.vault, BOARD_FILE, lambda board: auto_core.stamp(board, now))
        jobs = self._jobs(now)
        if not jobs:
            return self._wait(now, config)
        queue, metas = self._queue(jobs, now)
        if not queue:
            return True  # the gates closed everything: look again
        today = now.date().isoformat()
        done = self.state.get("runs", {}).get(today, 0)
        if done >= config.max_runs_per_day:
            _notify(
                self.vault,
                f"el {today} se alcanzó el tope de {done} sesiones automáticas; lo que falta "
                "sigue mañana. El tope está en `tuku/agents/auto.toml`.",
                now,
            )
            return False
        self.state["runs"] = {today: done + 1}
        self.state["current"] = [item["key"] for item in queue if item["key"]]
        self._save()
        name = f"{now.strftime('%Y-%m-%d-%H%M%S')}-{auto_core.TEAM}"
        session = open_session(
            self.build(self.vault, config, auto_core.PROMPT, metas),
            self.vault,
            name=name,
            minutes=config.timeout_minutes,
            queue=queue,
        )
        record_usage(self.vault, finished=name)
        self._tell_denied(name)
        self._judge(config, queue, session)
        self.state.pop("current", None)
        self._save()
        return True

    def _tell_denied(self, name: str) -> None:
        """What the harness denied, told to the user even if the agent said nothing."""
        log = _runs(self.vault) / f"{name}.log"
        if denied := auto_core.denied_in(log.read_text(encoding="utf-8", errors="replace")):
            _notify(
                self.vault,
                f"el trabajo automático no tuvo permiso para usar: {', '.join(denied[:5])}. "
                "Algo puede haber quedado sin hacer. Si una skill lo necesita, se declara en "
                "su `SKILL.md` (`x-tuku-commands`, `reads` o `web: true`).",
                self.clock(),
            )

    def _jobs(self, now: datetime) -> list[Job]:
        tasks, board = _text(self.vault, TASKS_FILE), _text(self.vault, BOARD_FILE)
        waits = self.state.get("waits", {})
        early = now.time() < inicio_del_dia(self.vault)
        jobs = []
        for job in auto_core.jobs_of(tasks, board, now, day_starts=inicio_del_dia(self.vault)):
            if waits.get(job.agent, "") > now.isoformat():
                continue
            # The day has not begun: its round and its change of period wait for it.
            ready = tuple(t for t in job.tasks if not (early and _skill_of(t) == ROUND))
            if ready or job.messages:
                jobs.append(Job(job.agent, ready, job.messages))
        return jobs

    def _wait(self, now: datetime, config: Config) -> bool:
        """Sleeps, without a model, until something close falls due; otherwise it ends."""
        tasks, board = _text(self.vault, TASKS_FILE), _text(self.vault, BOARD_FILE)
        times = []
        if auto_core.fresh_minute(board, now):
            times.append(now.replace(second=1, microsecond=0) + timedelta(minutes=1))
        if (
            due := auto_core.next_due(tasks, now, day_starts=inicio_del_dia(self.vault))
        ) is not None:
            times.append(due + timedelta(seconds=1))
        for agent, until in self.state.get("waits", {}).items():
            at = datetime.fromisoformat(until)
            if at > now and auto_core.job_of(
                tasks, board, agent, now, day_starts=inicio_del_dia(self.vault)
            ):
                times.append(at + timedelta(seconds=1))
        if not times or min(times) - now > timedelta(minutes=config.wait_minutes):
            return False
        self.nap((min(times) - now).total_seconds())
        return True

    def _nap(self, seconds: float) -> None:
        """Sleeps, but wakes up if a message or a task arrives: nobody else can take it."""
        files = [self.vault / BOARD_FILE, self.vault / TASKS_FILE]

        def seen() -> list[int]:
            return [f.stat().st_mtime_ns if f.is_file() else 0 for f in files]

        before, until = seen(), time.monotonic() + seconds
        while (left := until - time.monotonic()) > 0 and seen() == before:
            time.sleep(min(left, NAP))

    # -- the gates, without a model

    def _queue(
        self, jobs: list[Job], now: datetime
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """What the session has to do, in order, and the front matter of its skills."""
        queue: list[dict[str, Any]] = []
        metas = []
        for job in jobs:
            seen: set[str] = set()
            before = len(queue)
            for task in job.tasks:
                name, skill = _name_of(task), _skill_of(task)
                if skill and name in seen:
                    continue  # an older date of the same work: closing one closes both
                seen.add(name)
                meta = _skill_meta(self.vault, job.agent, skill)
                through, found = self._gate(task, skill, meta)
                if not through:
                    close_task(self.vault, task, now)
                    print(
                        f"{now:%Y-%m-%d %H:%M} {job.agent}, {task.summary}: sin LLM", flush=True
                    )
                    continue
                # Without a skill it is a free request, which may need the web.
                metas.append(meta if skill else {"web": True})
                queue.append(self._item(job.agent, task, skill, found))
            # What can wait goes along with a task, and does not open a session by itself.
            if job.messages and (len(queue) > before or auto_core.wakes(job.messages, now)):
                metas.append({"web": True})
                queue.append(self._messages(job))
        self._save()
        return queue, metas

    def _gate(self, task: Task, skill: str, meta: dict[str, Any]) -> tuple[bool, str]:
        """Whether the task needs a model, and what its gate found."""
        if meta.get("x-tuku-enabled") is False:
            return False, ""
        gate = meta.get("x-tuku-gate")
        if not gate or (task.detail and not task.period):
            return True, ""
        # A gate may write: what it found is kept until the task is done, for a retry.
        found = self.state.setdefault("found", {})
        name = _name_of(task)
        if name not in found:
            if (said := run_gate(self.vault, gate)) is None:
                return True, ""
            seen = self.state.setdefault("gates", {})
            if not said:
                seen.pop(name, None)  # if the same finding comes back, it is a new one
                return False, ""
            if seen.get(name) == _digest(said):
                return False, ""
            found[name] = said
        return True, found[name]

    def _item(self, agent: str, task: Task, skill: str, found: str) -> dict[str, Any]:
        lines = [f"{agent.upper()}: {task.summary} (vencía {task.due})."]
        lines.append(f"Lee: tuku/agents/{agent}/AGENTS.md")
        if skill:
            lines[-1] += f" y tuku/agents/{agent}/skills/{skill}/SKILL.md"
        if found:
            cut = found[:GATE_CHARS] + (" (recortado)" if len(found) > GATE_CHARS else "")
            lines += ["Lo que ya revisó `tuku` sin LLM, y falta resolver:", cut]
        return {
            "agent": agent,
            "key": list(auto_core.key_of(task)),
            "text": "\n".join(lines),
            "gate": bool(found),
        }

    def _messages(self, job: Job) -> dict[str, Any]:
        lines = [
            f"{job.agent.upper()}: mensajes nuevos en tuku/agents/PIZARRA.md.",
            f"Lee: tuku/agents/{job.agent}/AGENTS.md y las reglas de la pizarra.",
            *(m.text for m in job.messages),
            "Haz lo que piden y responde a quien escribió, como dicen esas reglas. Si cambió "
            "algo que el usuario ve, o el pedido venía de él, déjale además una línea con el "
            f"resultado: tuku agents message --from {job.agent} --to usuario.",
        ]
        until = max(m.at for m in job.messages if m.at)
        return {
            "agent": job.agent,
            "key": None,
            "until": until.strftime(auto_core.MINUTE),
            "count": len(job.messages),
            "text": "\n".join(lines),
            "gate": False,
        }

    # -- what the session did

    def _judge(self, config: Config, queue: list[dict[str, Any]], session: Session) -> None:
        now, run = self.clock(), session.run
        if not session.opened and session.code != 0:
            self._not_opened(config, session, now)
            return
        self.state.pop("unopened", None)
        waits = self.state.setdefault("waits", {})
        closed, failed = run.get("closed", []), list(run.get("failed", []))
        for item in closed:
            waits.pop(item["agent"], None)
            self._closed(item)
        delayed = [tuple(key) for key in run.get("delayed", [])]
        for key in delayed:
            self._delayed(key, now)
        if run.get("current"):
            failed.append(run["current"])
        if not (closed or failed or delayed) and len(run.get("queue", queue)) == len(queue):
            failed = queue[:1]  # it opened and asked for nothing: do not open it forever
        why = session.error or "la sesión terminó sin cerrarla"
        for item in failed:
            if self._failed(item, why, now):
                waits[item["agent"]] = (now + timedelta(minutes=FAILED_WAIT)).isoformat()

    def _closed(self, item: dict[str, Any]) -> None:
        if not item["key"]:
            self.state.get("board", {}).pop(item["agent"], None)
            return
        name = _name_of(_task_of_key(item["key"]))
        self.state.get("delays", {}).pop(name, None)
        if said := self.state.get("found", {}).pop(name, None):
            self.state.setdefault("gates", {})[name] = _digest(said)

    def _delayed(self, key: Key, now: datetime) -> None:
        delays = self.state.setdefault("delays", {})
        task = _task_of_key(list(key))
        name = _name_of(task)
        delays[name] = delays.get(name, 0) + 1
        if delays[name] >= MAX_DELAYS:
            del delays[name]
            self._block(key, task.summary, "su archivo siguió en edición", now)

    def _failed(self, item: dict[str, Any], why: str, now: datetime) -> bool:
        """Counts an attempt. Returns whether it has to wait; a row that is gone does not."""
        agent = item["agent"]
        if not item["key"]:
            board = self.state.setdefault("board", {})
            board[agent] = board.get(agent, 0) + 1
            if board[agent] >= MAX_ATTEMPTS:
                del board[agent]
                until = datetime.strptime(item["until"], auto_core.MINUTE)
                _change(self.vault, BOARD_FILE, lambda b: auto_core.advance(b, agent, until))
                _notify(
                    self.vault,
                    f"el {agent.upper()} no pudo atender {item['count']} mensaje(s) de "
                    f"la pizarra tras {MAX_ATTEMPTS} intentos: {why}",
                    now,
                )
            return True
        key: Key = tuple(item["key"])
        rows = agentic_core.parse_tasks(_text(self.vault, TASKS_FILE))
        row = next((t for t in rows if auto_core.key_of(t) == key), None)
        if row is None:  # the agent took it out by hand: it is done
            close_task(self.vault, _task_of_key(item["key"]), now)
            self._closed(item)
            return False
        if row.state == "bloqueada":
            return False
        attempts = row.attempts + 1
        if attempts >= MAX_ATTEMPTS:
            self._block(key, row.summary, why, now, attempts=attempts)
        else:
            self._update(key, state="abierta", attempts=attempts)
        return True

    def _block(self, key: Key, summary: str, why: str, now: datetime, **more: int) -> None:
        self._update(key, state="bloqueada", **more)
        self.state.get("found", {}).pop(_name_of(_task_of_key(list(key))), None)
        _notify(
            self.vault,
            f"quedó bloqueada la tarea «{summary}» del {key[0].upper()}: {why}. Para "
            "reintentarla, deja su fila de `TAREAS.md` en `abierta` con 0 intentos.",
            now,
        )

    def _update(self, key: Key, **changes: object) -> None:
        _change(
            self.vault, TASKS_FILE, lambda tasks: auto_core.update_task(tasks, key, **changes)
        )

    def _not_opened(self, config: Config, session: Session, now: datetime) -> None:
        """The task is not to blame: no attempt is counted. It waits longer each time."""
        count = self.state.get("unopened", 0) + 1
        self.state["unopened"] = count
        if count > len(OPEN_RETRIES):
            self.state.pop("unopened")
            self.state["paused"] = session.error
            _notify(
                self.vault,
                f"{config.runner} no pudo abrir la sesión de los agentes: "
                f"{session.error}. El trabajo automático quedó en pausa. Al corregirlo, "
                "ejecuta `tuku agents pulse --resume`.",
                now,
            )
            return
        self._save()
        self.sleep(OPEN_RETRIES[count - 1] * 60)

    # -- upkeep

    def _save(self) -> None:
        save_state(self.vault, self.state)

    def _recover(self) -> None:
        """A worker that died left tasks `en curso`: they go back to `abierta`."""
        for key in self.state.pop("current", ()):
            rows = agentic_core.parse_tasks(_text(self.vault, TASKS_FILE))
            if any(auto_core.key_of(t) == tuple(key) and t.state == "en curso" for t in rows):
                self._update(tuple(key), state="abierta")
        self._save()

    def _prune(self) -> None:
        record_usage(self.vault)
        limit = time.time() - KEEP_DAYS * 86400
        for path in _runs(self.vault).glob("20*"):
            if path.stat().st_mtime < limit:
                path.unlink(missing_ok=True)


# ----------------------------------------------------------------- by hand: the checks


def resume_in_vault(vault: Path) -> Resultado:
    state = load_state(vault)
    why = state.pop("paused", None)
    state.pop("unopened", None)
    save_state(vault, state)
    if why is None:
        return Resultado.hecho("el trabajo automático no estaba en pausa.")
    return Resultado.hecho(f"trabajo automático reanudado (estaba en pausa por: {why}).")


def status_in_vault(vault: Path, *, now: datetime) -> Resultado:
    """Reads only: whether it is on, who runs it and what is waiting."""
    config, state = load_config(vault), load_state(vault)
    with lock(vault) as free:
        pass
    tasks, board = _text(vault, TASKS_FILE), _text(vault, BOARD_FILE)
    if auto_core.marks_of(board) is None:
        board = auto_core.stamp(board, now)
    paused = state.get("paused")
    lines = [
        "activado" if config.enabled else f"desactivado (`enabled` en {auto_core.CONFIG_FILE})",
        f"ejecuta: {config.runner}",
        f"hook: corrió por última vez el {ran:%Y-%m-%d %H:%M}"
        if (ran := _hook_ran(vault))
        else "hook: todavía no corre",
        f"sesión en curso: {'no' if free else 'sí'}",
        f"en pausa: {paused or 'no'}",
        f"sesiones de hoy: {state.get('runs', {}).get(now.date().isoformat(), 0)}"
        f" de {config.max_runs_per_day}",
    ]
    record_usage(vault)
    if used := [u for u in load_usage(vault) if u.day == now.date().isoformat()]:
        lines.append(f"tokens de hoy: {auto_core.usage_line(used)}")
    lines += [
        f"- {job.agent}: {len(job.tasks)} tarea(s), {len(job.messages)} mensaje(s)"
        for job in auto_core.jobs_of(tasks, board, now, day_starts=inicio_del_dia(vault))
    ]
    return Resultado.hecho("\n".join(lines))


def check_in_vault(vault: Path) -> Resultado:
    """Opens a tiny session: does the harness start, run the hook, and may it run `tuku`?"""
    config = load_config(vault)
    text = "Ejecuta `tuku agents due` una vez, sin nada más, y responde solo: listo."
    argv = command(vault, config, text, [])
    if (mark := _hook_mark(vault)).exists():
        os.utime(mark, (0, 0))  # only this session may date it again
    session = open_session(argv, vault, name="check", minutes=3)
    if session.code == 0 and session.opened:
        if _hook_ran(vault):
            return Resultado.hecho(
                f"{config.runner} abre sesiones, corre el hook y puede ejecutar `tuku`."
            )
        return Resultado.rechazo(
            f"{config.runner} abre sesiones y ejecuta `tuku`, pero no corrió el hook. Revisa "
            "«Configurar tu arnés» en tuku/docs/guias/instalar.md."
        )
    why = session.error or "abrió, pero no pudo ejecutar `tuku`"
    return Resultado.rechazo(f"{config.runner}: {why}. La salida está en {RUNS}/check.log.")
