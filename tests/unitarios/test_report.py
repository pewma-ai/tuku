"""El reporte y el plan de un período: el núcleo sobre texto y los comandos sobre un vault."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import assistant, assistant_core, capitulos, config, init, report, todo, todo_core
from tuku import report_core as core
from tuku.cli import EXITO, RECHAZO, main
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


def test_the_range_without_options_is_the_last_closed_period() -> None:
    rng = core.report_range(
        LOG, "semana laboral", start=None, end=None, name=None, today=date(2026, 10, 23)
    )
    assert rng == core.Range("vacaciones", date(2026, 10, 10), date(2026, 10, 22))
    by_name = core.report_range(
        LOG,
        None,
        start=None,
        end=None,
        name="Semana Laboral",
        today=date(2026, 10, 23),
        periods=("semana laboral", "vacaciones"),
    )
    assert by_name == core.Range("semana laboral", date(2026, 10, 5), date(2026, 10, 9))


def test_an_explicit_range_takes_its_period_from_the_log_or_the_vault() -> None:
    today = date(2026, 10, 25)
    rng = core.report_range(
        LOG, "semana laboral", start="2026-10-12", end="2026-10-14", name=None, today=today
    )
    assert rng == core.Range("vacaciones", date(2026, 10, 12), date(2026, 10, 14))
    open_ended = core.report_range(
        "", "turno", start="2026-10-12", end=None, name=None, today=today
    )
    assert open_ended == core.Range("turno", date(2026, 10, 12), today)


@pytest.mark.parametrize(
    ("log", "current", "start", "end", "message"),
    [
        ("", None, None, None, "ni un rango"),
        (
            LOG.split("## 2026-10-23")[0]
            + "## 2026-10-05\n\n- (06:00) período: a desde 2026-10-05\n",
            "a",
            None,
            None,
            "no registra un período cerrado",
        ),
        (LOG, None, None, "2026-10-14", "`--to` va con `--from`"),
        (LOG, None, "mañana", None, "no es una fecha"),
        (LOG, None, "2026-10-14", "2026-10-01", "termina antes de empezar"),
        ("", None, "2026-10-14", "2026-10-15", "--period VALOR"),
    ],
)
def test_the_range_rejects_with_the_correction(
    log: str, current: str | None, start: str | None, end: str | None, message: str
) -> None:
    rejected = core.report_range(
        log, current, start=start, end=end, name=None, today=date(2026, 10, 25)
    )
    assert isinstance(rejected, Resultado) and message in rejected.mensaje


def test_an_unknown_period_is_rejected_with_the_book_vocabulary() -> None:
    rejected = core.report_range(
        LOG,
        None,
        start=None,
        end=None,
        name="viaje",
        today=date(2026, 10, 23),
        periods=("semana laboral", "vacaciones"),
    )
    assert isinstance(rejected, Resultado) and "«vacaciones»" in rejected.mensaje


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


def test_the_report_path_uses_the_start_day_and_a_plain_name() -> None:
    assert core.report_path(date(2026, 12, 1), "turno") == "reportes/2026-12-01-turno.md"
    assert (
        core.report_path(date(2026, 10, 23), "Semana Laboral")
        == "reportes/2026-10-23-semana-laboral.md"
    )


# --------------------------------------------------------- what a range contains

LINES = [
    (
        date(2026, 10, 12),
        "- [negocio](ambitos/negocio/negocio.md): (11:50) Escribí a Gloria.",
        "AHORA.md",
    ),
    (
        date(2026, 10, 13),
        "- [negocio](../ambitos/negocio/negocio.md): **Señal:** bajan las ventas.",
        "bitacoras/b.md",
    ),
    (
        date(2026, 10, 14),
        "- [personal](ambitos/personal/personal.md): **Pendiente:** ~~pagar Previred~~ lo pagué",  # noqa: E501
        "AHORA.md",
    ),
    (
        date(2026, 10, 15),
        "- [personal](ambitos/personal/personal.md): (09:00) **Pendiente:** llamar al banco",
        "AHORA.md",
    ),
    (date(2026, 10, 16), "- Sin ámbito, un hecho.", "AHORA.md"),
]

TODO = """\
---
type: Todo
---

