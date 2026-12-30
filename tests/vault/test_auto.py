"""The automatic work of the agents, with fake sessions, a fake clock and a throwaway vault."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import traceback
import warnings
from datetime import datetime, time, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from tuku import agentic, agentic_core, auto, auto_core, cadence, context, period, todo
from tuku.cli import main
from tuku.init import init

NOW = datetime(2026, 8, 12, 9, 0, 30)
BOARD = """---
type: Board
x-tuku-reviewed: { asistente: "2026-08-12 08:00", conserje: "2026-08-12 08:00" }
---

- (2026-08-12 07:59, 🔭 → 🧹) viejo
"""
CONFIG = """enabled = true
runner = "claude"
max_runs_per_day = 8
timeout_minutes = 0.05
[models.claude]
model = "m"
effort = "medium"
"""
ROW = "| abierta | 2026-08-12 06:00 | conserje | 0 | `limpiar` | |"
OTHER = "| abierta | 2026-08-12 07:00 | estratega | 0 | `radar` | |"
DAILY = """# Cadencias
## 🧹 CONSERJE
### 1. Limpieza
**Cuándo:** cada viernes temprano
**Texto:** ejecutar skill [`limpiar`](x)
"""
T = "from tuku.cli import main; t=lambda *a: main(['agents',*a,'--vault',V]);"
NEXT, DONE = "t('next');", "t('done');"
ALL = T + (NEXT + DONE) * 4


@pytest.fixture(autouse=True)
def outside_a_session(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv(auto.RUN_VAR, raising=False)
    monkeypatch.setenv("TUKU_NOW", "2026-08-12 09:00")
    monkeypatch.setenv(auto.HOOK_VAR, "1")  # the hook, and not an agent by hand
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))


def _read_context(vault: Path) -> None:
    auto.context_shown(vault, context.del_vault(vault, now=NOW).mensaje)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    agents = tmp_path / "tuku" / "agents"
    agents.mkdir(parents=True)
    (tmp_path / "AHORA.md").write_text("# AHORA\n", encoding="utf-8")
    (tmp_path / "LIBRO-DE-ESTILO.md").write_text("# Libro\n", encoding="utf-8")
    (agents / "TAREAS.md").write_text(agentic_core.EMPTY_TASKS + ROW + "\n", encoding="utf-8")
    (agents / "PIZARRA.md").write_text(BOARD, encoding="utf-8")
    (agents / "auto.toml").write_text(CONFIG, encoding="utf-8")
    _read_context(tmp_path)
    return tmp_path


class Clock:
    def __init__(self) -> None:
        self.now = NOW
        self.slept: list[int] = []

    def __call__(self) -> datetime:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.slept.append(round(seconds / 60))
        self.now += timedelta(seconds=seconds)


class InProcess:
    """Stands in for `Popen`: runs a `python -c` session here, without a new interpreter."""

    def __init__(self, argv: list[str], **options: Any) -> None:
        log = io.TextIOWrapper(options["stdout"], encoding="utf-8", write_through=True)
        with (
            pytest.MonkeyPatch.context() as patch,
            warnings.catch_warnings(),
            contextlib.redirect_stdout(log),
            contextlib.redirect_stderr(log),
        ):
            # A script may leave a file for the interpreter to close when it exits.
            warnings.simplefilter("ignore", ResourceWarning)
            patch.chdir(options["cwd"])
            patch.setenv(auto.RUN_VAR, options["env"][auto.RUN_VAR])
            self.code = self._run(argv[2])
            if sys.stdout is not log:
                sys.stdout.close()
        log.detach()

    @staticmethod
    def _run(script: str) -> int:
        try:
            exec(script, {"__name__": "__main__"})
        except SystemExit as end:
            if isinstance(end.code, str):
                print(end.code, file=sys.stderr)
                return 1
            return end.code if isinstance(end.code, int) else 0
        except Exception:
            traceback.print_exc()
            return 1
        return 0

    def wait(self, timeout: float | None = None) -> int:
        return self.code


IN_PROCESS = SimpleNamespace(
    Popen=InProcess,
    run=subprocess.run,
    DEVNULL=subprocess.DEVNULL,
    STDOUT=subprocess.STDOUT,
    TimeoutExpired=subprocess.TimeoutExpired,
)


def work(vault: Path, *scripts: str, real: bool = False) -> tuple[Clock, int]:
    """Runs the worker; session N runs `scripts[N]` (the last one repeats).

    With `real`, each session is a process of its own.
    """
    clock = Clock()
    opened: list[str] = []

    def build(_v: Path, _c: object, _text: str, _m: object) -> list[str]:
        opened.append(scripts[min(len(opened), len(scripts) - 1)])
        return [sys.executable, "-c", f"V={str(vault)!r};{opened[-1]}"]

    with pytest.MonkeyPatch.context() as patch:
        if not real:
            patch.setattr(auto, "subprocess", IN_PROCESS)
        auto.Worker(vault, clock, sleep=clock.sleep, build=build).run()
    return clock, len(opened)


def write_tasks(vault: Path, *rows: str) -> None:
    text = agentic_core.EMPTY_TASKS + "".join(f"{row}\n" for row in rows)
    (vault / "tuku/agents/TAREAS.md").write_text(text, "utf-8")


def skill(vault: Path, agent: str, name: str, meta: str) -> None:
    folder = vault / "tuku/agents" / agent / "skills" / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\n{meta}\n---\n", "utf-8")


def tasks(vault: Path) -> list[agentic_core.Task]:
    return agentic_core.parse_tasks((vault / "tuku/agents/TAREAS.md").read_text("utf-8"))


def board(vault: Path) -> str:
    return (vault / "tuku/agents/PIZARRA.md").read_text("utf-8")


def post(vault: Path, line: str) -> None:
    (vault / "tuku/agents/PIZARRA.md").write_text(board(vault) + line + "\n", "utf-8")


# ----------------------------------------------------------------------- the worker


def test_one_session_does_the_work_of_every_agent_in_order(vault: Path) -> None:
    write_tasks(vault, OTHER, ROW)
    post(vault, "- (2026-08-12 08:30, 🔭 → 🧹) revisa el radar")
    said = f"import sys; sys.stdout=open(V+'/said','w');{ALL}"
    clock, opened = work(vault, said, real=True)
    assert (tasks(vault), opened, clock.slept) == ([], 1, [])
    text = (vault / "said").read_text("utf-8")
    parts = [
        "CONSERJE: `limpiar`",
        "CONSERJE: mensajes",
        "revisa el radar",
        "ESTRATEGA: `radar`",
    ]
    assert sorted(parts, key=text.index) == parts and "no queda nada" in text
    assert 'conserje: "2026-08-12 08:30"' in board(vault)


def test_done_writes_the_next_row_of_a_cadence(vault: Path) -> None:
    (vault / "tuku/agents/CADENCIAS_AGENTES.md").write_text(DAILY, "utf-8")
    write_tasks(vault, ROW, ROW.replace("06:00", "08:00"))
    assert work(vault, ALL)[1] == 1
    assert [(t.due, t.state) for t in tasks(vault)] == [("2026-08-14 06:00", "abierta")]


def test_a_session_that_dies_only_blames_the_task_it_was_doing(vault: Path) -> None:
    rows = [ROW, ROW.replace("limpiar", "consolidar"), OTHER]
    write_tasks(vault, *rows)
    clock, opened = work(vault, f"import sys;{T}{NEXT}{DONE}{NEXT}sys.exit(1)", "pass")
    del clock
    assert opened > 1
    # The first is done; the second failed twice in the end; the third never lost a turn to it.
    assert [t.skill for t in tasks(vault)] == ["`consolidar`", "`radar`"]


def test_next_hands_nothing_until_the_last_one_is_closed(
    vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert not auto.next_in_vault(vault).ok and not auto.done_in_vault(vault, now=NOW).ok
    item = {"agent": "conserje", "key": list(auto_core.key_of(tasks(vault)[0]))}
    run = vault / "run.json"
    run.write_text(json.dumps({"queue": [{**item, "text": "uno", "gate": False}]}), "utf-8")
    monkeypatch.setenv(auto.RUN_VAR, str(run))
    assert auto.next_in_vault(vault).mensaje == "uno" and tasks(vault)[0].state == "en curso"
    assert not auto.next_in_vault(vault).ok
    assert auto.release_in_vault(vault, level="conserje").ok
    assert "no queda nada" in auto.next_in_vault(vault).mensaje


def test_a_session_that_does_not_open_waits_pauses_and_never_blames_the_task(
    vault: Path,
) -> None:
    clock, opened = work(vault, "import sys; sys.exit('Error: sesión vencida')")
    assert clock.slept == [5, 15, 60] and opened == 4
    assert (tasks(vault)[0].state, tasks(vault)[0].attempts) == ("abierta", 0)
    assert board(vault).count("sesión vencida") == 1
    assert work(vault, ALL)[1] == 0
    assert auto.resume_in_vault(vault).ok
    assert work(vault, ALL)[1] == 1


def test_a_missing_command_counts_as_not_opened(vault: Path) -> None:
    session = auto.open_session(["no-existe-xyz"], vault, name="x", minutes=1)
    assert not session.opened and session.code is None and "no-existe-xyz" in session.error


@pytest.mark.parametrize(
    "script", [f"import sys;{T}{NEXT}sys.exit('Error')", T + NEXT, "pass", T + "t('due')"]
)
def test_a_task_left_undone_is_blocked_at_the_second_attempt(vault: Path, script: str) -> None:
    """Whatever the exit code says: the row is still there."""
    clock, opened = work(vault, script)
    assert opened == 2 and clock.slept == [5]
    assert (tasks(vault)[0].state, tasks(vault)[0].attempts) == ("bloqueada", 2)
    assert board(vault).count("quedó bloqueada") == 1


def test_a_session_that_hangs_is_closed(vault: Path) -> None:
    session = auto.open_session(
        [sys.executable, "-c", "import time; time.sleep(60)"], vault, name="x", minutes=0.01
    )
    assert session.code is None and "pasó" in session.error


def test_a_task_put_off_is_picked_up_later_without_counting_an_attempt(vault: Path) -> None:
    clock, opened = work(vault, f"{T}{NEXT}t('release','conserje','--delay','5')", ALL)
    assert opened == 2 and clock.slept == [5] and tasks(vault) == []


def test_a_row_the_agent_took_out_by_hand_is_done(vault: Path) -> None:
    drop = (
        "import pathlib; p=pathlib.Path(V)/'tuku/agents/TAREAS.md';"
        "p.write_text(''.join(l for l in p.read_text().splitlines(True) "
        "if 'en curso' not in l))"
    )
    assert work(vault, T + NEXT + drop)[1] == 1 and tasks(vault) == []


def test_a_dead_worker_leaves_its_tasks_to_the_next(vault: Path) -> None:
    path = vault / "tuku/agents/TAREAS.md"
    key = auto_core.key_of(tasks(vault)[0])
    path.write_text(path.read_text("utf-8").replace("| abierta", "| en curso"), "utf-8")
    auto.save_state(vault, {"current": [list(key)]})
    assert work(vault, ALL)[1] == 1 and tasks(vault) == []


def test_the_daily_cap_stops_and_tells_once(vault: Path) -> None:
    auto.save_state(vault, {"runs": {"2026-08-12": 8}})
    assert work(vault, "pass")[1] == 0 and work(vault, "pass")[1] == 0
    assert board(vault).count("tope de 8") == 1


def test_only_one_worker_at_a_time(vault: Path) -> None:
    with auto.lock(vault) as mine:
        assert mine and work(vault, ALL)[1] == 0


def test_the_mark_of_the_board_moves_only_when_its_messages_are_done(vault: Path) -> None:
    write_tasks(vault)
    post(vault, "- (2026-08-12 08:30, 🔭 → 🧹) revisa el radar")
    old = 'conserje: "2026-08-12 08:00"'
    seen = f"assert {old!r} in open(V+'/tuku/agents/PIZARRA.md').read();"
    assert work(vault, f"import sys;{T}{NEXT}sys.exit(1)", seen + ALL)[1] == 2
    assert 'conserje: "2026-08-12 08:30"' in board(vault)


# ------------------------------------------------------------------------- the gates


@pytest.mark.parametrize(
    ("meta", "opened"),
    [
        ("x-tuku-enabled: false", 0),
        ('x-tuku-gate: "true"', 0),
        ('x-tuku-gate: "echo algo"', 1),
        ('x-tuku-gate: "false"', 1),
        ('x-tuku-gate: "no-existe-xyz"', 1),
    ],
)
def test_a_gate_with_nothing_to_say_closes_the_task(
    vault: Path, meta: str, opened: int
) -> None:
    (vault / "tuku/agents/CADENCIAS_AGENTES.md").write_text(DAILY, "utf-8")
    skill(vault, "conserje", "limpiar", meta)
    assert work(vault, ALL)[1] == opened
    assert [t.due for t in tasks(vault)] == ["2026-08-14 06:00"]


def test_the_same_finding_is_not_looked_at_twice(vault: Path) -> None:
    skill(vault, "conserje", "limpiar", 'x-tuku-gate: "echo algo"')
    assert work(vault, ALL)[1] == 1
    write_tasks(vault, ROW)
    assert work(vault, ALL)[1] == 0 and tasks(vault) == []


def test_a_finding_that_went_away_and_came_back_is_looked_at_again(vault: Path) -> None:
    for gate, opened in (("echo algo", 1), ("true", 0), ("echo algo", 1)):
        skill(vault, "conserje", "limpiar", f'x-tuku-gate: "{gate}"')
        write_tasks(vault, ROW)
        assert work(vault, ALL)[1] == opened


def test_a_retry_keeps_what_the_gate_found(vault: Path) -> None:
    """A gate may write, so a second run of it could find nothing."""
    once = (
        f"{sys.executable} -c \"import os;os.path.exists('x') or print(open('x','w') and 7)\""
    )
    skill(vault, "conserje", "limpiar", f"x-tuku-gate: {json.dumps(once)}")
    assert work(vault, T + NEXT, ALL)[1] == 2 and tasks(vault) == []


# ------------------------------------------------------------------------- the board


def test_a_message_without_hour_is_stamped_and_read_when_its_minute_closes() -> None:
    text = auto_core.stamp(BOARD + "- (2026-08-12, 🛠️ → 🧹) hola\n", NOW)
    assert "- (2026-08-12 09:00, 🛠️ → 🧹) hola" in text
    assert auto_core.unread(text, "conserje", NOW) == [] and auto_core.fresh_minute(text, NOW)
    later = auto_core.unread(text, "conserje", NOW + timedelta(minutes=1))
    assert [m.text for m in later] == ["- (2026-08-12 09:00, 🛠️ → 🧹) hola"]


def test_the_first_time_everything_on_the_board_counts_as_read() -> None:
    old = "---\ntype: Board\n---\n\n- (2026-08-10, 🔭 → 🧹) uno\n- (2026-08-12, 🛠️ → 🛠️) nota\n"
    text = auto_core.stamp(old, NOW)
    assert text.startswith("---\ntype: Board\nx-tuku-reviewed: {")
    assert not any(auto_core.unread(text, a, NOW + timedelta(1)) for a in auto_core.EMOJI)
    assert auto_core.stamp(text, NOW) == text


def test_a_message_written_in_the_minute_of_the_first_stamp_is_not_lost() -> None:
    first = auto_core.stamp("---\ntype: Board\n---\n", NOW)
    text = auto_core.message(first, "escribiente", "reportero", "suma las ventas", NOW)
    assert auto_core.unread(text, "reportero", NOW + timedelta(minutes=1))


def test_a_note_to_oneself_and_a_message_for_the_user_wake_nobody() -> None:
    text = BOARD + (
        "- (2026-08-12 08:10, 🧹 → 🧹) nota\n- (2026-08-12 08:20, 🧹 → usuario) aviso\n"
    )
    background = [a for a in auto_core.EMOJI if a != "asistente"]
    assert not any(auto_core.unread(text, a, NOW) for a in background)
    assert len(auto_core.unread(text, "asistente", NOW)) == 1


def test_a_receipt_wakes_nobody_but_is_read_with_the_next_work() -> None:
    text = BOARD + "- (2026-08-12 08:10, 🪶 → 🧹) hecho: quedó en la nota\n"
    assert auto_core.job_of("", text, "conserje", NOW, day_starts=time(6)) is None
    text += "- (2026-08-12 08:20, 🔭 → 🧹) revisa el radar\n"
    job = auto_core.job_of("", text, "conserje", NOW, day_starts=time(6))
    assert job is not None and len(job.messages) == 2


def test_a_message_that_can_wait_wakes_somebody_after_three_days(vault: Path) -> None:
    said = agentic.message_in_vault(
        vault, sender="asistente", receiver="conserje", body="ojo", now=NOW, later=True
    )
    assert said.ok and "→ 🧹) sin apuro: ojo" in board(vault)
    for days, wakes in ((1, False), (3, True)):
        later = NOW + timedelta(days=days)
        job = auto_core.job_of("", board(vault), "conserje", later, day_starts=time(6))
        assert (job is not None) is wakes


@pytest.mark.parametrize(("gate", "opened"), [("true", 0), ("echo algo", 1)])
def test_what_can_wait_goes_only_with_a_task_that_needs_a_model(
    vault: Path, gate: str, opened: int
) -> None:
    post(vault, "- (2026-08-12 08:30, 🔭 → 🧹) sin apuro: revisa el radar")
    skill(vault, "conserje", "una", f'x-tuku-gate: "{gate}"')
    write_tasks(vault, "| abierta | 2026-08-12 06:00 | conserje | 0 | `una` |  |")
    assert work(vault, ALL)[1] == opened


def test_a_waiting_worker_wakes_up_when_a_message_arrives(
    vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worker, naps = auto.Worker(vault, Clock()), []

    def sleep(seconds: float) -> None:
        naps.append(seconds)
        if len(naps) == 2:
            post(vault, "- (2026-08-12 08:59, 🪶 → 📊) rehaz el reporte")

    monkeypatch.setattr("tuku.auto.time.sleep", sleep)
    worker.nap(1800)
    assert naps == [auto.NAP] * 2


def test_a_denied_permission_reaches_the_user_even_if_the_task_was_closed(
    vault: Path,
) -> None:
    denied = [{"tool_name": "Bash", "tool_input": {"command": f"rm {x}"}} for x in "aab"]
    said = json.dumps({"permission_denials": [*denied, {"tool_name": "WebFetch"}]})
    work(vault, ALL + f"print({said!r})")
    assert tasks(vault) == []
    (line,) = [x for x in board(vault).splitlines() if "no tuvo permiso" in x]
    assert "→ usuario" in line and "Bash (rm a), Bash (rm b), WebFetch" in line


def test_pruning_also_reads_messages_with_hour() -> None:
    text, removed = agentic_core.prune_board(BOARD, today=NOW.date() + timedelta(days=30))
    assert len(removed) == 1 and "viejo" not in text


# -------------------------------------------------------------------------- the hook


def pulse(vault: Path, harness: str, payload: str = "", **env: str) -> tuple[str, int]:
    spawned: list[Path] = []
    kw = auto.pulse.__kwdefaults__
    assert kw is not None
    original, kw["spawn"] = kw["spawn"], spawned.append
    try:
        return auto.hook(vault, harness=harness, payload=payload, now=NOW), len(spawned)
    finally:
        kw["spawn"] = original


def test_the_hook_leaves_the_worker_and_says_nothing(vault: Path) -> None:
    assert pulse(vault, "claude") == ("", 1)
    assert pulse(vault, "antigravity", '{"invocationNum": 0}') == ("{}", 1)
    assert pulse(vault, "antigravity", '{"invocationNum": 2}') == ("{}", 0)
    assert pulse(vault, "hermes", json.dumps({"cwd": "/"})) == ("{}", 0)
    with auto.lock(vault):
        assert pulse(vault, "claude") == ("", 0)


def test_the_hook_does_nothing_off_paused_or_inside_a_session(
    vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    auto.save_state(vault, {"paused": "x"})
    assert pulse(vault, "claude") == ("", 0)
    auto.save_state(vault, {})
    monkeypatch.setenv(auto.RUN_VAR, str(vault / "x"))
    assert pulse(vault, "claude") == ("", 0)
    monkeypatch.delenv(auto.RUN_VAR)
    (vault / "tuku/agents/auto.toml").write_text(CONFIG.replace("true", "false"), "utf-8")
    assert pulse(vault, "claude") == ("", 0)


@pytest.mark.parametrize("harness", auto_core.HARNESSES)
def test_a_notice_for_the_user_reaches_the_chat_once(vault: Path, harness: str) -> None:
    post(vault, "- (2026-08-12 08:20, 🧹 → usuario) falta un dato")
    first, _ = pulse(vault, harness)
    json.loads(first)
    assert "falta un dato" in first and "falta un dato" not in pulse(vault, harness)[0]


def test_the_session_uses_the_model_of_the_config_and_what_the_skill_declares(
    vault: Path,
) -> None:
    config = auto.load_config(vault)
    metas = [{"reads": ["/x"], "x-tuku-commands": ["hostname"]}]
    argv = auto.command(vault, config, "hola", metas)
    assert argv[argv.index("--effort") + 1] == "medium"
    assert "Read(//x/**)" in argv and "Bash(hostname)" in argv and "dontAsk" in argv
    assert argv[argv.index("--tools") + 1] == "Bash,Read,Edit,Write,Glob,Grep"
    assert "WebFetch" not in argv
    web = auto.command(vault, config, "hola", [*metas, {"web": True}])
    assert web[web.index("--tools") + 1].endswith("WebSearch,WebFetch") and "WebFetch" in web


# ------------------------------------------------------------------------- the tokens


def test_each_session_leaves_its_tokens_on_record_once(vault: Path) -> None:
    said = {
        "usage": {
            "input_tokens": 20,
            "cache_creation_input_tokens": 1000,
            "cache_read_input_tokens": 5000,
            "output_tokens": 300,
        },
        "modelUsage": {"claude-sonnet-5-6": {}},
        "total_cost_usd": 0.25,
    }
    work(vault, ALL + f"print({json.dumps(said)!r})")
    (used,) = auto.load_usage(vault)
    assert (used.agent, used.fresh, used.cached, used.output) == ("equipo", 1020, 5000, 300)
    next((vault / auto.RUNS).glob("20*.log")).unlink()
    shown = auto.usage_in_vault(vault, days=1, by_session=False, now=NOW).mensaje
    assert "6.320" in shown and "0,25" in shown and len(auto.load_usage(vault)) == 1


def test_a_session_without_figures_is_counted_and_said(vault: Path) -> None:
    work(vault, ALL)
    assert (
        "1 sesión(es) sin dato"
        in auto.usage_in_vault(vault, days=1, by_session=True, now=NOW).mensaje
    )


def test_the_tokens_antigravity_reports() -> None:
    log = (
        '{"status":"SUCCESS",'
        '"usage":{"input_tokens":12,"output_tokens":2,"cache_read_tokens":5}}'
    )
    used = auto_core.usage_of("2026-08-12-090000-escribiente", log)
    assert used is not None and (used.total, used.cost) == (19, None)


def test_a_config_with_levels_keeps_the_model_for_judgment() -> None:
    old = """[levels.claude]
