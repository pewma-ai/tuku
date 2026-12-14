"""Unitarios de `tuku.lint`: revisión de registros de AHORA.md en memoria.

Verifica la ontología cerrada (estricta) y abierta (permisiva), rangos de ciclo,
entradas vacías y formateo de hallazgos. Todo sin tocar disco.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from tuku import lint  # noqa: E402
from tuku.lint import CERRADA, ERROR, PREGUNTA, Hallazgo, formatear  # noqa: E402

pytestmark = pytest.mark.unitario

P = "[personal](ambitos/personal/personal.md)"
AHORA_VALIDO = f"""---
type: Logbook
status: draft
---

# Actividad diaria

## Martes 11 de agosto
- {P}: (12:00) **Señal:** el stock de cuadernos está bajo
- {P}: (11:00) **cadencia** revisar el correo
- {P}: (10:00) **Pendiente:** ~~comprar pan~~ lo compró Carmen
- {P}: (09:00) **Pendiente:** comprar pan
"""


CABECERA = "---\ntype: Logbook\nstatus: draft\n---\n\n"
DIA = "## Martes 11 de agosto\n"


def test_lint_de_lo_valido_o_sin_registros_no_tiene_hallazgos() -> None:
    hallazgos = lint.lint(AHORA_VALIDO, abiertos=["Señal:"])
    assert hallazgos == []
    assert formatear(hallazgos) == "entry lint: sin hallazgos."
    assert lint.lint("", abiertos=[]) == []
    assert lint.lint("# Solo comentarios\n\nTexto libre sin horas.\n", abiertos=[]) == []
    assert {"**Pendiente:**", "**cadencia**"} <= set(CERRADA)


def test_una_marca_cerrada_mal_escrita_es_error_y_dice_como_escribirla() -> None:
    texto = (
        f"{CABECERA}{DIA}"
        f"- {P}: (09:00) **pendiente:** comprar pan\n"
        f"- {P}: (11:00) **Cadencia** semanal\n"
    )
    errores = [h for h in lint.lint(texto, abiertos=[]) if h.grado == ERROR]
    assert len(errores) == 2
    for marca in ("**pendiente:**", "**Cadencia**"):
        assert any(marca in e.defecto for e in errores), marca
    assert all("ontología cerrada" in e.defecto for e in errores)
    assert all("Escríbela exactamente" in e.correccion for e in errores)


def test_una_clasificacion_del_libro_mal_escrita_es_error() -> None:
    [h] = lint.lint(
        f"{CABECERA}{DIA}- {P}: (09:00) **señal** pierdo ventas\n", abiertos=["Señal:"]
    )
    assert h.grado == ERROR and "**Señal:**" in h.correccion


def test_un_vocabulario_abierto_no_declarado_es_pregunta_y_declarado_no_dice_nada() -> None:
    [h] = lint.lint(
        f"{CABECERA}{DIA}- {P}: (09:00) **Llamada:** con don Rodolfo\n",
        abiertos=["Señal:"],
    )
    assert h.grado == PREGUNTA
    assert "**Llamada:**" in h.defecto
    assert "no está en el libro de estilo" in h.defecto
    assert "Se acepta igual" in h.correccion

    declarado = f"{CABECERA}{DIA}- {P}: (09:00) **Llamada:** con don Rodolfo\n"
    assert lint.lint(declarado, abiertos=["Llamada:"]) == []


def test_un_registro_de_cualquier_dia_es_valido() -> None:
    texto = f"{CABECERA}## Martes 25 de agosto\n- {P}: registro sin hora de un día antiguo\n"
    assert lint.lint(texto, abiertos=[]) == []


def test_formatear_y_str_de_los_hallazgos() -> None:
    reporte = formatear(
        [
            Hallazgo(10, ERROR, "defecto error", "corregir error"),
            Hallazgo(15, PREGUNTA, "defecto pregunta", "corregir pregunta"),
        ]
    )
    assert "AHORA.md:10: error: defecto error. corregir error" in reporte
    assert "AHORA.md:15: pregunta: defecto pregunta. corregir pregunta" in reporte
    assert "entry lint: 1 error(es), 1 pregunta(s)." in reporte
    assert str(Hallazgo(5, ERROR, "defecto", "corrección")) == (
        "AHORA.md:5: error: defecto. corrección"
    )
