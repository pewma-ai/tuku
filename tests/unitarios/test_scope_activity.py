"""Tests unitarios para funciones puras de ámbitos (actividad, keywords, categorías)."""

from __future__ import annotations

from datetime import date

from tuku import scope

HOY = date(2026, 8, 12)
P = "[personal](ambitos/personal/personal.md)"
D = "[depto-centro](ambitos/depto-centro/depto-centro.md)"
T = "[trabajo](ambitos/trabajo/trabajo.md)"
AHORA_EJEMPLO = f"""---
type: Logbook
status: draft
---

# Actividad diaria

## Martes 11 de agosto
- {P}: (09:12) **Señal:** la administradora responde con retraso
- (11:30) hice la consulta presencial por el standing desk
- {P}: (14:20) **Pendiente:** avisar de los GGCC
- (18:40) le mandé la boleta de gastos comunes del {D} a la administradora
- {D}: (21:15) Escribí la nota [como-funciona-el-cobro](notas/como-funciona-el-cobro.md)

## Miércoles 12 de agosto
- {P}: (09:00) **Pendiente:** pagar sesión
- {T}: (16:00) reunión de equipo

---
"""


def test_extraer_actividad_ambito_omite_hora_y_agrupa_por_dia() -> None:
    act_depto = scope.extraer_actividad_ambito(AHORA_EJEMPLO, "depto-centro")
    assert list(act_depto.keys()) == ["## Martes 11 de agosto"]
    assert act_depto["## Martes 11 de agosto"] == [
        "- le mandé la boleta de gastos comunes del depto-centro a la administradora",
        "- Escribí la nota [como-funciona-el-cobro](../../notas/como-funciona-el-cobro.md)",
    ]

    act_personal = scope.extraer_actividad_ambito(AHORA_EJEMPLO, "personal")
    assert len(act_personal["## Martes 11 de agosto"]) == 2
    assert act_personal["## Miércoles 12 de agosto"] == ["- **Pendiente:** pagar sesión"]

    assert scope.extraer_actividad_ambito(AHORA_EJEMPLO, "no-existe") == {}


def test_actualizar_contenido_pagina_crea_secciones_es_idempotente_y_preserva_el_resumen() -> (
    None
):
    base = (
        "---\ntype: Scope\nkeywords: [depto-centro]\n---\n"
        "# depto-centro\n\n![[../PENDIENTES-AMBITOS.md#^depto-centro]]"
    )
    res1 = scope.actualizar_contenido_pagina(base, AHORA_EJEMPLO, "depto-centro", hoy=HOY)
    assert "## Esta semana" in res1
    assert "### Martes 11 de agosto" in res1
    assert "- le mandé la boleta de gastos comunes del depto-centro" in res1
    assert "- 18:40 - " not in res1
    assert "## Actividad reciente" in res1
    assert "### Agosto 2026" in res1
    otra = scope.actualizar_contenido_pagina(res1, AHORA_EJEMPLO, "depto-centro", hoy=HOY)
    assert otra == res1

    con_resumen = (
        "---\ntype: Scope\nkeywords: [depto-centro]\n---\n# depto-centro\n\n"
        "![[../PENDIENTES-AMBITOS.md#^depto-centro]]\n\n"
        "## Esta semana\n\n"
        "## Actividad reciente\n"
        "### Julio 2026\n"
        "- Resumen generado por LLM que debe conservarse intacto.\n"
    )
    res = scope.actualizar_contenido_pagina(
        con_resumen, AHORA_EJEMPLO, "depto-centro", hoy=HOY
    )
    assert "### Julio 2026" in res
    assert "- Resumen generado por LLM que debe conservarse intacto." in res
    assert "### Martes 11 de agosto" in res


def test_keywords_se_leen_del_frontmatter() -> None:
    pagina = (
        "---\ntype: Scope\nkeywords: [depto-centro, depto centro, departamento]\n"
        "---\n# Titulo\n"
    )
    assert scope.keywords(pagina) == ["depto-centro", "depto centro", "departamento"]
    assert scope.keywords("---\ntype: Scope\nkeywords: []\n---\n") == []
    assert scope.keywords("---\ntype: Scope\n---\n") == []
    assert scope.keywords("") == []


def test_esta_semana_vacia_y_categorias_en_memoria() -> None:
    assert scope.formatear_esta_semana({}) == "## Esta semana"

    texto = "- 10:00 - [[clientes]] reunión con cliente\n- 11:00 - [[personal]] compras\n"
    [hallazgo] = scope.lint_categorias(texto, categorias=["clientes"])
    assert "clientes es una categoría" in hallazgo
    assert "no puede apuntar a una" in hallazgo
    assert scope.lint_categorias(texto, categorias=[]) == []


def test_una_pagina_con_secciones_propias_antes_no_crece_al_regenerarse() -> None:
    base = (
        "---\ntype: Scope\nkeywords: [depto-centro]\n---\n# depto-centro\n\n"
        "## Actividad reciente\n- Nada por ahora\n\n## Histórico\n- Nada por ahora\n"
    )
    una = scope.actualizar_contenido_pagina(base, AHORA_EJEMPLO, "depto-centro", hoy=HOY)
    otra = scope.actualizar_contenido_pagina(una, AHORA_EJEMPLO, "depto-centro", hoy=HOY)
    assert otra == una
