"""`TUKU_NOW` fija el hoy de un vault de simulación."""

from __future__ import annotations

from datetime import datetime

import pytest

from tuku.cli import instante_simulado

RELOJ = datetime(2026, 12, 13, 17, 42, 31)


def test_fija_el_dia_y_la_hora_o_solo_el_dia() -> None:
    assert instante_simulado("2026-08-10 11:50", RELOJ) == datetime(2026, 8, 10, 11, 50)
    assert instante_simulado("2026-08-10", RELOJ) == datetime(2026, 8, 10, 17, 42)


def test_otro_formato_se_rechaza() -> None:
    with pytest.raises(ValueError):
        instante_simulado("10 de agosto", RELOJ)