| Horizonte | Vence | Creado | Autor | Ámbito | Detalle |
| --- | --- | --- | --- | --- | --- |
|con fecha|2026-09-01|2026-08-30||[negocio](ambitos/negocio/negocio.md)|cobrar [G](g.md)|
|con fecha|2026-10-30|2026-10-15||[personal](ambitos/personal/personal.md)|llamar al banco|
|con fecha|2026-10-18|2026-10-12||[personal](ambitos/personal/personal.md)|revisar la bodega|
|con fecha|2026-10-18|2026-10-24||[personal](ambitos/personal/personal.md)|abierto después|
"""

TARGET = "reportes/2026-10-10-vacaciones.md"


def items() -> list[core.Item]:
    made = [core.item_of(d, line, origin, TARGET) for d, line, origin in LINES]
    assert all(made)
    return [i for i in made if i is not None]


def test_items_keep_their_links_resolved_from_the_report() -> None:
    first, second, closed, opened, orphan = items()
    assert (first.scope, first.hour, first.body) == ("negocio", "11:50", "Escribí a Gloria.")
    assert second.scope == "negocio" and second.body.startswith("**Señal:**")
    assert closed.mark is not None and closed.mark.marca == todo_core.CIERRA
    assert opened.mark is not None and opened.mark.marca == todo_core.ABRE
    assert orphan.scope is None
    assert core.item_of(date(2026, 10, 1), "texto suelto", "AHORA.md", TARGET) is None
    linked = core.item_of(
        date(2026, 10, 1), "- [a](ambitos/a/a.md): ver [x](notas/x.md)", "AHORA.md", TARGET
    )
    assert linked is not None and linked.body == "ver [x](../notas/x.md)"


def activity() -> dict[str | None, core.Activity]:
    return core.activity_of(
        items(),
        todo_core.filas(TODO),
        end=date(2026, 10, 22),
        escalera=todo_core.ESCALERA,
    )


def test_activity_groups_records_and_pendings_by_scope() -> None:
    found = activity()
    negocio, personal, orphan = found["negocio"], found["personal"], found[None]
    assert [i.body for i in negocio.facts] == ["Escribí a Gloria."]
    assert len(negocio.signals) == 1 and len(personal.closed) == 1 and len(personal.opened) == 1
    assert [r.cuerpo for r in negocio.late_rows] == ["cobrar [G](g.md)"]
    assert [r.cuerpo for r in personal.open_rows] == ["llamar al banco"]
    assert [r.cuerpo for r in personal.late_rows] == ["revisar la bodega"]
    assert [i.body for i in orphan.facts] == ["Sin ámbito, un hecho."]
    # una fila creada después del rango no existía en él
    assert all("después" not in r.cuerpo for a in found.values() for r in a.open_rows)


def test_the_breakdown_lists_each_scope_with_links_seen_from_the_report() -> None:
    text = "\n".join(core.breakdown(activity(), TARGET, PATHS))
    assert "### [negocio](../ambitos/negocio/negocio.md)" in text
    assert "- 2026-10-12 (11:50) Escribí a Gloria." in text
    assert "- 2026-10-13 **Señal:** bajan las ventas." in text
    assert "- 2026-10-14 pagar Previred: lo pagué" in text
    assert "- cobrar [G](../g.md) (vence 2026-09-01)" in text
    assert "### Sin ámbito" in text
    assert text.index("### [negocio]") < text.index("### [personal]") < text.index("### Sin")
    assert core.breakdown({}, TARGET, PATHS) == ["Sin actividad ni pendientes en el período."]


def test_one_line_per_scope_with_activity() -> None:
    lines = core.scope_lines(activity(), TARGET, PATHS)
    assert lines == [
        "- [negocio](../ambitos/negocio/negocio.md): 1 registro, 1 señal, "
        "1 pendiente atrasado.",
        "- [personal](../ambitos/personal/personal.md): 1 pendiente cerrado, "
        "1 pendiente abierto, 1 pendiente atrasado.",
        "- Sin ámbito: 1 registro.",
    ]
    only_rows = core.activity_of(
        [], todo_core.filas(TODO), end=date(2026, 10, 22), escalera=todo_core.ESCALERA
    )
    assert core.scope_lines(only_rows, TARGET, PATHS) == [
        "Sin actividad registrada en el período."
    ]


# ------------------------------------------------------------------- the file itself


def fresh() -> dict[str, list[str]]:
    return {
        core.TLDR: [core.TO_WRITE],
        core.PLAN: ["El período no tuvo plan."],
        core.INTENTIONS: [core.TO_WRITE],
        core.BREAKDOWN: ["- primero"],
        core.EMERGENT: [core.TO_WRITE],
        core.WINS: ["- primero"],
    }


def built(old: str | None, **fresh_over: list[str]) -> str:
    return core.build(
        old,
        name="vacaciones",
        start=date(2026, 10, 10),
        end=date(2026, 10, 22),
        description="Reporte.",
        title="Período vacaciones",
        fresh={**fresh(), **fresh_over},
    )


def test_build_writes_the_frontmatter_and_the_chapters_in_order() -> None:
    text = built(None)
    assert text.startswith(
        '---\ntype: Report\ndescription: "Reporte."\nperiod: vacaciones\n'
        "from: 2026-10-10\nto: 2026-10-22\n---\n\n# Período vacaciones\n"
    )
    names = [c.nombre for c in capitulos.separar(text)]
    assert names == list(core.CHAPTERS)
    assert core.pending_chapters(text) == [core.TLDR, core.INTENTIONS, core.EMERGENT]
    assert "<!--" not in text


def test_build_keeps_what_the_agent_wrote_and_rebuilds_the_derived_chapters() -> None:
    written = (
        built(None).replace(f"## TL;DR\n\n{core.TO_WRITE}", "## TL;DR\n\nSemana tranquila.")
        + "\n## Notas\n\nA mano.\n"
    )
    again = built(written, **{core.BREAKDOWN: ["- segundo"], core.WINS: ["- segundo"]})
    assert "Semana tranquila." in again and "- segundo" in again and "- primero" not in again
    assert again.count("## TL;DR") == 1 and again.rstrip().endswith("A mano.")
    assert core.pending_chapters(again) == [core.INTENTIONS, core.EMERGENT]
    assert built(again) == built(again)  # estable


def test_build_is_idempotent_and_keeps_the_frontmatter_keys_it_does_not_know() -> None:
    old = built(None).replace("period: vacaciones", "period: vacaciones\ntags: [x]")
    text = built(old)
    assert "tags: [x]" in text
    assert built(text) == text


def test_build_fills_only_the_missing_chapters_of_a_plan_file() -> None:
    plan_only = built(None, **{core.PLAN: ["### Intención del período", "", "Cuidar la caja."]})
    plan_only = core.build(
        None,
        name="vacaciones",
        start=date(2026, 10, 10),
        end=None,
        description="Plan.",
        title="Período vacaciones",
        fresh={core.PLAN: ["Cuidar la caja."]},
    )
    assert "to:" not in plan_only
    assert [c.nombre for c in capitulos.separar(plan_only)] == [core.PLAN]
    full = built(plan_only)
    assert "Cuidar la caja." in full and "El período no tuvo plan." not in full
    assert "to: 2026-10-22" in full


def test_the_plan_chapter_asks_for_judgment_and_lists_the_rest() -> None:
    body = core.plan_chapter(dated=["- a"], cadences=[], late=["- b"])
    text = "\n".join(body)
    assert text.count(core.TO_WRITE) == 3
    assert "### Pendientes con fecha en el período\n\n- a" in text
    assert "### Cadencias que emiten en el período\n\nNinguno." in text
    assert not text.endswith("\n")


def test_the_review_is_logged_once_it_opens() -> None:
    text = core.review_report_text("vacaciones", date(2026, 10, 10))
    assert text == "revisar el reporte del período vacaciones (desde 2026-10-10)"
    log = f"- (08:40) abrí el pendiente «{text}» al escribir.\n"
    assert core.logged_open(log, text) and not core.logged_open(None, text)
    assert not core.logged_open(log, core.review_plan_text("vacaciones", date(2026, 10, 10)))


# ----------------------------------------------------------------- the planner


def state_with(todo_text: str) -> State:
    return State(Tree(Path(), frozenset(), PATHS), logbook="# vacío\n", todo=todo_text)


def test_plan_report_has_no_review_pending_without_a_scope_to_resolve() -> None:
    tree_state = State(
        Tree(
            Path(),
            frozenset({"negocio", "personal"}),
            PATHS,
            frozenset({"negocio", "personal"}),
        ),
        logbook=(
            "---\ntype: Logbook\n---\n# Actividad diaria\n\n## Lunes 26 de octubre\n\n"
            "- [personal](ambitos/personal/personal.md): (08:00) Hola.\n"
        ),
        todo=TODO,
        horizons=("esta semana",),
    )
    rng = core.Range("vacaciones", date(2026, 10, 10), date(2026, 10, 22))
    change = report.plan_report(
        tree_state,
        rng=rng,
        log=LOG,
        existing=None,
        items=items(),
        scope="personal",
        now=datetime(2026, 10, 23, 8, 0),
    )
    assert isinstance(change, Change)
    assert next(iter(change.files)) == TARGET
    assert (
        "revisar el reporte del período vacaciones (desde 2026-10-10)"
        in change.files["PENDIENTES.md"]
    )
    assert "abrí el pendiente" in change.files["agentes/BITACORA.md"]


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
    text = (vault / assistant_core.TASKS_FILE).read_text("utf-8")
    return [t.detail for t in assistant_core.parse_tasks(text)]


def open_todos(vault: Path) -> list[str]:
    return [f.cuerpo for f in todo.filas((vault / "PENDIENTES.md").read_text("utf-8"))]


def enter(vault: Path, name: str, day: str, now: datetime) -> None:
    open_task = ["assistant", "task", "open", "--body", f"iniciar {name}"]
    assert run(vault, now, *open_task, "--period", name, "--due", day) == EXITO
    assert assistant.day_in_vault(vault, now=now.replace(day=int(day[-2:]))).ok


def test_the_template_book_declares_reports_and_rejects_unknown_ones() -> None:
    text = (TEMPLATE / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    assert config.leer_preferencias(texto=text).reports == ("período",)
    bad = "## Valores\n\n```yaml\nreports: [semana]\n```\n"
    problems = config.problemas_de_valores(config.valores_del_libro(bad))
    assert problems and "`reports`" in problems[0] and "período" in problems[0]
    assert config.leer_preferencias(texto=bad).reports == ("período",)
    several = "## Valores\n\n```yaml\nreports: [período, trimestre, año]\n```\n"
    assert config.leer_preferencias(texto=several).reports == ("período", "trimestre", "año")


def test_the_tick_opens_the_report_and_plan_tasks_when_the_period_changes(vault: Path) -> None:
    enter(vault, "semana laboral", "2026-10-09", datetime(2026, 10, 9, 8, 30))
    assert tasks_of(vault) == ["redactar el plan del período semana laboral"]
    enter(vault, "fin de semana", "2026-10-10", datetime(2026, 10, 9, 8, 30))
    assert tasks_of(vault) == [
        "redactar el plan del período semana laboral",
        "redactar el reporte del período semana laboral terminado",
        "redactar el plan del período fin de semana",
    ]
    tasks = (vault / assistant_core.TASKS_FILE).read_text("utf-8")
    assert [(t.level, t.detail) for t in assistant_core.parse_tasks(tasks)] == [
        ("estratega", "redactar el plan del período semana laboral"),
        ("contralor", "redactar el reporte del período semana laboral terminado"),
        ("estratega", "redactar el plan del período fin de semana"),
    ]
    log = (vault / assistant_core.LOG_FILE).read_text("utf-8")
    assert "abrí la tarea «redactar el reporte del período semana laboral terminado»" in log
    before = snapshot(vault)
    assert assistant.day_in_vault(vault, now=datetime(2026, 10, 10, 20, 0)).ok
    assert snapshot(vault) == before


def test_the_tick_opens_no_report_tasks_if_the_book_does_not_ask_for_periods_reports(
    vault: Path,
) -> None:
    book = vault / "LIBRO-DE-ESTILO.md"
    book.write_text(
        book.read_text("utf-8").replace("reports: [período]", "reports: [año]"),
        encoding="utf-8",
    )
    enter(vault, "semana laboral", "2026-10-09", datetime(2026, 10, 9, 8, 30))
    assert tasks_of(vault) == []


def reach_the_end_of_a_period(vault: Path) -> None:
    """The weekend becomes a work week: `fin de semana` from the 10th to the 22nd."""
    book = ["assistant", "stylebook", "set-periods", "semana laboral", "fin de semana"]
    assert run(vault, SAT, *book) == EXITO
    enter(vault, "fin de semana", "2026-10-10", SAT)
    tuesday = datetime(2026, 10, 13, 10, 0)
    run(vault, tuesday, "entry", "create", "--body", "Armé los pedidos.", "--scope", "personal")
    assert (
        run(
            vault,
            SAT,
            "assistant",
            "task",
            "open",
            "--body",
            "volver",
            "--period",
            "semana laboral",
            "--due",
            "2026-10-23",
        )
        == EXITO
    )
    assert assistant.day_in_vault(vault, now=FRI).ok


def test_report_writes_the_skeleton_of_the_last_closed_period_and_opens_its_review(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    reach_the_end_of_a_period(vault)
    capsys.readouterr()
    assert run(vault, FRI, "assistant", "report") == EXITO
    out = capsys.readouterr().out
    assert "reportes/2026-10-10-fin-de-semana.md" in out and "TL;DR" in out
    text = (vault / "reportes" / "2026-10-10-fin-de-semana.md").read_text("utf-8")
    assert text.startswith("---\ntype: Report\n") and "from: 2026-10-10\nto: 2026-10-22" in text
    assert [c.nombre for c in capitulos.separar(text)] == list(core.CHAPTERS)
    assert "Armé los pedidos." in text and "2026-10-13 (10:00)" in text
    assert text.count(core.TO_WRITE) == 3
    assert (
        open_todos(vault).count(
            "revisar el reporte del período fin de semana (desde 2026-10-10)"
        )
        == 1
    )
    assert main(["doctor", "--vault", str(vault)], now=FRI) == EXITO


def test_report_twice_changes_nothing_and_keeps_what_was_written(vault: Path) -> None:
    reach_the_end_of_a_period(vault)
    assert run(vault, FRI, "assistant", "report") == EXITO
    path = vault / "reportes" / "2026-10-10-fin-de-semana.md"
    path.write_text(
        path.read_text("utf-8").replace(
            f"## TL;DR\n\n{core.TO_WRITE}", "## TL;DR\n\nUn período corto."
        ),
        encoding="utf-8",
    )
    before = snapshot(vault)
    assert run(vault, FRI, "assistant", "report") == EXITO
    assert snapshot(vault) == before
    assert "Un período corto." in path.read_text("utf-8")
    # cerrada la revisión, un tercer reporte no la reabre
    assert todo.cerrar_en_vault(
        vault,
        body="revisar el reporte del período fin de semana (desde 2026-10-10)",
        now=FRI,
    ).ok
    after_close = snapshot(vault)
    assert run(vault, FRI, "assistant", "report") == EXITO
    assert snapshot(vault) == after_close


def test_report_with_a_range_and_without_a_period_is_rejected_with_the_correction(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(vault, FRI, "assistant", "report") == RECHAZO
    assert "ni un rango" in capsys.readouterr().err
    assert not (vault / "reportes").exists()
    assert (
        run(vault, FRI, "assistant", "report", "--from", "2026-10-01", "--to", "2026-10-07")
        == RECHAZO
    )
    assert "--period VALOR" in capsys.readouterr().err
    code = run(
        vault,
        FRI,
        "assistant",
        "report",
        "--from",
        "2026-10-01",
        "--to",
        "2026-10-07",
        "--period",
        "semana laboral",
    )
    assert code == EXITO
    assert (vault / "reportes" / "2026-10-01-semana-laboral.md").is_file()


def test_plan_lists_the_dated_pendings_and_the_cadences_of_the_period(vault: Path) -> None:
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
        "2026-10-26",
    )
    assert run(vault, FRI, "assistant", "plan") == EXITO
    text = (vault / "reportes" / "2026-10-23-semana-laboral.md").read_text("utf-8")
    assert "enviar la cotización (vence 2026-10-26;" in text
    assert "«Pago Previred»: pagar las cotizaciones en Previred (vence 2026-10-28" in text
    assert "### Intención del período\n\nPor redactar." in text
    assert [c.nombre for c in capitulos.separar(text)] == [core.PLAN]
    assert (
        open_todos(vault).count("revisar el plan del período semana laboral (desde 2026-10-23)")
        == 1
    )
    before = snapshot(vault)
    assert run(vault, FRI, "assistant", "plan") == EXITO
    assert snapshot(vault) == before
    assert main(["doctor", "--vault", str(vault)], now=FRI) == EXITO


def test_the_report_of_a_period_reuses_the_file_its_plan_created(vault: Path) -> None:
    reach_the_end_of_a_period(vault)
    assert run(vault, FRI, "assistant", "plan", "--period", "fin de semana") == EXITO
    path = vault / "reportes" / "2026-10-10-fin-de-semana.md"
    planned = path.read_text("utf-8")
    assert "to: 2026-10-22" in planned and "Plan del período" in planned
    path.write_text(planned.replace(core.TO_WRITE, "Cuidar la caja.", 1), encoding="utf-8")
    assert run(vault, FRI, "assistant", "report") == EXITO
    text = path.read_text("utf-8")
    assert "Cuidar la caja." in text and "El período no tuvo plan." not in text
    assert text.index("## TL;DR") < text.index("## Plan") < text.index("## Desglose")
    assert "Reporte del período fin de semana" in text
