"""Los lectores aceptan los dos formatos y los escritores solo producen Markdown."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from tuku import doctor, entry, regenerate, scope, todo

MD = "[personal](ambitos/personal/personal.md)"


def test_los_lectores_leen_el_link_markdown_y_sacan_el_ambito_de_su_nombre() -> None:
    md = todo.parsear(f"- {MD}: (14:20) **Pendiente:** comprar pan")
    assert md is not None and md.ambito == "personal"

    anidado = todo.parsear(
        "- [pewma](ambitos/trabajo/pewma/pewma.md): (14:20) **Pendiente:** x"
    )
    assert anidado is not None and anidado.ambito == "pewma"

    ahora = f"## Lunes 7 de septiembre\n- {MD}: (09:00) **Señal:** algo\n"
    assert [(r.hora, r.ambito, r.cuerpo) for r in entry.registros(ahora)] == [
        ("09:00", "personal", "**Señal:** algo")
    ]


def test_los_escritores_producen_markdown_con_la_ruta_completa() -> None:
    fila = todo.Fila("esta semana", "", "2026-08-05", "personal", "comprar pan")
    assert fila.linea() == f"| esta semana |  | 2026-08-05 |  | {MD} | comprar pan |"
    cabecera = f"{todo.CABECERA}\n| - | - | - | - | - | - |"
    tabla = f"{cabecera}\n{fila.linea()}\n"
    assert todo.filas(tabla) == [fila]

    rutas = {"pewma": "ambitos/trabajo/pewma/pewma.md"}
    anidada = todo.Fila("con fecha", "2026-09-08", "2026-09-01", "pewma", "x")
    assert "[pewma](ambitos/trabajo/pewma/pewma.md)" in anidada.linea(rutas)
    assert regenerate.linea_de_la_ventana(anidada, date(2026, 9, 1), rutas) == (
        "- *(Sep/08)* [pewma](ambitos/trabajo/pewma/pewma.md): x"
    )


def test_la_actividad_del_ambito_reescribe_las_rutas_de_los_otros_links() -> None:
    ahora = (
        "---\ntype: Logbook\nfrom: 2026-09-07\nto: 2026-09-13\n---\n\n"
        "## Lunes 7 de septiembre\n\n"
        f"- {MD}: (09:00) Escribí [n](notas/n.md) con [otro](ambitos/otro/otro.md)\n\n"
        "---\n"
    )
    [linea] = scope.extraer_actividad_ambito(ahora, "personal")["## Lunes 7 de septiembre"]
    assert linea == "- Escribí [n](../../notas/n.md) con [otro](../otro/otro.md)"


def test_rutas_trae_ambitos_anidados_actividades_y_categorias(tmp_path: Path) -> None:
    def tocar(rel: str) -> None:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("", encoding="utf-8")

    tocar("ambitos/trabajo/pewma/pewma.md")
    tocar("ambitos/trabajo/pewma/reunion.md")
    tocar("ambitos/trabajo/AGENTS.md")
    assert scope.rutas(tmp_path) == {
        "trabajo": "ambitos/trabajo",
        "pewma": "ambitos/trabajo/pewma/pewma.md",
        "reunion": "ambitos/trabajo/pewma/reunion.md",
    }


def test_tuku_product_files_are_not_vault_content(tmp_path: Path) -> None:
    """`tuku/docs` yields no findings; `tuku/agents` is still checked."""
    broken = "[x](no-existe.md)\n"
    for rel in ("tuku/docs/guia.md", "tuku/agents/PIZARRA.md", "notas/a.md"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(broken, encoding="utf-8")

    assert doctor.archivos_md(tmp_path) == ["notas/a.md", "tuku/agents/PIZARRA.md"]
    assert "tuku/docs" not in doctor.revisar_links(tmp_path).salida
