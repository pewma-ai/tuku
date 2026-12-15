"""Los períodos sobre un vault: el tick, la cadena de tareas y los comandos, sin git."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import assistant, assistant_core, init, period, todo
from tuku.cli import EXITO, RECHAZO, main

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent

CADENCES = """\
---
type: Cadences
description: "Lo que vuelve en personal."
---

## Avisar al colegio

**Cuándo:** al entrar en fin de semana
**Emite:** pendiente con fecha
**Texto:** avisar al colegio que no despacho
"""

FRI = datetime(2026, 10, 9, 8, 30)
SAT = datetime(2026, 10, 10, 8, 30)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    (v / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    return v


def snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def run(vault: Path, now: datetime, *args: str) -> int:
    return main([*args, "--vault", str(vault)], now=now)


def ahora_period(vault: Path) -> str | None:
    return period.read((vault / "AHORA.md").read_text("utf-8"))


def tasks_of(vault: Path) -> list[assistant_core.Task]:
    return assistant_core.parse_tasks((vault / assistant_core.TASKS_FILE).read_text("utf-8"))


def test_the_chain_runs_from_a_friday_decision_to_the_saturday_tick(vault: Path) -> None:
    open_task = ["assistant", "task", "open", "--body", "iniciar el fin de semana"]
    assert (
        run(vault, FRI, *open_task, "--period", "fin de semana", "--due", "2026-10-10") == EXITO
    )
    [task] = tasks_of(vault)
    assert (task.due, task.period, task.state) == ("2026-10-10", "fin de semana", "abierta")
    assert assistant.next_task_in_vault(vault, now=FRI).ok is False  # aún no vence
    assert ahora_period(vault) is None

    assert assistant.day_in_vault(vault, now=SAT).ok
    assert ahora_period(vault) == "fin de semana"
    assert [t.detail for t in tasks_of(vault)] == ["redactar el plan del período fin de semana"]
    log = (vault / assistant_core.LOG_FILE).read_text("utf-8")
    assert "período: fin de semana desde 2026-10-10" in log
    rows = [
        (f.cuerpo, f.vence) for f in todo.filas((vault / "PENDIENTES.md").read_text("utf-8"))
    ]
    assert rows == [("avisar al colegio que no despacho", "2026-10-10")]
    # las vistas rehechas y el archivo siguen sanos con `period` en el frontmatter
    assert "Pendientes de los próximos 7 días" in (vault / "AHORA.md").read_text("utf-8")
    assert main(["doctor", "--vault", str(vault)], now=SAT) == EXITO

    before = snapshot(vault)
    assert assistant.day_in_vault(vault, now=datetime(2026, 10, 10, 21, 0)).ok
    assert snapshot(vault) == before


def test_the_period_survives_archiving_and_other_commands(vault: Path) -> None:
    run(vault, FRI, "assistant", "task", "open", "--body", "x", "--period", "fin de semana")
    assistant.day_in_vault(vault, now=FRI)
    assert ahora_period(vault) == "fin de semana"
    run(vault, FRI, "entry", "create", "--body", "Armé los pedidos.", "--scope", "personal")
    # tres semanas después: el día de arriba ya salió de la ventana y se archivó
    later = datetime(2026, 11, 2, 8, 30)
    assistant.day_in_vault(vault, now=later)
    assert any((vault / "bitacoras").glob("bitacora-*.md"))
    assert ahora_period(vault) == "fin de semana"


def test_a_dictation_sets_a_task_for_tomorrow_and_one_for_the_return(vault: Path) -> None:
    book = ["assistant", "stylebook", "set-periods"]
    assert run(vault, FRI, *book, "semana laboral", "fin de semana", "vacaciones") == EXITO
    opened = ["assistant", "task", "open", "--body"]
    run(
        vault,
        FRI,
        *opened,
        "iniciar el fin de semana",
        "--period",
        "fin de semana",
        "--due",
        "2026-10-10",
    )
    run(
        vault,
        FRI,
        *opened,
        "iniciar vacaciones",
        "--period",
        "vacaciones",
        "--due",
        "2026-10-10",
    )
    run(vault, FRI, *opened, "volver", "--period", "semana laboral", "--due", "2026-10-23")
    assert [(t.due, t.period) for t in tasks_of(vault)] == [
        ("2026-10-10", "vacaciones"),
        ("2026-10-23", "semana laboral"),
    ]


def test_task_open_rejects_a_period_the_book_does_not_declare(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = run(vault, FRI, "assistant", "task", "open", "--body", "x", "--period", "turno")
    assert code == RECHAZO and "«turno» no es un período del libro" in capsys.readouterr().err
    assert tasks_of(vault) == []


def test_task_update_by_the_cli_blocks_after_three_attempts(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run(vault, FRI, "assistant", "task", "open", "--body", "revisar enlaces")
    update = ["assistant", "task", "update", "revisar enlaces"]
    assert run(vault, FRI, *update, "--attempts", "1") == EXITO
    assert run(vault, FRI, *update, "--attempts", "2", "--status", "en curso") == EXITO
    assert assistant.next_task_in_vault(vault, now=FRI).ok is False  # en curso: no es de `next`
    assert run(vault, FRI, *update, "--attempts", "3") == EXITO
    [task] = tasks_of(vault)
    assert (task.state, task.attempts) == ("bloqueada", 3)
    assert "quedó en la bitácora para el autor" in capsys.readouterr().out
    log = (vault / assistant_core.LOG_FILE).read_text("utf-8")
    assert "- [ ] (08:30) tarea bloqueada tras 3 intento(s) fallido(s): revisar enlaces" in log
    assert run(vault, FRI, "assistant", "task", "next") == RECHAZO
    assert run(vault, FRI, *update) == RECHAZO
    assert "no hay nada que cambiar" in capsys.readouterr().err
    assert run(
        vault, FRI, "assistant", "task", "update", "inexistente", "--status", "abierta"
    ) == (RECHAZO)
