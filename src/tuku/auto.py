"""The automatic work of the agents: the hook, the background worker and its state.

`pulse` runs in a hook of the harness, on every message of the user. It uses no model: if
an agent has a due task or a new message, it leaves `work` running and returns. `work`
opens one session at a time, waits for it and checks in the vault what it did.

**What it reads and writes:** `tuku/agents/auto.toml` (reads), `TAREAS.md`, `PIZARRA.md`,
and `tuku/.runs/`: the lock, the state, one log per session, kept 7 days, and the tokens of
each one in `usage.jsonl`, kept for good. The lock is
held by the operating system for the life of the process, so a dead worker never leaves it.

**Success is checked in the vault, not in the exit code.** `tuku agents take` leaves a mark
in the file named by `TUKU_RUN`: without it, and with an error, the session never opened.
"""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from tuku import agentic_core, archivo, auto_core
from tuku.agentic_core import BOARD_FILE, MAX_ATTEMPTS, TASKS_FILE
from tuku.auto_core import FRONT, JUDGMENT, ROUTINE, Config, Job, Key, Usage
from tuku.resultado import Resultado

RUN_VAR = "TUKU_RUN"
RUNS = "tuku/.runs"
KEEP_DAYS = 7
#: Minutes before trying again a session that did not open; after the last one, it pauses.
OPEN_RETRIES = (5, 15, 60)
#: Minutes an agent waits after a failed session.
FAILED_WAIT = 5
#: Times a task may be put off because a file is being edited.
MAX_DELAYS = 6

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


def mark_session(*, taken: list[Key] = (), delayed: list[Key] = ()) -> None:  # type: ignore[assignment]
    """Leaves in the file of `TUKU_RUN` that the session opened, and what it took or put off."""
    if not (name := os.environ.get(RUN_VAR)):
        return
    path = Path(name)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError, ValueError:
        data = {"taken": [], "delayed": []}
    data["taken"] += [list(k) for k in taken]
    data["delayed"] += [list(k) for k in delayed]
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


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
    mark_session(delayed=moved)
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
    return auto_core.fresh_minute(board, now) or any(
        auto_core.job_of(tasks, board, agent, now)
        for agent in auto_core.EMOJI
        if agent != FRONT
    )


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
    if os.environ.get(RUN_VAR) or not load_config(vault).enabled:
        return ""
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
    return text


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
    return auto_core.hook_output(harness, pulse(vault, now=now, chat=True))


# ------------------------------------------------------------------ opening a session


@dataclass(frozen=True)
class Session:
    code: int | None  # None: it never started or was closed for taking too long
    opened: bool
    taken: tuple[Key, ...]
    delayed: tuple[Key, ...]
    error: str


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


def _claude(
    vault: Path, text: str, model: str, effort: str, metas: list[dict[str, Any]]
) -> list[str]:
    """Only reads, edits the vault and runs `tuku`, plus what each skill declares."""
    root = f"/{vault.resolve().as_posix()}"
    allow = ["Bash(tuku *)", f"Read({root}/**)", f"Edit({root}/**)", "Glob", "Grep"]
    for meta in metas:
        allow += [f"Read(/{path}/**)" for path in meta.get("reads") or []]
        allow += [f"Bash({command})" for command in meta.get("x-tuku-commands") or []]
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
        "claude",
        "-p",
        text,
        *("--model", model, "--effort", effort),
        *("--permission-mode", "dontAsk", "--setting-sources", "project"),
        *("--strict-mcp-config", "--no-session-persistence", "--output-format", "json"),
        *("--allowedTools", *allow),
        *("--disallowedTools", *(f"Edit({root}/{path})" for path in protected)),
    ]


def command(
    vault: Path, config: Config, text: str, level: str, metas: list[dict[str, Any]]
) -> list[str]:
    model, effort = config.model(level)
    if config.runner == "claude":
        return _claude(vault, text, model, effort, metas)
    if config.runner == "antigravity":
        return [
            "agy",
            "-p",
            text,
            "--model",
            model,
            "--mode",
            "accept-edits",
            "--output-format",
            "json",
        ]
    profile = re.sub(r"[^a-z0-9_-]+", "-", vault.resolve().name.lower())
    call = ["hermes", "-p", profile, "chat", "-q", text, "--oneshot", "-Q"]
    return [*call, "--in", str(vault), "-m", model, "--reasoning", effort]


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


