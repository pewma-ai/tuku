"""El reporte y el plan de un período: el núcleo sobre texto y los comandos sobre un vault."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA, tarea_de_periodo
from tuku import agentic, agentic_core, capitulos, config, init, report, todo
from tuku import report_core as core
from tuku.cli import EXITO, main
from tuku.plan import Change, State
from tuku.resultado import Resultado
from tuku.scope_tree import Tree

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"

LOG = """\
---
type: Assistant Log
---

**Último día procesado:** 2026-10-23

## 2026-10-23

- (06:00) período: semana laboral desde 2026-10-23 (antes: vacaciones)

## 2026-10-10

- (06:00) período: vacaciones desde 2026-10-10 (antes: semana laboral)
- (06:00) período: vacaciones desde 2026-10-10 (antes: semana laboral)

## 2026-10-05

- [ ] (06:00) período: semana laboral desde 2026-10-05
"""

PATHS = {"negocio": "ambitos/negocio/negocio.md", "personal": "ambitos/personal/personal.md"}


# ------------------------------------------------------------ where a period lies


def test_spans_end_the_day_before_the_next_period_and_ignore_repeats() -> None:
    found = core.spans(LOG)
    assert [(s.name, s.start.isoformat(), s.end) for s in found] == [
        ("semana laboral", "2026-10-05", date(2026, 10, 9)),
        ("vacaciones", "2026-10-10", date(2026, 10, 22)),
        ("semana laboral", "2026-10-23", None),
    ]
    assert found[1].before == "semana laboral"
    assert core.spans("sin períodos") == []


def test_the_plan_period_is_the_one_in_course_or_the_one_named() -> None:
    today = date(2026, 10, 23)
    assert core.plan_span(LOG, "semana laboral", name=None, today=today) == (
        "semana laboral",
        date(2026, 10, 23),
        None,
    )
    assert core.plan_span(LOG, None, name="vacaciones", today=today) == (
        "vacaciones",
        date(2026, 10, 10),
        date(2026, 10, 22),
    )
    assert core.plan_span("", "turno", name=None, today=today) == ("turno", today, None)
    assert isinstance(core.plan_span("", None, name=None, today=today), Resultado)


# ------------------------------------------------------------- the plan as text

TODO = """\
---
type: Todo
---

| Horizonte | Vence | Creado | Autor | Ámbito | Detalle |
| --- | --- | --- | --- | --- | --- |
|con fecha|2026-10-08|2026-10-05||[personal](ambitos/personal/personal.md)|revisar la bodega|
"""


def test_plan_chapter_and_build_write_the_plan_and_keep_what_the_agent_wrote() -> None:
    assert (
        core.report_path(date(2026, 12, 1), date(2026, 12, 6), "turno")
        == "reportes/periodos/2026-12-01_2026-12-06_turno.md"
    )
    assert (
        core.report_path(date(2026, 10, 23), date(2026, 10, 29), "Semana Laboral")
        == "reportes/periodos/2026-10-23_2026-10-29_semana-laboral.md"
    )
    body = core.plan_chapter(late=["- b"])
    plan_text = "\n".join(body)
    assert plan_text.count(core.TO_WRITE) == 3
    assert "### Atrasado del período anterior\n\n- b" in plan_text
    assert "Pendientes con fecha en el período" not in plan_text
    assert "Cadencias que emiten en el período" not in plan_text
    assert not plan_text.endswith("\n")

    text = core.build(
        None,
        name="vacaciones",
        start=date(2026, 10, 10),
        end=None,
        description=core.description_of("vacaciones", date(2026, 10, 10), None),
        title=core.title_of("vacaciones", date(2026, 10, 10), None),
        fresh={core.PLAN: body},
    )
    assert text.startswith('---\ntype: Report\ndescription: "Plan del período vacaciones')
    assert "to:" not in text
    assert [c.nombre for c in capitulos.separar(text)] == [core.PLAN]
    assert core.pending_chapters(text) == [core.PLAN]
    written = text.replace("period: vacaciones", "period: vacaciones\ntags: [x]")
    written += "\n## TL;DR\n\nA mano.\n"
    again = core.build(
        written,
        name="vacaciones",
        start=date(2026, 10, 10),
        end=date(2026, 10, 22),
        description="Plan.",
        title="Período vacaciones",
        fresh={core.PLAN: ["Otra cosa."]},
    )
    assert "tags: [x]" in again and "to: 2026-10-22" in again
    assert "Otra cosa." not in again and again.rstrip().endswith("A mano.")


def test_the_review_is_logged_once_it_opens() -> None:
    text = core.review_plan_text("vacaciones", date(2026, 10, 10))
    assert text == "revisar el plan del período vacaciones (desde 2026-10-10)"
    log = f"- (08:40) abrí el pendiente «{text}» al escribir.\n"
    assert core.logged_open(log, text) and not core.logged_open(None, text)
    assert not core.logged_open(log, "revisar el plan del período otro (desde 2026-10-10)")


def test_the_planner_opens_the_review_pending_and_logs_it() -> None:
    state = State(
        Tree(
            Path(),
            frozenset({"personal"}),
            PATHS,
            frozenset({"personal"}),
        ),
        logbook=(
            "---\ntype: Logbook\n---\n# Actividad diaria\n\n## Lunes 26 de octubre\n\n"
            "- [personal](ambitos/personal/personal.md): (08:00) Hola.\n"
        ),
        todo=TODO,
        horizons=("esta semana",),
    )
    change = report.plan_plan(
        state,
        name="vacaciones",
        start=date(2026, 10, 10),
        end=date(2026, 10, 22),
        log=LOG,
        existing=None,
        window_days=14,
        scope="personal",
        now=datetime(2026, 10, 23, 8, 0),
    )
    assert isinstance(change, Change)
    assert next(iter(change.files)) == "reportes/periodos/2026-10-10_2026-10-22_vacaciones.md"
    assert (
        "revisar el plan del período vacaciones (desde 2026-10-10)"
        in change.files["PENDIENTES.md"]
    )
    assert "abrí el pendiente" in change.files["tuku/agents/BITACORA.md"]
    assert "revisar la bodega" in change.files[next(iter(change.files))]


# ------------------------------------------------------------- over a vault

SAT = datetime(2026, 10, 10, 8, 30)
FRI = datetime(2026, 10, 23, 8, 30)
CADENCES = """\
---
type: Cadences
description: "Lo que vuelve en personal."
---

