"""Unitarios de `tuku.note`: el nombre del archivo, la constancia y el lint.

Todo en memoria. Lo que escribe archivos (`crear`, `crear_con_constancia`) lo
verifican los escenarios, que miran sus efectos completos sobre el vault.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from tuku import note  # noqa: E402

pytestmark = pytest.mark.unitario


def test_slug_convierte_el_titulo_en_nombre_de_archivo() -> None:
    assert note.slug("Cómo funciona el cobro de gastos comunes") == (
        "como-funciona-el-cobro-de-gastos-comunes"
    )
    for titulo, esperado in [
        ("  espacios  alrededor  ", "espacios-alrededor"),
        ("signos: ¿y esto?", "signos-y-esto"),
        ("ÑANDÚ en mayúsculas", "nandu-en-mayusculas"),
        ("", ""),
    ]:
        assert note.slug(titulo) == esperado, titulo


def test_la_constancia_enlaza_a_la_nota_y_a_su_ambito_si_lo_hay() -> None:
    assert note.registro_de_constancia(
        Path("notas/gastos-comunes.md"), hour="21:15", scope="depto-centro"
    ) == (
        "- [depto-centro](ambitos/depto-centro/depto-centro.md): (21:15) "
        "Escribí la nota [gastos-comunes](notas/gastos-comunes.md)"
    )
    assert note.registro_de_constancia(Path("notas/algo.md"), hour="09:00") == (
        "- (09:00) Escribí la nota [algo](notas/algo.md)"
    )


def test_el_lint_pide_un_motivo_por_cada_enlace_de_ver_ademas() -> None:
    sana = "# Nota\n\ncuerpo\n\n## Ver además\n\n- [[depto-centro]] — el ámbito del cobro\n"
    assert note.lint(sana) == []
    assert note.lint("# Nota\n\ncuerpo\n") == [], "la sección es opcional"
    assert note.lint("") == []

    [sin_motivo] = note.lint("# Nota\n\ncuerpo\n\n## Ver además\n\n- [[depto-centro]]\n")
    assert "para qué conecta" in sin_motivo and "línea 7" in sin_motivo

    adorno = "# Nota\n\ncuerpo\n\n## Ver además\n\n- [[depto-centro]] —\n"
    assert len(note.lint(adorno)) == 1, "un guion de adorno no cuenta como motivo"

    cuerpo = "# Nota\n\nVer [Pagos](pagos.md) y [web](https://a.b).\n"
    assert note.lint(cuerpo) == [], "un enlace del cuerpo no hay que repetirlo en la sección"


def test_aliases_en_linea_o_en_bloque() -> None:
    from tuku.note import aliases

    assert aliases('---\ntype: Note\naliases: [Rodolfo, "don Rodolfo"]\n---\n# R\n') == [
        "Rodolfo",
        "don Rodolfo",
    ]
    assert aliases("---\naliases:\n  - LR\n  - Los Robles\ntype: Note\n---\n") == [
        "LR",
        "Los Robles",
    ]
    assert aliases("# sin frontmatter\n") == []


def test_compose_escribe_los_aliases_que_context_ofrece_al_agente() -> None:
    from datetime import date

    texto = note.compose(
        title="Rodolfo Cifuentes",
        body="Administrador.",
        today=date(2026, 8, 11),
        aliases=["don Rodolfo", "Rodolfo"],
    )
    assert "type: Note\naliases: [don Rodolfo, Rodolfo]\ncreated: 2026-08-11" in texto
    assert note.aliases(texto) == ["don Rodolfo", "Rodolfo"]


def test_compose_sin_ambito_no_escribe_ver_ademas_ni_lista_los_links_del_cuerpo() -> None:
    texto = note.compose(
        title="Patricia Soto", body="De la [imprenta](imprenta.md).", today=date(2026, 8, 21)
    )
    assert "## Ver además" not in texto
    sin_motivo = note.compose(
        title="Patricia Soto", body="x", scope="abasteduc", today=date(2026, 8, 21)
    )
    assert "scope: abasteduc" in sin_motivo and "## Ver además" not in sin_motivo
    con = note.compose(
        title="Patricia Soto",
        body="x",
        scope="abasteduc",
        today=date(2026, 8, 21),
        why="es la contraparte estratégica del ámbito",
    )
    assert con.rstrip().endswith(": es la contraparte estratégica del ámbito")
    assert note.lint(texto) == [] and note.lint(con) == []


def test_el_frontmatter_lleva_scope_y_author_solo_si_los_hay() -> None:
    con = note.compose(
        title="Personas", body="x", scope="abasteduc", today=date(2026, 8, 10), autor="jpgil"
    )
    assert con.startswith("---\ntype: Note\nscope: abasteduc\nauthor: jpgil\ncreated:")
    sin = note.compose(title="Personas", body="x", today=date(2026, 8, 10))
    assert "scope:" not in sin and "author:" not in sin


def test_el_enlace_al_ambito_se_suma_al_ver_ademas_del_cuerpo() -> None:
    cuerpo = (
        "Es la contraparte.\n\n## Ver además\n\n"
        "* [Cómo cotizo](como-cotizo.md): para cotizarle"
    )
    texto = note.compose(
        title="Patricia Soto",
        body=cuerpo,
        scope="abasteduc",
        today=date(2026, 8, 21),
        why="para ver quién compra en abasteduc",
    )
    assert texto.count("## Ver además") == 1
    assert "(como-cotizo.md): para cotizarle\n* " in texto
    assert texto.rstrip().endswith(": para ver quién compra en abasteduc")
    assert note.lint(texto) == []