def open_session(argv: list[str], vault: Path, *, name: str, minutes: float) -> Session:
    runs = _runs(vault)
    mark, log = runs / f"{name}.json", runs / f"{name}.log"
    env = {**os.environ, RUN_VAR: str(mark)}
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
            try:
                code = process.wait(timeout=minutes * 60)
            except subprocess.TimeoutExpired:
                _close(process)
                error = f"superó {minutes:g} minutos"
    if code:
        error = _why(log.read_text(encoding="utf-8", errors="replace"))
    try:
        data = json.loads(mark.read_text(encoding="utf-8"))
        opened = True
    except FileNotFoundError, ValueError:
        data, opened = {}, False
    mark.unlink(missing_ok=True)
    return Session(
        code,
        opened,
        tuple(tuple(k) for k in data.get("taken", ())),
        tuple(tuple(k) for k in data.get("delayed", ())),
        error,
    )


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
        job = self._next_job(now)
        if job is None:
            return self._wait(now, config)
        today = now.date().isoformat()
        runs = self.state.get("runs", {})
        done = runs.get(today, 0)
        if done >= config.max_runs_per_day:
            _notify(
                self.vault,
                f"el {today} se alcanzó el tope de {done} sesiones automáticas; lo que falta "
                "sigue mañana. El tope está en `tuku/agents/auto.toml`.",
                now,
            )
            return False
        self.state["runs"] = {today: done + 1}
        self.state["current"] = [list(auto_core.key_of(t)) for t in job.tasks]
        self._save()
        name = f"{now.strftime('%Y-%m-%d-%H%M%S')}-{job.agent}"
        session = self._open(config, job, name)
        record_usage(self.vault, finished=name)
        self._judge(config, job, session)
        self.state.pop("current", None)
        self._save()
        return True

    def _next_job(self, now: datetime) -> Job | None:
        tasks, board = _text(self.vault, TASKS_FILE), _text(self.vault, BOARD_FILE)
        waits = self.state.get("waits", {})
        for agent in auto_core.EMOJI:
            if agent == FRONT or waits.get(agent, "") > now.isoformat():
                continue
            if job := auto_core.job_of(tasks, board, agent, now):
                return job
        return None

    def _wait(self, now: datetime, config: Config) -> bool:
        """Sleeps, without a model, until something close falls due; otherwise it ends."""
        tasks, board = _text(self.vault, TASKS_FILE), _text(self.vault, BOARD_FILE)
        times = []
        if auto_core.fresh_minute(board, now):
            times.append(now.replace(second=1, microsecond=0) + timedelta(minutes=1))
        if (due := auto_core.next_due(tasks, now)) is not None:
            times.append(due + timedelta(seconds=1))
        for agent, until in self.state.get("waits", {}).items():
            at = datetime.fromisoformat(until)
            if at > now and auto_core.job_of(tasks, board, agent, now):
                times.append(at + timedelta(seconds=1))
        if not times or min(times) - now > timedelta(minutes=config.wait_minutes):
            return False
        self.sleep((min(times) - now).total_seconds())
        return True

    def _open(self, config: Config, job: Job, name: str) -> Session:
        metas = [_skill_meta(self.vault, job.agent, t.skill) for t in job.tasks]
        hard = any(m.get("x-tuku-level") == JUDGMENT for m in metas)
        retry = any(t.attempts for t in job.tasks) or job.agent in self.state.get("board", {})
        argv = self.build(
            self.vault,
            config,
            auto_core.prompt(job),
            JUDGMENT if hard or retry else ROUTINE,
            metas,
        )
        return open_session(argv, self.vault, name=name, minutes=config.timeout_minutes)

    # -- what the session did

    def _judge(self, config: Config, job: Job, session: Session) -> None:
        now = self.clock()
        if not session.opened and session.code != 0:
            self._not_opened(config, job, session, now)
            return
        self.state.pop("unopened", None)
        failed = self._judge_tasks(job, session, now)
        if session.code == 0:
            self.state.get("board", {}).pop(job.agent, None)
            self._read(job)
        elif job.messages:
            failed = True
            board = self.state.setdefault("board", {})
            board[job.agent] = board.get(job.agent, 0) + 1
            if board[job.agent] >= MAX_ATTEMPTS:
                del board[job.agent]
                self._read(job)
                _notify(
                    self.vault,
                    f"el {job.agent.upper()} no pudo atender {len(job.messages)} mensaje(s) de "
                    f"la pizarra tras {MAX_ATTEMPTS} intentos: {session.error}",
                    now,
                )
        waits = self.state.setdefault("waits", {})
        waits.pop(job.agent, None)
        if failed:
            waits[job.agent] = (now + timedelta(minutes=FAILED_WAIT)).isoformat()

    def _read(self, job: Job) -> None:
        if times := [m.at for m in job.messages if m.at]:
            _change(
                self.vault,
                BOARD_FILE,
                lambda board: auto_core.advance(board, job.agent, max(times)),
            )

    def _judge_tasks(self, job: Job, session: Session, now: datetime) -> bool:
        """Looks at each task in the table: gone is done, put off waits, the rest failed."""
        rows = {
            auto_core.key_of(t): t
            for t in agentic_core.parse_tasks(_text(self.vault, TASKS_FILE))
        }
        delays = self.state.setdefault("delays", {})
        moved = {key[2:] for key in session.delayed}
        failed = False
        for task in job.tasks:
            key = auto_core.key_of(task)
            name = json.dumps([task.level, task.skill, task.detail], ensure_ascii=False)
            if key[2:] in moved:
                delays[name] = delays.get(name, 0) + 1
                if delays[name] >= MAX_DELAYS:
                    del delays[name]
                    late = next(k for k in session.delayed if k[2:] == key[2:])
                    self._block(late, task.summary, "su archivo siguió en edición", now)
                continue
            row = rows.get(key)
            if row is None or row.state == "bloqueada":
                delays.pop(name, None)
                continue
            if row.state == "en curso" and session.opened and key not in session.taken:
                continue  # another session took it
            failed = True
            attempts = task.attempts + 1
            if attempts >= MAX_ATTEMPTS:
                why = session.error or "la sesión terminó sin cerrarla"
                self._block(key, task.summary, why, now, attempts=attempts)
            else:
                self._update(key, state="abierta", attempts=attempts)
        return failed

    def _block(self, key: Key, summary: str, why: str, now: datetime, **more: int) -> None:
        self._update(key, state="bloqueada", **more)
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

    def _not_opened(self, config: Config, job: Job, session: Session, now: datetime) -> None:
        """The task is not to blame: no attempt is counted. It waits longer each time."""
        count = self.state.get("unopened", 0) + 1
        self.state["unopened"] = count
        if count > len(OPEN_RETRIES):
            self.state.pop("unopened")
            self.state["paused"] = session.error
            _notify(
                self.vault,
                f"{config.runner} no pudo abrir la sesión del {job.agent.upper()}: "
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
        f"sesión en curso: {'no' if free else 'sí'}",
        f"en pausa: {paused or 'no'}",
        f"sesiones de hoy: {state.get('runs', {}).get(now.date().isoformat(), 0)}"
        f" de {config.max_runs_per_day}",
    ]
    record_usage(vault)
    if used := [u for u in load_usage(vault) if u.day == now.date().isoformat()]:
        lines.append(f"tokens de hoy: {auto_core.usage_line(used)}")
    for agent in auto_core.EMOJI:
        if agent != FRONT and (job := auto_core.job_of(tasks, board, agent, now)):
            lines.append(
                f"- {agent}: {len(job.tasks)} tarea(s), {len(job.messages)} mensaje(s)"
            )
    return Resultado.hecho("\n".join(lines))


def check_in_vault(vault: Path) -> Resultado:
    """Opens a tiny session: does the harness start, and may it run `tuku`?"""
    config = load_config(vault)
    text = "Ejecuta `tuku agents due` una vez, sin nada más, y responde solo: listo."
    argv = command(vault, config, text, ROUTINE, [])
    session = open_session(argv, vault, name="check", minutes=3)
    if session.code == 0 and session.opened:
        return Resultado.hecho(f"{config.runner} abre sesiones y puede ejecutar `tuku`.")
    why = session.error or "abrió, pero no pudo ejecutar `tuku`"
    return Resultado.rechazo(f"{config.runner}: {why}. La salida está en {RUNS}/check.log.")
