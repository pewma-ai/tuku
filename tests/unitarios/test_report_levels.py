"""Los niveles superiores del reporte: el calendario, el esqueleto, el tick y el comando."""

from __future__ import annotations

from datetime import date, datetime, time
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import assistant, assistant_core, capitulos, config, init, todo
from tuku import level_core as lv
from tuku import report_core as core
from tuku.cli import EXITO, RECHAZO, main
from tuku.plan import Change, State
from tuku.resultado import Resultado
from tuku.scope_tree import Tree

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"

# ---------------------------------------------------------------------- the calendar


def test_a_day_belongs_to_one_unit_per_level() -> None:
    day = date(2026, 12, 31)
    assert lv.unit_of("mes", day) == lv.Unit("mes", "2026-12", date(2026, 12, 1), day)
    assert lv.unit_of("trimestre", day) == lv.Unit(
        "trimestre", "2026-T4", date(2026, 10, 1), day
    )
    assert lv.unit_of("año", day) == lv.Unit("año", "2026", date(2026, 1, 1), day)
    assert lv.unit_of("mes", date(2028, 2, 10)).end == date(2028, 2, 29)
    assert lv.unit_of("trimestre", date(2026, 7, 1)).name == "2026-T3"
    assert lv.unit_of("trimestre", date(2026, 3, 31)).start == date(2026, 1, 1)


def test_for_names_a_unit_or_is_rejected_with_its_form() -> None:
    assert lv.parse_unit("trimestre", "2026-t4") == lv.unit_of("trimestre", date(2026, 11, 5))
    assert lv.parse_unit("año", "2026") == lv.unit_of("año", date(2026, 1, 1))
    february = lv.parse_unit("mes", "2026-02")
    assert isinstance(february, lv.Unit) and february.end == date(2026, 2, 28)
    for level, bad, form in (
        ("trimestre", "2026-T5", "2026-T4"),
        ("trimestre", "2026", "2026-T4"),
        ("año", "26", "2026"),
        ("mes", "2026-13", "2026-12"),
        ("mes", "diciembre", "2026-12"),
    ):
        rejected = lv.parse_unit(level, bad)
        assert isinstance(rejected, Resultado) and f"--for {form}" in rejected.mensaje


def test_the_last_finished_unit_is_the_one_before_today() -> None:
    assert lv.last_finished("trimestre", date(2027, 1, 1)).name == "2026-T4"
    assert lv.last_finished("trimestre", date(2026, 10, 23)).name == "2026-T3"
    assert lv.last_finished("año", date(2027, 1, 1)).name == "2026"
    assert lv.last_finished("mes", date(2026, 1, 15)).name == "2025-12"


def test_a_unit_finishes_between_two_ticks_and_a_slept_one_finds_all_of_them() -> None:

    def names(level: str, cursor: date, today: date) -> list[str]:
        return [u.name for u in lv.finished_between(level, cursor, today)]

    assert names("trimestre", date(2026, 12, 31), date(2027, 1, 1)) == ["2026-T4"]
    assert names("trimestre", date(2026, 12, 30), date(2026, 12, 31)) == []
    assert names("trimestre", date(2027, 1, 1), date(2027, 1, 2)) == []
    assert names("trimestre", date(2027, 1, 2), date(2027, 1, 1)) == []
    assert names("trimestre", date(2026, 5, 3), date(2026, 10, 2)) == ["2026-T2", "2026-T3"]
    assert names("mes", date(2026, 10, 23), date(2026, 12, 31)) == ["2026-10", "2026-11"]
    assert names("año", date(2026, 12, 31), date(2027, 1, 1)) == ["2026"]


def test_units_in_a_range_and_the_level_below() -> None:
    quarter = lv.parse_unit("trimestre", "2026-T4")
    assert isinstance(quarter, lv.Unit)
    assert [u.name for u in lv.units_in("mes", quarter.start, quarter.end)] == [
        "2026-10",
        "2026-11",
        "2026-12",
    ]
    assert [u.name for u in lv.units_in("mes", date(2026, 10, 15), quarter.end)] == [
        "2026-11",
        "2026-12",
    ]
    assert lv.lower_level("trimestre", ("período", "trimestre", "año")) == "período"
    assert lv.lower_level("año", ("período", "trimestre", "año")) == "trimestre"
    assert lv.lower_level("año", ("período", "mes", "año")) == "mes"
    assert lv.lower_level("trimestre", ("trimestre",)) == "período"