rutina = { model = "a", effort = "low" }
criterio = { model = "b", effort = "medium" }
"""
    config = auto_core.parse_config(old)
    assert (config.model, config.effort) == ("b", "medium")


# ------------------------------------------------------- the cadences of the user


def _hook(vault: Path, now: datetime) -> str:
    return auto.hook(vault, harness="claude", payload="", now=now)


def _rent(vault: Path) -> list[str]:
    text = (vault / "PENDIENTES.md").read_text("utf-8")
    return [row.vence for row in todo.filas(text) if row.cuerpo == "pagar el arriendo"]


@pytest.fixture
def installed(tmp_path: Path) -> Path:
    """A vault as the user receives it: nothing turned on, nothing written by hand."""
    vault = init(tmp_path / "v", now=datetime(2026, 9, 4, 9))
    assert not auto.load_config(vault).enabled
    created = cadence.create_in_vault(
        vault,
        name="Arriendo",
        when="el día 10 de cada mes",
        body="pagar el arriendo",
        scope="personal",
        until=None,
        now=datetime(2026, 9, 4, 9),
    )
    assert created.ok, created.mensaje
    _read_context(vault)
    return vault


def test_a_cadence_opens_every_month_by_just_talking(installed: Path) -> None:
    opened = []
    day = datetime(2026, 9, 4, 9)
    while day < datetime(2026, 11, 12):
        if said := _hook(installed, day):
            assert (
                "pagar el arriendo"
                in json.loads(said)["hookSpecificOutput"]["additionalContext"]
            )
            opened.append(day.date().isoformat())
        if any(due <= day.date().isoformat() for due in _rent(installed)):
            assert todo.cerrar_en_vault(installed, body="pagar el arriendo", now=day).ok
        day += timedelta(days=1)
    assert opened == ["2026-10-03", "2026-11-03"] and _rent(installed) == []


def test_the_cadences_are_looked_at_once_a_day_and_never_in_a_session(
    installed: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = datetime(2026, 10, 5, 9)
    assert todo.cerrar_en_vault(installed, body="pagar el arriendo", now=now).ok
    monkeypatch.setenv(auto.RUN_VAR, "x")
    assert auto.start_day(installed, now=now) == "" and _rent(installed) == []
    monkeypatch.delenv(auto.RUN_VAR)
    assert "2026-10-10" in auto.start_day(installed, now=now)
    before = (installed / "PENDIENTES.md").read_text("utf-8")
    assert auto.start_day(installed, now=now) == ""
    assert (installed / "PENDIENTES.md").read_text("utf-8") == before


def test_without_a_hook_the_first_take_opens_them(
    installed: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("TUKU_NOW", "2026-10-05 09:00")
    assert todo.cerrar_en_vault(
        installed, body="pagar el arriendo", now=datetime(2026, 10, 5, 9)
    ).ok
    assert main(["agents", "take", "asistente", "--vault", str(installed)]) == 0
    assert "pagar el arriendo (2026-10-10)" in capsys.readouterr().out


# ------------------------------------------------------------- the period of the user


def _period(vault: Path) -> str | None:
    return period.read((vault / "AHORA.md").read_text("utf-8"))


def _cli(vault: Path, now: datetime, *args: str) -> int:
    return main([*args, "--vault", str(vault)], now=now)


def test_the_week_and_the_weekend_change_by_just_talking(installed: Path) -> None:
    seen = []
    for day in (4, 5, 6, 7, 14):  # friday, saturday, sunday, monday, a week later
        _hook(installed, datetime(2026, 9, day, 9))
        seen.append(_period(installed))
    assert seen == [
        "semana laboral",
        "fin de semana",
        "fin de semana",
        "semana laboral",
        "semana laboral",
    ]
    log = (installed / agentic_core.LOG_FILE).read_text("utf-8")
    # The week nobody opened the vault leaves its weekend in the log.
    assert "período: fin de semana desde 2026-09-12" in log
    assert "período: semana laboral desde 2026-09-14" in log


def test_vacations_hold_until_the_day_after_their_last_one(installed: Path) -> None:
    friday = datetime(2026, 9, 4, 9)
    _hook(installed, friday)
    assert cadence.create_in_vault(
        installed,
        name="Regar",
        when="al entrar en vacaciones",
        body="encargar las plantas",
        scope="personal",
        until=None,
        now=friday,
    ).ok
    args = ("agents", "period", "vacaciones", "--from", "2026-09-05", "--until", "2026-09-22")
    assert _cli(installed, friday, *args) == 0
    assert _period(installed) == "semana laboral"
    said = _hook(installed, datetime(2026, 9, 5, 9))
    assert "vacaciones" in said and "encargar las plantas" in said
    _hook(installed, datetime(2026, 9, 14, 9))
    assert _period(installed) == "vacaciones"
    back = _hook(installed, datetime(2026, 9, 23, 9))
    assert _period(installed) == "semana laboral" and "semana laboral" in back
    _hook(installed, datetime(2026, 9, 26, 9))
    assert _period(installed) == "fin de semana"


def test_a_period_that_starts_today_applies_at_once_and_replaces_what_was_noted(
    installed: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    now = datetime(2026, 9, 9, 9)
    assert _cli(installed, now, "agents", "period", "vacaciones", "--from", "2026-09-10") == 0
    assert _cli(installed, now, "agents", "period", "vacaciones", "--until", "2026-09-11") == 0
    assert _period(installed) == "vacaciones"
    assert [(t.due[:10], t.period) for t in tasks(installed)] == [
        ("2026-09-12", "fin de semana")
    ]
    assert "Reemplaza lo que estaba anotado" in capsys.readouterr().out


def test_shifts_without_fixed_days_ask_what_follows(installed: Path) -> None:
    now = datetime(2026, 9, 9, 9)
    book = ("agents", "stylebook", "set-periods", "turno", "descanso")
    assert _cli(installed, now, *book) == 0
    shift = ("agents", "period", "turno", "--until", "2026-09-15")
    assert _cli(installed, now, *shift) != 0
    assert _cli(installed, now, *shift, "--then", "descanso") == 0
    _hook(installed, datetime(2026, 9, 16, 9))
    assert _period(installed) == "descanso"
    _hook(installed, datetime(2026, 9, 30, 9))
    assert _period(installed) == "descanso"


def test_an_agent_that_finds_the_hook_down_is_told_to_fix_it(
    vault: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def status() -> str:
        return auto.status_in_vault(vault, now=NOW).mensaje

    pulse(vault, "hermes", json.dumps({"cwd": "/"}))
    monkeypatch.delenv(auto.HOOK_VAR)
    for harness in auto_core.HARNESSES:
        assert "no corrió con este mensaje" in pulse(vault, harness)[0]
    assert "hook: todavía no corre" in status()

    monkeypatch.setenv(auto.HOOK_VAR, "1")
    assert pulse(vault, "claude")[0] == ""
    assert "hook: corrió por última vez el" in status()

    monkeypatch.delenv(auto.HOOK_VAR)
    assert pulse(vault, "claude")[0] == ""
    mark = tmp_path / f"{vault.name}_hook"
    old = int(datetime.now().timestamp()) - 20 * 60
    os.utime(mark, (old, old))
    assert "no corrió con este mensaje" in pulse(vault, "claude")[0]
    (vault / "tuku/agents/auto.toml").write_text("hook = false\n" + CONFIG, "utf-8")
    assert pulse(vault, "claude")[0] == ""


@pytest.mark.parametrize("hooked", [True, False])
def test_the_check_passes_only_if_the_session_ran_the_hook(
    vault: Path, monkeypatch: pytest.MonkeyPatch, hooked: bool
) -> None:
    script = T + ("t('pulse','--hook','claude');" if hooked else "") + "t('due')"
    argv = [sys.executable, "-c", f"V={str(vault)!r};{script}"]
    monkeypatch.setattr(auto, "command", lambda *_: argv)
    monkeypatch.setattr(auto, "subprocess", IN_PROCESS)
    result = auto.check_in_vault(vault)
    assert result.ok is hooked, result.mensaje
    assert hooked or "no corrió el hook" in result.mensaje


@pytest.mark.parametrize(("minutes", "touched"), [(3, False), (6, True)])
def test_the_hook_touches_its_mark_only_when_it_is_old(
    vault: Path, tmp_path: Path, minutes: int, touched: bool
) -> None:
    mark = tmp_path / f"{vault.name}_hook"
    mark.touch()
    old = int(datetime.now().timestamp()) - minutes * 60
    os.utime(mark, (old, old))
    pulse(vault, "claude")
    assert (mark.stat().st_mtime != old) is touched


def test_the_hook_asks_for_the_context_again_if_an_hour_later_it_changed(
    vault: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mark = tmp_path / f"{vault.name}_hook"
    asks = "Córrelo antes de responder"

    def an_hour_later() -> None:
        _, print_ = mark.read_text("utf-8").split()
        mark.write_text(f"{datetime.now() - timedelta(minutes=61):%Y-%m-%dT%H:%M:%S} {print_}")

    def write(text: str) -> None:
        (vault / "AHORA.md").write_text(f"# Actividad diaria\n\n{text}\n", "utf-8")

    an_hour_later()
    assert pulse(vault, "claude")[0] == "", "nothing changed"
    write("Empezó el turno.")
    assert pulse(vault, "claude")[0] == "", "and the hour starts again"

    an_hour_later()
    for _ in range(2):
        assert asks in pulse(vault, "claude")[0], "until the agent runs it"
    assert _cli(vault, NOW, "context", "todo") == 0
    assert asks in pulse(vault, "claude")[0], "one topic is not it"
    with monkeypatch.context() as m:
        m.setenv(auto.RUN_VAR, str(tmp_path / "run"))
        assert _cli(vault, NOW, "context") == 0
    assert asks in pulse(vault, "claude")[0], "a background session is not the chat"

    hooked = mark.stat().st_mtime
    assert _cli(vault, NOW, "context") == 0
    assert mark.stat().st_mtime == hooked, "reading it is not a run of the hook"
    assert pulse(vault, "claude")[0] == ""

    mark.unlink()
    assert asks in pulse(vault, "claude")[0], "nobody knows when it was read"
