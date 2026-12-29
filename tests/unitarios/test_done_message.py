"""`tuku agents done` in a chat and `tuku agents message`."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from tuku import agentic, agentic_core, auto


def test_in_a_chat_done_closes_the_task_taken_and_message_reaches_the_board(
    tmp_path: Path,
) -> None:
    now = datetime(2026, 8, 12, 9, 0)
    agents = tmp_path / "tuku" / "agents"
    agents.mkdir(parents=True)
    tasks = (
        agentic_core.EMPTY_TASKS.rstrip()
        + "\n| en curso | 2026-08-12 06:00 | conserje | 0 |  | ordenar |\n"
        + "| en curso | 2026-08-12 06:00 | conserje | 0 |  | revisar |\n"
    )
    (agents / "TAREAS.md").write_text(tasks, "utf-8")
    (agents / "PIZARRA.md").write_text("---\ntype: Board\n---\n", "utf-8")

    two = auto.done_in_vault(tmp_path, now=now, level="conserje")
    auto.done_in_vault(tmp_path, now=now, level="conserje", match="ordenar")
    agentic.message_in_vault(
        tmp_path, sender="conserje", receiver="escribiente", body="link roto", now=now
    )

    assert "--match" in two.mensaje
    left = (agents / "TAREAS.md").read_text("utf-8")
    assert "ordenar" not in left and "revisar" in left
    board = (agents / "PIZARRA.md").read_text("utf-8")
    assert "- (2026-08-12 09:00, 🧹 → 🪶) link roto" in board
