"""The automatic work of the agents, with fake sessions, a fake clock and a throwaway vault."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from tuku import agentic_core, auto, auto_core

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
[levels.claude]
rutina = { model = "m", effort = "low" }
criterio = { model = "m", effort = "medium" }
"""
ROW = "| abierta | 2026-08-12 06:00 | conserje | 0 | `limpiar` | |"
TAKE = "from tuku.cli import main; main(['agents','take','conserje','--vault',V]);"
DROP = (
    "import pathlib; p=pathlib.Path(V)/'tuku/agents/TAREAS.md';"
    "p.write_text(''.join(l for l in p.read_text().splitlines(True) if 'en curso' not in l));"
)


@pytest.fixture(autouse=True)
def outside_a_session(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(auto.RUN_VAR, raising=False)
    monkeypatch.setenv("TUKU_NOW", "2026-08-12 09:00")


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    agents = tmp_path / "tuku" / "agents"
    agents.mkdir(parents=True)
    (tmp_path / "AHORA.md").write_text("# AHORA\n", encoding="utf-8")
    (tmp_path / "LIBRO-DE-ESTILO.md").write_text("# Libro\n", encoding="utf-8")
    (agents / "TAREAS.md").write_text(agentic_core.EMPTY_TASKS + ROW + "\n", encoding="utf-8")
    (agents / "PIZARRA.md").write_text(BOARD, encoding="utf-8")
    (agents / "auto.toml").write_text(CONFIG, encoding="utf-8")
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


def work(vault: Path, *scripts: str) -> tuple[Clock, list[str]]:
    """Runs the worker; session N runs `scripts[N]` (the last one repeats)."""
    clock = Clock()
    levels: list[str] = []

    def build(_v: Path, _c: object, _text: str, level: str, _m: object) -> list[str]:
        script = scripts[min(len(levels), len(scripts) - 1)]
        levels.append(level)
        return [sys.executable, "-c", f"V={str(vault)!r};{script}"]

    auto.Worker(vault, clock, sleep=clock.sleep, build=build).run()
    return clock, levels


def tasks(vault: Path) -> list[agentic_core.Task]:
    return agentic_core.parse_tasks((vault / "tuku/agents/TAREAS.md").read_text("utf-8"))


def board(vault: Path) -> str:
    return (vault / "tuku/agents/PIZARRA.md").read_text("utf-8")


def post(vault: Path, line: str) -> None:
    (vault / "tuku/agents/PIZARRA.md").write_text(board(vault) + line + "\n", "utf-8")


# ----------------------------------------------------------------------- the worker


def test_a_done_task_ends_the_work_in_one_session(vault: Path) -> None:
    clock, levels = work(vault, TAKE + DROP)
    assert tasks(vault) == [] and levels == ["rutina"] and clock.slept == []


def test_a_session_that_does_not_open_waits_pauses_and_never_blames_the_task(
    vault: Path,
) -> None:
    clock, levels = work(vault, "import sys; sys.exit('Error: sesión vencida')")
    assert clock.slept == [5, 15, 60] and len(levels) == 4
    assert (tasks(vault)[0].state, tasks(vault)[0].attempts) == ("abierta", 0)
    assert board(vault).count("sesión vencida") == 1
    assert work(vault, TAKE + DROP)[1] == []
    assert auto.resume_in_vault(vault).ok
    assert work(vault, TAKE + DROP)[1] == ["rutina"]


def test_a_missing_command_counts_as_not_opened(vault: Path) -> None:
    session = auto.open_session(["no-existe-xyz"], vault, name="x", minutes=1)
    assert not session.opened and session.code is None and "no-existe-xyz" in session.error


@pytest.mark.parametrize("end", ["sys.exit('Error: falló a medias')", "pass"])
def test_a_task_left_undone_is_blocked_at_the_third_attempt(vault: Path, end: str) -> None:
    """Whatever the exit code says: the row is still there."""
    clock, levels = work(vault, f"import sys;{TAKE}{end}")
    assert levels == ["rutina", "criterio", "criterio"] and clock.slept == [5, 5]
    assert (tasks(vault)[0].state, tasks(vault)[0].attempts) == ("bloqueada", 3)
    assert board(vault).count("quedó bloqueada") == 1


def test_a_session_that_hangs_is_closed(vault: Path) -> None:
    session = auto.open_session(
        [sys.executable, "-c", "import time; time.sleep(60)"], vault, name="x", minutes=0.01
    )
    assert session.code is None and "superó" in session.error


def test_a_task_put_off_is_picked_up_later_without_counting_an_attempt(vault: Path) -> None:
    delay = "main(['agents','release','conserje','--delay','5','--vault',V]);"
    clock, levels = work(vault, TAKE + delay, TAKE + DROP.replace("'en curso'", "'conserje'"))
    assert levels == ["rutina", "rutina"] and clock.slept == [5] and tasks(vault) == []


def test_a_dead_worker_leaves_its_tasks_to_the_next(vault: Path) -> None:
    path = vault / "tuku/agents/TAREAS.md"
    key = auto_core.key_of(tasks(vault)[0])
    path.write_text(path.read_text("utf-8").replace("| abierta", "| en curso"), "utf-8")
    auto.save_state(vault, {"current": [list(key)]})
    assert work(vault, TAKE + DROP)[1] == ["rutina"] and tasks(vault) == []


def test_the_daily_cap_stops_and_tells_once(vault: Path) -> None:
    auto.save_state(vault, {"runs": {"2026-08-12": 8}})
    assert work(vault, "pass")[1] == [] and work(vault, "pass")[1] == []
    assert board(vault).count("tope de 8") == 1


def test_only_one_worker_at_a_time(vault: Path) -> None:
    with auto.lock(vault) as mine:
        assert mine and work(vault, TAKE + DROP)[1] == []


def test_the_mark_of_the_board_moves_only_if_the_session_ended_well(vault: Path) -> None:
    (vault / "tuku/agents/TAREAS.md").write_text(agentic_core.EMPTY_TASKS, "utf-8")
    post(vault, "- (2026-08-12 08:30, 🔭 → 🧹) revisa el radar")
    _, levels = work(vault, f"import sys;{TAKE}sys.exit(1)", TAKE)
    assert levels == ["rutina", "criterio"]
    assert 'conserje: "2026-08-12 08:30"' in board(vault)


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


def test_a_note_to_oneself_and_a_message_for_the_user_wake_nobody() -> None:
    text = BOARD + (
        "- (2026-08-12 08:10, 🧹 → 🧹) nota\n- (2026-08-12 08:20, 🧹 → usuario) aviso\n"
    )
    background = [a for a in auto_core.EMOJI if a != "asistente"]
    assert not any(auto_core.unread(text, a, NOW) for a in background)
    assert len(auto_core.unread(text, "asistente", NOW)) == 1


def test_a_receipt_wakes_nobody_but_is_read_with_the_next_work() -> None:
    text = BOARD + "- (2026-08-12 08:10, 🪶 → 🧹) hecho: quedó en la nota\n"
    assert auto_core.job_of("", text, "conserje", NOW) is None
    text += "- (2026-08-12 08:20, 🔭 → 🧹) revisa el radar\n"
    job = auto_core.job_of("", text, "conserje", NOW)
    assert job is not None and len(job.messages) == 2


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
    monkeypatch.setenv(auto.RUN_VAR, "x")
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
    argv = auto.command(vault, config, "hola", "criterio", metas)
    assert argv[argv.index("--effort") + 1] == "medium"
    assert "Read(//x/**)" in argv and "Bash(hostname)" in argv and "dontAsk" in argv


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
    work(vault, TAKE + DROP + f"print({json.dumps(said)!r})")
    (used,) = auto.load_usage(vault)
    assert (used.agent, used.fresh, used.cached, used.output) == ("conserje", 1020, 5000, 300)
    next((vault / auto.RUNS).glob("20*.log")).unlink()
    shown = auto.usage_in_vault(vault, days=1, by_session=False, now=NOW).mensaje
    assert "6.320" in shown and "0,25" in shown and len(auto.load_usage(vault)) == 1


def test_a_session_without_figures_is_counted_and_said(vault: Path) -> None:
    work(vault, TAKE + DROP)
    assert "1 sesión(es) sin dato" in auto.usage_in_vault(
        vault, days=1, by_session=True, now=NOW
    ).mensaje


def test_the_tokens_antigravity_reports() -> None:
    log = (
        '{"status":"SUCCESS",'
        '"usage":{"input_tokens":12,"output_tokens":2,"cache_read_tokens":5}}'
    )
    used = auto_core.usage_of("2026-08-12-090000-escriba", log)
    assert used is not None and (used.total, used.cost) == (19, None)
