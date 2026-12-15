"""Lo que `tuku doctor` acepta de un vault como `tuku-pyme`, que no tiene `reglas/`."""

from __future__ import annotations

from tuku.doctor import inexistentes
from tuku.lint import clasificaciones_del_libro
from tuku.regenerate import conservar_claves


def test_las_clasificaciones_salen_del_libro() -> None:
    libro = "Puede empezar con `**Señal:**` o `**Decisión:**`. Otra vez **Señal:**."
    assert clasificaciones_del_libro(libro) == ["Señal:", "Decisión:"]


def test_un_sustantivo_solo_nombra_una_familia_de_comandos() -> None:
    comandos = frozenset({"scope create", "scope move", "doctor"})
    assert inexistentes(["scope", "doctor todo", "scope create", "nada"], comandos) == ["nada"]


def test_la_vista_conserva_las_claves_que_agrego_el_vault() -> None:
    generado = "---\ntype: Derived\norigin: PENDIENTES.md\n---\n\n# Vista\n"
    previo = '---\ntype: Derived\ndescription: "Los pendientes."\norigin: x\n---\n\notro\n'
    assert conservar_claves(generado, previo) == (
        '---\ntype: Derived\ndescription: "Los pendientes."\norigin: PENDIENTES.md\n---\n'
        "\n# Vista\n"
    )
    assert conservar_claves(generado, None) == generado


def test_una_clasificacion_del_libro_mal_escrita_es_error() -> None:
    from tuku.lint import ERROR, lint

    ahora = "## Lunes 10 de agosto\n- [personal](p.md): **señal** pierdo ventas\n"
    (hallazgo,) = lint(ahora, abiertos=["Señal:"])
    assert hallazgo.grado == ERROR and "**Señal:**" in hallazgo.correccion


def test_el_libro_avisa_lo_que_le_falta_del_template_con_su_texto() -> None:
    from tuku.doctor import revisar_stylebook

    template = (
        "# Libro\n\n## El autor\n\n#todo: personalizar este capítulo\n\nQuién eres.\n\n"
        "## Nota\n\nUna idea en `notas/`.\n\n"
        "## Valores\n\n```yaml\nscope_default: personal\nwindow_days: 7\n```\n"
    )
    vault = (
        "# Libro\n\n## El autor\n\nAndrea.\n\n"
        "## Valores\n\n```yaml\nscope_default: ventas\n```\n"
    )
    revision = revisar_stylebook(vault, template)
    assert revision.sano and revision.aviso
    assert "falta el capítulo `## Nota`" in revision.salida
    assert "#todo: el usuario debe revisar este capítulo" in revision.salida
    assert "Una idea en `notas/`." in revision.salida
    assert "`window_days`" in revision.salida
    assert "capítulo `## El autor`" not in revision.salida

    sin_autor = revisar_stylebook(template, template)
    assert sin_autor.sano and sin_autor.aviso, "un capítulo con #todo: es un aviso"
    assert "`## El autor` tiene pendiente «personalizar este capítulo»" in sin_autor.salida
    assert "falta el capítulo" not in sin_autor.salida

    al_dia = revisar_stylebook(
        template.replace("#todo: personalizar este capítulo\n\n", ""), template
    )
    assert al_dia.sano and not al_dia.aviso
    assert not revisar_stylebook(vault, None).aviso