# ------------------------------------------------------------------------ the skeleton

QUARTER = lv.unit_of("trimestre", date(2026, 12, 1))
LOG = """\
## 2026-10-23

- (06:00) período: semana laboral desde 2026-10-23 (antes: vacaciones)

## 2026-10-10

- (06:00) período: vacaciones desde 2026-10-10 (antes: semana laboral)

## 2026-09-01

- (06:00) período: semana laboral desde 2026-09-01
"""
VACATION = """\
---
type: Report
period: vacaciones
from: 2026-10-10
to: 2026-10-22
---

# Período vacaciones, del 2026-10-10 al 2026-10-22

## TL;DR

Nada se despachó y se avisó a los clientes.

## Plan

Sin plan.

## Desglose por ámbito

### [personal](../ambitos/personal/personal.md)

- 2026-10-10 Avisé a don Rodolfo.

## Wins y Señales

- [personal](../ambitos/personal/personal.md): 1 registro.
"""
UNWRITTEN = f"""\
---
type: Report
period: semana laboral
from: 2026-09-01
---

# Período semana laboral, del 2026-09-01 al 2026-10-09

## TL;DR

{core.TO_WRITE}

## Desglose por ámbito

Sin actividad ni pendientes en el período.
"""
PLAN_ONLY = "---\ntype: Report\n---\n\n# Plan\n\n## Plan\n\nAlgo.\n"
TARGET = "reportes/2026-T4.md"


def lowers(files: dict[str, str]) -> list[lv.Lower]:
    return lv.lowers(
        QUARTER, "período", files=files, spans=core.spans(LOG), today=date(2027, 1, 1)
    )


def test_the_lower_reports_are_the_periods_that_started_in_the_unit() -> None:
    files = {
        "reportes/2026-10-10-vacaciones.md": VACATION,
        "reportes/2026-09-01-semana-laboral.md": UNWRITTEN,
    }
    found = lowers(files)
    assert [(x.label, x.reported()) for x in found] == [("período vacaciones", True)]
    assert found[0].path == "reportes/2026-10-10-vacaciones.md"


def test_a_period_in_course_is_not_expected_and_a_closed_one_without_file_is_missing() -> None:
    found = lowers({})
    assert [(x.label, x.start.isoformat(), x.text) for x in found] == [
        ("período vacaciones", "2026-10-10", None)
    ]
    assert lv.missing_chapter(found) == [
        "- período vacaciones, desde 2026-10-10 (falta `reportes/2026-10-10-vacaciones.md`)."
    ]
    assert lv.missing_chapter([]) == ["Ninguno."]


def test_a_file_with_only_a_plan_is_not_a_report() -> None:
    found = lowers({"reportes/2026-10-10-vacaciones.md": PLAN_ONLY})
    assert not found[0].reported()
    assert "Ningún reporte" in lv.included_chapter(found, TARGET)[0]


def test_a_period_report_file_the_log_does_not_know_is_still_included() -> None:
    files = {"reportes/2026-11-02-viaje.md": VACATION.replace("vacaciones", "viaje")}
    found = lowers(files)
    assert [(x.label, x.start.isoformat(), x.reported()) for x in found] == [
        ("período vacaciones", "2026-10-10", False),
        ("período viaje", "2026-11-02", True),
    ]


