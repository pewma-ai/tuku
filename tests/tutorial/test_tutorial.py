"""El tutorial como prueba: cómo se leen los capítulos y el veredicto del juez.

Nada de esto llama a un modelo. Lo caro (el agente, el juez) lo corre
`tests/tutorial/scripts/test-tui.py tutorial`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))

import estados

import tutorial


def _capitulo(tmp_path: Path, texto: str, nombre: str = "02-registrar.md") -> tutorial.Capitulo:
    archivo = tmp_path / nombre
    archivo.write_text(texto, encoding="utf-8")
    return tutorial.leer_capitulo(2, archivo)


def test_el_tip_es_la_frase_y_el_check_va_con_su_paso(tmp_path: Path) -> None:
    cap = _capitulo(
        tmp_path,
        "# 2. Registrar\n\n## Uno\n\n> [!tip] Dile a tu agente\n> Hola.\n>\n> Adiós.\n\n"
        "> [!check] Qué debería pasar\n> - Queda escrito.\n> - Con hora.\n",
    )
    assert cap.titulo == "2. Registrar"
    assert cap.id == "tutorial-02-registrar"
    [paso] = cap.pasos
    assert paso.texto == "Hola.\n\nAdiós."
    assert paso.checks == ["Queda escrito.", "Con hora."]


def test_una_alternativa_no_es_otro_paso(tmp_path: Path) -> None:
    cap = _capitulo(
        tmp_path,
        "## A\n\n> [!tip] Dile a tu agente\n> Uno.\n\n> [!tip] O dile a tu agente\n> Dos.\n",
    )
    assert [p.texto for p in cap.pasos] == ["Uno."]


def test_un_check_en_otra_seccion_sigue_al_paso_anterior(tmp_path: Path) -> None:
    cap = _capitulo(
        tmp_path,
        "## Cambiar\n\n> [!tip] Dile\n> Uno.\n\n## Qué apareció\n\n"
        "> [!check] Qué debería pasar\n> - Hay un archivo.\n",
    )
    assert [p.checks for p in cap.pasos] == [["Hay un archivo."]]


def test_lo_que_se_muestra_de_andrea_no_es_un_paso(tmp_path: Path) -> None:
    cap = _capitulo(tmp_path, "> [!example] AHORA.md\n>\n> - Partí.\n\n> [!tip] Dile\n> Uno.\n")
    assert [(p.texto, p.checks) for p in cap.pasos] == [("Uno.", [])]


def test_la_tabla_de_un_check_da_una_afirmacion_por_fila(tmp_path: Path) -> None:
    cap = _capitulo(
        tmp_path,
        "> [!tip] Dile\n> Uno.\n\n> [!check] Qué debería pasar\n> Quedan:\n>\n"
        "> | A | B |\n> | --- | --- |\n> | x | y |\n",
    )
    assert cap.pasos[0].checks == ["Quedan:", "| A | B |", "| x | y |"]


def test_un_check_antes_de_todo_paso_abre_la_conversacion(tmp_path: Path) -> None:
    cap = _capitulo(tmp_path, "# 10. X\n\n> [!check] Qué debería pasar\n> - Propone.\n")
    assert cap.pasos[0].texto == tutorial.APERTURA


def test_los_capitulos_del_tutorial_se_leen_y_juzgan_algo() -> None:
    assert sorted(tutorial.archivos()) == sorted(estados.INICIO)
    for n in tutorial.archivos():
        cap = tutorial.leer_capitulo(n)
        assert cap.pasos, cap.archivo.name
        assert any(p.checks for p in cap.pasos), cap.archivo.name
        assert all(p.texto for p in cap.pasos), cap.archivo.name


def test_los_capitulos_pedidos() -> None:
    assert tutorial.rango("", 10) == list(range(1, 11))
    assert tutorial.rango("6", 10) == [6]
    assert tutorial.rango("3-5", 10) == [3, 4, 5]
    assert tutorial.rango("1,4,7", 10) == [1, 4, 7]
    with pytest.raises(tutorial.CapituloNoEncontrado):
        tutorial.rango("a", 10)


def test_el_reloj_parte_con_el_capitulo_y_avanza() -> None:
    reloj = tutorial.Reloj(4)
    assert [reloj.ahora(), reloj.ahora()] == ["2026-08-18 08:40", "2026-08-18 08:50"]


def test_el_veredicto_del_juez_y_lo_que_no_contesto() -> None:
    salida = "1. CUMPLE\n2. NO CUMPLE: la fila sigue en PENDIENTES.md\n"
    assert tutorial.leer_veredicto(salida, 3) == [
        (True, ""),
        (False, "la fila sigue en PENDIENTES.md"),
        (False, "el juez no contestó esta afirmación"),
    ]


def test_el_juez_con_criterio_deja_pasar_lo_razonable_y_falla_lo_inaceptable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import criterio

    prompt = "…\n## Afirmaciones\n1. A\n2. B\n3. C\n\nResponde una línea…"
    niveles = iter(
        [
            criterio.Veredicto("RAZONABLE", "otro camino"),
            criterio.Veredicto("INACEPTABLE", "inventó"),
        ]
    )
    monkeypatch.setattr(criterio, "juzgar", lambda *a, **k: next(niveles))
    juez = tutorial.con_criterio(lambda p, n: [(True, ""), (False, "x"), (False, "y")])
    assert juez(prompt, 3) == [
        (True, ""),
        (True, "RAZONABLE: otro camino"),
        (False, "INACEPTABLE: inventó"),
    ]


def test_la_medicion_es_cumple_parcial_o_error() -> None:
    assert tutorial.grado_de(True, "Paso 1: x") == "CUMPLE"
    assert tutorial.grado_de(True, "Paso 1: x → RAZONABLE: otro camino") == "CUMPLE"
    assert tutorial.grado_de(True, "Paso 1: x → DISCUTIBLE: se aparta") == "PARCIAL"
    assert tutorial.grado_de(False, "Paso 1: x → INACEPTABLE: no") == "ERROR"

    parcial = [(True, "a"), (True, "b → DISCUTIBLE: c")]
    assert tutorial.grado_del_capitulo(parcial) == "PARCIAL"
    assert tutorial.grado_del_capitulo([*parcial, (False, "d")]) == "ERROR"
    assert tutorial.grado_del_capitulo([(True, "a")]) == "CUMPLE"
