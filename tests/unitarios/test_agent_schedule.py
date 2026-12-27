"""Cuándo vence la próxima tarea de una cadencia de agentes."""

from datetime import datetime, time

import pytest

from tuku import agent_schedule, agentic_core

NOW = datetime(2026, 8, 12, 9, 0)  # miércoles
SIX = time(6)


@pytest.mark.parametrize(
    ("when", "due"),
    [
        ("cada día (desde `day_starts`)", "2026-08-13 06:00"),
        ("cada día a las 07:00, 13:00 y 23:30", "2026-08-12 13:00"),
        ("cada día, cada hora entre las 08:00 y las 20:00", "2026-08-12 10:00"),
        ("cada 2 días a las 12:00", "2026-08-14 12:00"),
        ("cada viernes temprano", "2026-08-14 06:00"),
        ("cada miércoles", "2026-08-19 06:00"),
        ("los días 1 y 15 de cada mes", "2026-08-15 06:00"),
        ("los días 1 y 12 de cada mes a las 10:00", "2026-08-12 10:00"),
        ("el día 10 de abril y junio", "2027-04-10 06:00"),
        ("al abrir cada período productivo (sin vacaciones)", None),
        ("cada día a las 25:00", None),
        ("los días 0 y 40 de cada mes", None),
        ("de vez en cuando", None),
        ("", None),
    ],
)
def test_next_at(when: str, due: str | None) -> None:
    at = agent_schedule.next_at(when, now=NOW, day_starts=SIX)
    assert (f"{at:%Y-%m-%d %H:%M}" if at else None) == due


CADENCES = """## 🛠️ CUÑADO
### 1. Sesiones
**Cuándo:** cada día a las 07:00 y 13:00
**Texto:** ejecutar skill [`sesiones`](x)
### 2. Rara
**Cuándo:** cuando se pueda
**Texto:** ejecutar skill [`rara`](x)
"""


def table(*rows: str) -> str:
    return agentic_core.EMPTY_TASKS + "".join(f"{r}\n" for r in rows)


def test_a_later_row_already_written_is_kept_and_no_other_is_added() -> None:
    row = "| en curso | 2026-08-12 07:00 | cuñado | 0 | `sesiones` |  |"
    later = "| abierta | 2026-08-12 23:30 | cuñado | 0 | `sesiones` |  |"
    (task, _) = agentic_core.parse_tasks(tasks := table(row, later))
    assert agent_schedule.close(tasks, CADENCES, task, now=NOW, day_starts=SIX) == (
        table(later),
        None,
    )


def test_missing_adds_what_has_a_date_and_names_what_has_not() -> None:
    tasks, added, unknown = agent_schedule.missing(table(), CADENCES, now=NOW, day_starts=SIX)
    assert [t.due for t in agentic_core.parse_tasks(tasks)] == ["2026-08-12 13:00"]
    assert ([c.skill for c in added], [c.skill for c in unknown]) == (["sesiones"], ["rara"])
    assert agent_schedule.missing(tasks, CADENCES, now=NOW, day_starts=SIX)[0] == tasks