def test_the_skeleton_links_each_lower_report_with_its_tldr_and_wins() -> None:
    text = lv.build(
        None,
        QUARTER,
        items=lowers({"reportes/2026-10-10-vacaciones.md": VACATION}),
        target=TARGET,
    )
    assert text.startswith(
        "---\ntype: Report\n"
        'description: "Reporte del trimestre 2026-T4, del 2026-10-01 al 2026-12-31."\n'
        "level: trimestre\nfrom: 2026-10-01\nto: 2026-12-31\n---\n"
    )
    assert "# Trimestre 2026-T4, del 2026-10-01 al 2026-12-31" in text
    assert [c.nombre for c in capitulos.separar(text)] == list(lv.CHAPTERS)
    assert (
        "### [Período vacaciones, del 2026-10-10 al 2026-10-22](2026-10-10-vacaciones.md)"
        in text
    )
    assert "Nada se despachó y se avisó a los clientes." in text
    assert "- [personal](../ambitos/personal/personal.md): 1 registro." in text
    assert text.count(core.TO_WRITE) == 2
    assert core.pending_chapters(text) == [core.TLDR, lv.LESSONS]


def test_a_lower_report_without_tldr_says_so_instead_of_inventing_it() -> None:
    files = {
        "reportes/2026-10-10-vacaciones.md": VACATION.replace("Nada se despachó", core.TO_WRITE)
    }
    text = lv.build(None, QUARTER, items=lowers(files), target=TARGET)
    assert "TL;DR sin redactar." in text
    assert text.count(core.TO_WRITE) == 2


def test_building_again_rebuilds_the_derived_chapters_and_keeps_what_was_written() -> None:
    first = lv.build(None, QUARTER, items=lowers({}), target=TARGET)
    assert "Sin reporte" in first and "falta `reportes/2026-10-10-vacaciones.md`" in first
    written = first.replace(
        f"## TL;DR\n\n{core.TO_WRITE}", "## TL;DR\n\nUn trimestre de vacaciones."
    )
    files = {"reportes/2026-10-10-vacaciones.md": VACATION}
    second = lv.build(written, QUARTER, items=lowers(files), target=TARGET)
    assert "Un trimestre de vacaciones." in second
    assert "falta `reportes" not in second and "Nada se despachó" in second
    assert lv.build(second, QUARTER, items=lowers(files), target=TARGET) == second
    assert second.count(core.TO_WRITE) == 1


def test_a_year_summarizes_the_quarters() -> None:
    year = lv.unit_of("año", date(2026, 6, 1))
    quarterly = lv.build(None, QUARTER, items=[], target=TARGET).replace(
        f"## Lecciones\n\n{core.TO_WRITE}", "## Lecciones\n\nAvisar antes.", 1
    )
    items = lv.lowers(
        year,
        "trimestre",
        files={TARGET: quarterly},
        spans=[],
        today=date(2027, 1, 1),
    )
    assert [(x.label, x.reported()) for x in items] == [
        ("trimestre 2026-T1", False),
        ("trimestre 2026-T2", False),
        ("trimestre 2026-T3", False),
        ("trimestre 2026-T4", True),
    ]
    text = lv.build(None, year, items=items, target="reportes/2026.md")
    assert "level: año" in text and "# Año 2026, del 2026-01-01 al 2026-12-31" in text
    assert "(2026-T4.md)" in text and "Avisar antes." in text
    assert "trimestre 2026-T1, desde 2026-01-01 (falta `reportes/2026-T1.md`)" in text


# ----------------------------------------------------------------------- the tick

NOW = datetime(2027, 1, 1, 6, 30)
BOOK = "reports: [período, trimestre, año]"


def state(ahora: str) -> State:
    return State(
        Tree(Path("."), frozenset({"personal"}), {"personal": "ambitos/personal/personal.md"}),
        logbook=ahora,
        todo=(TEMPLATE / "PENDIENTES.md").read_text("utf-8"),
        horizons=("esta semana", "próxima semana", "fin de mes"),
    )


def tick(cursor: str, now: datetime, reports: tuple[str, ...]) -> Change:
    log = assistant_core.EMPTY_LOG.replace("nunca", cursor)
    ahora = (TEMPLATE / "AHORA.md").read_text("utf-8")
    change = assistant_core.plan_day(
        state(ahora),
        {},
        {},
        assistant_core.EMPTY_TASKS,
        log,
        window_days=7,
        day_starts=time(6, 0),
        now=now,
        periods=("semana laboral",),
        reports=reports,
    )
    assert isinstance(change, Change)
    return change


