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
    previo = "---\ntype: Derived\ndescription: \"Los pendientes.\"\norigin: x\n---\n\notro\n"
    assert conservar_claves(generado, previo) == (
        "---\ntype: Derived\ndescription: \"Los pendientes.\"\norigin: PENDIENTES.md\n---\n"
        "\n# Vista\n"
    )
    assert conservar_claves(generado, None) == generado


def test_una_clasificacion_del_libro_mal_escrita_es_error() -> None:
    from tuku.lint import ERROR, lint

    ahora = "## Lunes 10 de agosto\n- [personal](p.md): **señal** pierdo ventas\n"
    (hallazgo,) = lint(ahora, abiertos=["Señal:"])
    assert hallazgo.grado == ERROR and "**Señal:**" in hallazgo.correccion
