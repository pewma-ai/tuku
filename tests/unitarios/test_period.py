"""El período en curso: `period` de `AHORA.md`, el campo de una tarea y el vocabulario."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from conftest import AHORA, resolver_el_libro
from tuku import archive, config, context, init, period, stylebook
from tuku.cli import EXITO, RECHAZO, main
from tuku.doctor import revisar_periodo, revisar_stylebook
from tuku.resultado import Resultado

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"

FRONT = "---\ntype: Logbook\nstatus: draft\n---\n# Actividad diaria\n"


# ------------------------------------------------------------- `period` de AHORA.md


def test_a_logbook_without_period_reads_none() -> None:
    assert period.read(FRONT) is None
    assert period.read("# sin frontmatter\nperiod: turno\n") is None
    assert period.read("---\nperiod:\n---\n") is None


def test_period_is_read_with_or_without_quotes() -> None:
    assert period.read("---\nperiod: fin de semana\n---\n") == "fin de semana"
    assert period.read('---\nperiod: "turno"\n---\n') == "turno"


def test_period_is_added_last_in_the_frontmatter_and_replaced_after() -> None:
    once = period.with_period(FRONT, "descanso")
    assert (
        once == "---\ntype: Logbook\nstatus: draft\nperiod: descanso\n---\n# Actividad diaria\n"
    )
    twice = period.with_period(once, "turno")
    assert twice.count("period:") == 1 and period.read(twice) == "turno"
    assert period.with_period(twice, "turno") == twice


def test_a_logbook_without_frontmatter_gets_one() -> None:
    assert period.with_period("# Actividad\n", "turno") == (
        "---\nperiod: turno\n---\n# Actividad\n"
    )


def test_the_task_field_ends_the_detail_and_is_replaced() -> None:
    detail = period.with_field("iniciar el descanso", "descanso")
    assert detail == "iniciar el descanso (período: descanso)"
    assert period.field_of(detail) == "descanso"
    assert period.text_of(detail) == "iniciar el descanso"
    assert period.with_field(detail, "turno") == "iniciar el descanso (período: turno)"
    assert period.field_of("iniciar el descanso") is None
    assert period.field_of("algo (período: x) y más") is None


def test_a_name_that_is_not_words_is_quoted_in_the_list() -> None:
    assert period.flow_list(["fin de semana", "viaje"]) == "[fin de semana, viaje]"
    assert period.flow_list(["a: b", "c, d"]) == '["a: b", "c, d"]'


# --------------------------------------------------------------- `periods` del libro

BOOK = (
    "# Libro\n\n## Valores\n\n```yaml\n"
    "window_days: 7\nperiods: [turno, descanso]   # ritmo\n```\n"
)


def test_periods_default_to_none_and_the_book_declares_them() -> None:
    assert config.leer_preferencias(texto="").periods == ()
    assert config.leer_preferencias(texto=BOOK).periods == ("turno", "descanso")


@pytest.mark.parametrize("bad", ["turno", "[]", "[a, a]", "[1, 2]", "[a, '']"])
def test_periods_that_are_not_a_list_of_distinct_texts_are_reported(bad: str) -> None:
    book = f"## Valores\n\n```yaml\nperiods: {bad}\n```\n"
    datos = config.valores_del_libro(book)
    assert any("`periods`" in p for p in config.problemas_de_valores(datos))
    assert config.leer_preferencias(texto=book).periods == ()


def test_the_template_and_the_tutorial_book_declare_periods() -> None:
    for book in (
        TEMPLATE / "LIBRO-DE-ESTILO.md",
        RAIZ_REPO / "docs" / "tutorial-pyme" / "vault-inicial" / "LIBRO-DE-ESTILO.md",
    ):
        text = book.read_text("utf-8")
        assert config.leer_preferencias(texto=text).periods[:2] == (
            "semana laboral",
            "fin de semana",
        )


def test_doctor_libro_warns_when_the_book_lacks_periods() -> None:
    template = (TEMPLATE / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    old = "\n".join(x for x in template.splitlines() if not x.startswith("periods:"))
    revision = revisar_stylebook(old, template)
    assert revision.aviso and "`periods`" in revision.salida


def test_doctor_warns_when_the_period_is_not_in_the_vocabulary() -> None:
    assert (
        revisar_periodo(FRONT, ("turno",)).salida == "period: AHORA.md no declara un período."
    )
    ok = revisar_periodo(period.with_period(FRONT, "turno"), ("turno", "descanso"))
    assert ok.sano and not ok.aviso
    bad = revisar_periodo(period.with_period(FRONT, "viaje"), ("turno", "descanso"))
    assert bad.sano and bad.aviso and "«viaje» no está en `periods`" in bad.salida
    none = revisar_periodo(period.with_period(FRONT, "viaje"), ())
    assert none.aviso and "no declara `periods`" in none.salida


# ----------------------------------------------------------- el archivado lo conserva


def test_without_cycle_keeps_period() -> None:
    sown = (
        "---\ntype: Logbook\ncycle: 1\nfrom: 2026-08-01\nto: 2026-08-07\n"
        "period: descanso\n---\n# Actividad diaria\n"
    )
    assert archive.without_cycle(sown) == (
        "---\ntype: Logbook\nperiod: descanso\n---\n# Actividad diaria\n"
    )


def test_archiving_a_day_keeps_the_period_of_the_logbook() -> None:
    ahora = (
        "---\ntype: Logbook\nperiod: descanso\n---\n# Actividad diaria\n\n"
        "## Lunes 3 de agosto\n- (09:00) algo viejo\n\n"
        "## Lunes 24 de agosto\n- (09:00) algo de hoy\n"
    )
    change = archive.plan_archive(ahora, {}, today=date(2026, 8, 24))
    moved = change.files["AHORA.md"]
    assert period.read(moved) == "descanso"
    assert "algo viejo" not in moved and any(k.startswith("bitacoras/") for k in change.files)


# ----------------------------------------------------------- tuku context y stylebook


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    resolver_el_libro(v)
    return v


def test_context_without_a_topic_says_the_period_in_course(vault: Path) -> None:
    assert "Período en curso" not in context.del_vault(vault, now=AHORA).mensaje
    ahora = vault / "AHORA.md"
    ahora.write_text(period.with_period(ahora.read_text("utf-8"), "fin de semana"), "utf-8")
    text = context.del_vault(vault, now=AHORA).mensaje
    assert "# El autor\n" in text and "Período en curso: fin de semana." in text
    assert "Período en curso" not in context.del_vault(vault, "entry", now=AHORA).mensaje


def test_set_periods_replaces_the_line_and_keeps_its_comment() -> None:
    new = stylebook.set_periods(BOOK, ["semana laboral", "vacaciones"])
    assert isinstance(new, str)
    assert "periods: [semana laboral, vacaciones]   # ritmo" in new
    assert "window_days: 7" in new
    assert config.leer_preferencias(texto=new).periods == ("semana laboral", "vacaciones")
    assert stylebook.set_periods(new, ["semana laboral", "vacaciones"]) == new


def test_set_periods_adds_the_key_when_the_book_lacks_it() -> None:
    book = "## Valores\n\n```yaml\nwindow_days: 7\n```\n"
    new = stylebook.set_periods(book, ["turno"])
    assert new == "## Valores\n\n```yaml\nwindow_days: 7\nperiods: [turno]\n```\n"


@pytest.mark.parametrize(
    ("book", "names", "why"),
    [
        (BOOK, [], "al menos un período"),
        (BOOK, ["a", " "], "al menos un período"),
        (BOOK, ["a", "A"], "repetidos"),
        (BOOK, ["true"], "lista de textos"),
        ("# sin valores\n", ["a"], "no tiene el capítulo `## Valores`"),
        (
            "## Valores\n\n```yaml\nperiods:\n  - a\n```\n",
            ["b"],
            "no es una lista en una línea",
        ),
    ],
)
def test_set_periods_rejects_what_would_leave_the_book_wrong(
    book: str, names: list[str], why: str
) -> None:
    result = stylebook.set_periods(book, names)
    assert isinstance(result, Resultado) and not result.ok and why in result.mensaje


def test_set_periods_by_the_cli_writes_the_book_and_warns_of_what_it_drops(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = ["--vault", str(vault)]
    now = datetime(2026, 9, 5, 7, 0)
    ahora = vault / "AHORA.md"
    ahora.write_text(period.with_period(ahora.read_text("utf-8"), "fin de semana"), "utf-8")
    code = main(["assistant", "stylebook", "set-periods", "turno", "descanso", *base], now=now)
    assert code == EXITO
    out = capsys.readouterr()
    assert "periods: turno, descanso" in out.out and "«fin de semana»" in out.err
    book = (vault / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    assert "periods: [turno, descanso]" in book
    assert main(["doctor", "period", *base], now=now) == EXITO
    assert "«fin de semana» no está en `periods`" in capsys.readouterr().out
    assert main(["assistant", "stylebook", "set-periods", "a", "a", *base], now=now) == RECHAZO
