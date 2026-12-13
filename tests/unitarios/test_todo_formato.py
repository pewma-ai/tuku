"""Abrir un pendiente escribe `**Pendiente:** texto`; cerrarlo, el mismo texto tachado."""

from __future__ import annotations

from tuku import todo_core
from tuku.todo_core import Marca

P = "[personal](ambitos/personal/personal.md)"


def test_parsear_distingue_la_apertura_del_cierre() -> None:
    assert todo_core.parsear(f"- {P}: (09:00) **Pendiente:** enviar la cotización") == Marca(
        todo_core.ABRE, "personal", "enviar la cotización"
    )
    cierre = todo_core.parsear(f"- {P}: (10:00) **Pendiente:** ~~enviar la cotización~~")
    assert cierre == Marca(todo_core.CIERRA, "personal", "enviar la cotización")
    assert todo_core.parsear("- (10:00) **Pendiente:** ~~avisar~~ lo hizo Carmen") == Marca(
        todo_core.CIERRA, None, "avisar", "lo hizo Carmen"
    )
    assert todo_core.parsear("- (10:00) **Hecho:** ~~avisar~~") is None


def test_el_cierre_tacha_el_texto_y_deja_la_explicacion_sin_tachar() -> None:
    assert todo_core.cierre("avisar") == "**Pendiente:** ~~avisar~~"
    esperado = "**Pendiente:** ~~avisar~~ lo hizo Carmen"
    assert todo_core.cierre("avisar", "lo hizo Carmen") == esperado
