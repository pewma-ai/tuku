"""Abrir y cerrar un pendiente escribe `**Pendiente:** texto` y `**Hecho:** ~~texto~~`."""

from __future__ import annotations

from tuku import todo_core
from tuku.todo_core import Marca

P = "[personal](ambitos/personal/personal.md)"


def test_parsear_lee_la_apertura_y_el_cierre() -> None:
    assert todo_core.parsear(f"- (09:00) {P}: **Pendiente:** enviar la cotización") == Marca(
        "**Pendiente:**", "personal", "enviar la cotización"
    )
    assert todo_core.parsear("- (10:00) **Hecho:** ~~enviar la cotización~~") == Marca(
        "**Hecho:**", None, "enviar la cotización"
    )
    assert todo_core.parsear("- (10:00) **pendiente**: enviar la cotización") is None


def test_el_cierre_es_siempre_tachado() -> None:
    esperado = "**Hecho:** ~~avisar~~"
    assert todo_core.canonizar("**Hecho:** avisar") == esperado
    assert todo_core.canonizar("**Hecho:** ~~avisar~~") == esperado
    assert todo_core.canonizar("avisar") == "avisar"