## Pago Previred

**Cuándo:** el día 28 de cada mes
**Emite:** pendiente con fecha
**Texto:** pagar las cotizaciones en Previred
"""


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    (v / "ambitos" / "personal" / "CADENCIAS.md").write_text(CADENCES, encoding="utf-8")
    return v


def run(vault: Path, now: datetime, *args: str) -> int:
    return main([*args, "--vault", str(vault)], now=now)


def snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def tasks_of(vault: Path) -> list[str]:
    text = (vault / agentic_core.TASKS_FILE).read_text("utf-8")
    return [t.detail for t in agentic_core.parse_tasks(text)]


def open_todos(vault: Path) -> list[str]:
    return [f.cuerpo for f in todo.filas((vault / "PENDIENTES.md").read_text("utf-8"))]


def enter(vault: Path, name: str, day: str, now: datetime) -> None:
    tarea_de_periodo(vault, name, day)
    assert agentic.day_in_vault(vault, now=now.replace(day=int(day[-2:]))).ok


def reach_the_end_of_a_period(vault: Path) -> None:
    """The weekend becomes a work week: `fin de semana` from the 10th to the 22nd."""
    book = ["agents", "stylebook", "set-periods", "semana laboral", "fin de semana"]
    assert run(vault, SAT, *book) == EXITO
    # Periods by date only: the weekly rhythm would end the work week on Friday.
    path = vault / "LIBRO-DE-ESTILO.md"
    lines = path.read_text("utf-8").splitlines(keepends=True)
    path.write_text("".join(x for x in lines if not x.startswith("period_starts:")), "utf-8")
    enter(vault, "fin de semana", "2026-10-10", SAT)
    tuesday = datetime(2026, 10, 13, 10, 0)
    run(vault, tuesday, "entry", "create", "--body", "Armé los pedidos.", "--scope", "personal")
    tarea_de_periodo(vault, "semana laboral", "2026-10-23", "volver")
    assert agentic.day_in_vault(vault, now=FRI).ok


def test_plan_lists_items_opens_the_review_and_keeps_what_was_written(vault: Path) -> None:
    reach_the_end_of_a_period(vault)
    run(
        vault,
        FRI,
        "todo",
        "open",
        "--body",
        "enviar la cotización",
        "--scope",
        "personal",
        "--due",
        "2026-10-20",
    )
    assert run(vault, FRI, "agents", "plan") == EXITO
    text = (
        vault / "reportes" / "periodos" / "2026-10-23_2026-10-29_semana-laboral.md"
    ).read_text("utf-8")
    assert 'generated: { by: "agent:estratega", at: 2026-10-23 }\n' in text
    assert 'x-tuku-authors: ["agent:estratega"]\n' in text
    assert "### Atrasado del período anterior" in text
    assert "enviar la cotización (vence 2026-10-20;" in text
    assert "Pendientes con fecha en el período" not in text
    assert "Cadencias que emiten en el período" not in text
    assert "### Intención del período\n\nPor redactar." in text
    assert [c.nombre for c in capitulos.separar(text)] == [core.PLAN]
    assert (
        open_todos(vault).count("revisar el plan del período semana laboral (desde 2026-10-23)")
        == 1
    )
    before = snapshot(vault)
    assert run(vault, FRI, "agents", "plan", "--agent", "reportero") == EXITO
    assert snapshot(vault) == before
    assert main(["doctor", "--vault", str(vault)], now=FRI) == EXITO

    assert (
        run(vault, FRI, "agents", "plan", "--period", "fin de semana", "--agent", "reportero")
        == EXITO
    )
    path = vault / "reportes" / "periodos" / "2026-10-10_2026-10-22_fin-de-semana.md"
    planned = path.read_text("utf-8")
    assert 'generated: { by: "agent:reportero", at: 2026-10-23 }\n' in planned
    assert 'x-tuku-authors: ["agent:reportero"]\n' in planned
    assert "to: 2026-10-22" in planned and "Plan del período" in planned
    path.write_text(planned.replace(core.TO_WRITE, "Cuidar la caja.", 1), encoding="utf-8")
    kept = snapshot(vault)
    assert run(vault, FRI, "agents", "plan", "--period", "fin de semana") == EXITO
    assert snapshot(vault) == kept
    assert "Cuidar la caja." in path.read_text("utf-8")


def test_a_book_that_still_carries_reports_is_tolerated() -> None:
    old = "## Valores\n\n```yaml\nreports: [período]\n```\n"
    assert config.problemas_de_valores(config.valores_del_libro(old)) == []


def test_build_preserves_generated_and_merges_authors_on_existing_files() -> None:
    created = core.build(
        None,
        name="turno",
        start=date(2026, 10, 10),
        end=date(2026, 10, 15),
        description="Plan.",
        title="Período turno",
        fresh={core.PLAN: ["Contenido."]},
        agent="estratega",
        generated_at=date(2026, 10, 23),
    )
    assert 'generated: { by: "agent:estratega", at: 2026-10-23 }\n' in created
    assert 'x-tuku-authors: ["agent:estratega"]\n' in created

    legacy = (
        "---\n"
        "type: Report\n"
        'description: "Previo."\n'
        "period: turno\n"
        "from: 2026-10-10\n"
        "---\n\n"
        "# Período turno\n\n"
        "## Cierre\n\nHecho.\n"
    )
    updated_legacy = core.build(
        legacy,
        name="turno",
        start=date(2026, 10, 10),
        end=date(2026, 10, 15),
        description="Plan.",
        title="Período turno",
        fresh={core.PLAN: ["Nuevo plan."]},
        agent="estratega",
        generated_at=date(2026, 10, 23),
    )
    assert "generated:" not in updated_legacy
    assert "x-tuku-authors:" not in updated_legacy
    assert "## Plan\n\nNuevo plan." in updated_legacy

    with_meta = (
        "---\n"
        "type: Report\n"
        'description: "Previo."\n'
        "period: turno\n"
        "from: 2026-10-10\n"
        'generated: { by: "agent:reportero", at: 2026-10-01 }\n'
        'x-tuku-authors: ["agent:reportero"]\n'
        "---\n\n"
        "# Período turno\n\n"
        "## Cierre\n\nHecho.\n"
    )
    merged = core.build(
        with_meta,
        name="turno",
        start=date(2026, 10, 10),
        end=date(2026, 10, 15),
        description="Plan.",
        title="Período turno",
        fresh={core.PLAN: ["Nuevo plan."]},
        agent="estratega",
        generated_at=date(2026, 10, 23),
    )
    assert 'generated: { by: "agent:reportero", at: 2026-10-01 }\n' in merged
    assert 'x-tuku-authors: ["agent:reportero", "agent:estratega"]\n' in merged

    # Does not duplicate when the agent is already listed or when no chapter is added.
    no_dup = core.build(
        merged,
        name="turno",
        start=date(2026, 10, 10),
        end=date(2026, 10, 15),
        description="Plan.",
        title="Período turno",
        fresh={core.PLAN: ["Otro plan."]},
        agent="escribiente",
        generated_at=date(2026, 10, 24),
    )
    assert 'generated: { by: "agent:reportero", at: 2026-10-01 }\n' in no_dup
    assert 'x-tuku-authors: ["agent:reportero", "agent:estratega"]\n' in no_dup

    already_listed = core.build(
        with_meta,
        name="turno",
        start=date(2026, 10, 10),
        end=date(2026, 10, 15),
        description="Plan.",
        title="Período turno",
        fresh={core.PLAN: ["Nuevo plan."]},
        agent="reportero",
        generated_at=date(2026, 10, 23),
    )
    assert 'x-tuku-authors: ["agent:reportero"]\n' in already_listed