def opened(change: Change) -> list[tuple[str, str]]:
    tasks = assistant_core.parse_tasks(change.files[assistant_core.TASKS_FILE])
    return [(t.level, t.detail) for t in tasks]


def test_crossing_the_end_of_a_quarter_opens_its_report_task_for_the_strategist() -> None:
    change = tick("2026-12-31", NOW, ("período", "trimestre"))
    assert opened(change) == [("contralor", "redactar el reporte del trimestre 2026-T4")]
    log = change.files[assistant_core.LOG_FILE]
    assert "abrí la tarea «redactar el reporte del trimestre 2026-T4»" in log
    assert "tarea abierta: redactar el reporte del trimestre 2026-T4" in change.message


def test_the_first_day_of_a_year_opens_the_month_quarter_and_year_tasks_in_order() -> None:
    change = tick("2026-12-31", NOW, ("período", "mes", "trimestre", "año"))
    assert [d for _, d in opened(change)] == [
        "redactar el reporte del mes 2026-12",
        "redactar el reporte del trimestre 2026-T4",
        "redactar el reporte del año 2026",
    ]


def test_a_level_the_book_does_not_ask_for_opens_nothing() -> None:
    assert opened(tick("2026-12-31", NOW, ("período", "año"))) == [
        ("contralor", "redactar el reporte del año 2026")
    ]
    assert opened(tick("2026-12-31", NOW, ("período",))) == []


def test_a_tick_without_a_crossing_or_without_cursor_opens_nothing() -> None:
    assert opened(tick("2027-01-01", datetime(2027, 1, 2, 6, 30), ("trimestre", "año"))) == []
    assert opened(tick("2026-11-02", datetime(2026, 11, 3, 6, 30), ("mes", "trimestre"))) == []
    assert opened(tick("nunca", NOW, ("trimestre", "año"))) == []


def test_a_tick_that_slept_months_opens_the_last_finished_report_and_logs_the_others() -> None:
    change = tick("2026-05-03", datetime(2026, 10, 2, 6, 30), ("período", "trimestre"))
    assert opened(change)[:1] == [("contralor", "redactar el reporte del trimestre 2026-T3")]
    assert [d for _, d in opened(change)].count(
        "redactar el reporte del trimestre 2026-T2"
    ) == 0
    log = change.files[assistant_core.LOG_FILE]
    assert "no corrió el reporte del trimestre 2026-T2: solo abrí el del 2026-T3." in log
    assert "- [ ]" in log and "preguntar cuánto ponerse al día" in str(opened(change))


def test_the_tick_does_not_repeat_the_task_in_the_same_day() -> None:
    first = tick("2026-12-31", NOW, ("trimestre",))
    again = assistant_core.plan_day(
        state((TEMPLATE / "AHORA.md").read_text("utf-8")),
        {},
        {},
        first.files[assistant_core.TASKS_FILE],
        first.files[assistant_core.LOG_FILE],
        window_days=7,
        day_starts=time(6, 0),
        now=NOW.replace(hour=20),
        periods=("semana laboral",),
        reports=("trimestre",),
    )
    assert isinstance(again, Change)
    assert again.files[assistant_core.TASKS_FILE] == first.files[assistant_core.TASKS_FILE]
    assert again.files[assistant_core.LOG_FILE] == first.files[assistant_core.LOG_FILE]


# ----------------------------------------------------------------- over a vault


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    book = v / "LIBRO-DE-ESTILO.md"
    book.write_text(
        book.read_text("utf-8").replace("reports: [período]", BOOK), encoding="utf-8"
    )
    (v / "reportes").mkdir()
    (v / "reportes" / "2026-10-10-vacaciones.md").write_text(VACATION, encoding="utf-8")
    return v


def run(vault: Path, *args: str, now: datetime = NOW) -> int:
    return main([*args, "--vault", str(vault)], now=now)


def snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def open_todos(vault: Path) -> list[str]:
    return [f.cuerpo for f in todo.filas((vault / "PENDIENTES.md").read_text("utf-8"))]


def test_book_with_the_calendar_levels_is_valid() -> None:
    values = config.valores_del_libro("## Valores\n\n```yaml\n" + BOOK + "\n```\n")
    assert config.problemas_de_valores(values) == []


def test_report_of_a_quarter_writes_the_file_opens_its_review_and_is_idempotent(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ("assistant", "report", "--level", "trimestre", "--for", "2026-T4")
    assert run(vault, *args) == EXITO
    out = capsys.readouterr().out
    assert "reportes/2026-T4.md" in out and "Por redactar en «TL;DR», «Lecciones»" in out
    text = (vault / "reportes" / "2026-T4.md").read_text("utf-8")
    assert "level: trimestre" in text and "(2026-10-10-vacaciones.md)" in text
    assert open_todos(vault).count("revisar el reporte del trimestre 2026-T4") == 1
    assert main(["doctor", "--vault", str(vault)], now=NOW) == EXITO
    before = snapshot(vault)
    assert run(vault, *args) == EXITO
    assert snapshot(vault) == before
    assert todo.cerrar_en_vault(
        vault, body="revisar el reporte del trimestre 2026-T4", now=NOW
    ).ok
    closed = snapshot(vault)
    assert run(vault, *args) == EXITO
    assert snapshot(vault) == closed


def test_report_without_for_takes_the_last_finished_unit(vault: Path) -> None:
    assert run(vault, "assistant", "report", "--level", "año") == EXITO
    assert (vault / "reportes" / "2026.md").is_file()
    assert run(vault, "assistant", "report", "--level", "mes") == EXITO
    assert (vault / "reportes" / "2026-12.md").is_file()
    text = (vault / "reportes" / "2026.md").read_text("utf-8")
    assert "trimestre 2026-T4, desde 2026-10-01 (falta `reportes/2026-T4.md`)" in text


def test_the_year_report_summarizes_the_quarterly_one(vault: Path) -> None:
    assert (
        run(vault, "assistant", "report", "--level", "trimestre", "--for", "2026-T4") == EXITO
    )
    path = vault / "reportes" / "2026-T4.md"
    path.write_text(
        path.read_text("utf-8").replace(core.TO_WRITE, "Texto del trimestre.", 1),
        encoding="utf-8",
    )
    assert run(vault, "assistant", "report", "--level", "año", "--for", "2026") == EXITO
    year = (vault / "reportes" / "2026.md").read_text("utf-8")
    assert "(2026-T4.md)" in year and "Texto del trimestre." in year
    assert "falta `reportes/2026-T4.md`" not in year


def test_report_levels_reject_what_does_not_fit_with_the_correction(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bad = run(vault, "assistant", "report", "--level", "trimestre", "--for", "2026-T9")
    assert bad == RECHAZO and "--for 2026-T4" in capsys.readouterr().err
    assert (
        run(vault, "assistant", "report", "--level", "año", "--from", "2026-01-01") == RECHAZO
    )
    assert "`--for 2026`" in capsys.readouterr().err
    assert run(vault, "assistant", "report", "--for", "2026-T4") == RECHAZO
    assert "--level" in capsys.readouterr().err
    assert not (vault / "reportes" / "2026-T4.md").exists()


def test_the_tick_over_a_vault_crosses_the_year_and_the_tasks_do_not_repeat(
    vault: Path,
) -> None:
    book = vault / "LIBRO-DE-ESTILO.md"
    book.write_text(
        book.read_text("utf-8").replace(BOOK, "reports: [mes, trimestre, año]"), "utf-8"
    )
    log = vault / assistant_core.LOG_FILE
    assert assistant.day_in_vault(vault, now=datetime(2026, 12, 31, 7, 0)).ok
    assert log.read_text("utf-8").count("**Último día procesado:** 2026-12-31") == 1
    assert assistant.day_in_vault(vault, now=NOW).ok
    tasks = assistant_core.parse_tasks((vault / assistant_core.TASKS_FILE).read_text("utf-8"))
    assert [t.detail for t in tasks] == [
        "redactar el reporte del mes 2026-12",
        "redactar el reporte del trimestre 2026-T4",
        "redactar el reporte del año 2026",
    ]
    before = snapshot(vault)
    assert assistant.day_in_vault(vault, now=NOW.replace(hour=22)).ok
    assert snapshot(vault) == before
