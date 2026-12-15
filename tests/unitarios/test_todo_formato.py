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


def test_un_pendiente_con_fecha_va_solo_en_la_ventana_y_no_bajo_su_dia() -> None:
    from datetime import date

    from tuku.regenerate import vistas_en_ahora

    ahora = (
        "# Actividad diaria\n\n"
        "## Jueves 13 de agosto\n> [!todo] Pendientes del día\n> - 19:00 - reunión\n\n"
        "## Lunes 10 de agosto\n> [!todo] Pendientes del día\n> - viejo\n\n"
        "- [personal](p.md): (09:40) Pagué en Previred.\n"
    )
    pendientes = (
        f"{todo_core.CABECERA}\n| --- | --- | --- | --- | --- | --- |\n"
        "| con fecha | 2026-08-13 19:00 | 2026-08-10 |  |  | asistir a la reunión |\n"
    )
    nuevo = vistas_en_ahora(ahora, pendientes, hoy=date(2026, 8, 10))
    assert "## Jueves 13 de agosto" not in nuevo
    assert "Pendientes del día" not in nuevo
    assert "*(Ago/13 19:00)* asistir a la reunión" in nuevo
    assert "## Lunes 10 de agosto\n- [personal](p.md): (09:40) Pagué en Previred." in nuevo
    assert vistas_en_ahora(nuevo, pendientes, hoy=date(2026, 8, 10)) == nuevo


def test_vistas_en_ahora_pone_callouts_de_periodo_y_atrasados() -> None:
    from datetime import date

    from tuku.regenerate import vistas_en_ahora

    ahora = "---\nperiod: turno\n---\n\n# Actividad diaria\n\n## Lunes 10 de agosto\n- hecho\n"
    pendientes = (
        f"{todo_core.CABECERA}\n| --- | --- | --- | --- | --- | --- |\n"
        "| con fecha | 2026-08-05 | 2026-08-01 |  |  | pagar patente |\n"
        "| con fecha | 2026-08-10 14:00 | 2026-08-08 |  |  | enviar informe |\n"
        "| con fecha | 2026-08-13 | 2026-08-10 |  |  | llamar al banco |\n"
    )
    nuevo = vistas_en_ahora(ahora, pendientes, hoy=date(2026, 8, 10))
    assert "> [!important] Estoy en turno" in nuevo
    assert "> [!warning]- Pendientes atrasados\n> - *(Ago/05)* pagar patente" in nuevo
    assert (
        "> [!tip]+ Pendientes de hoy: ¡A por ello!\n"
        "> - *(Ago/10 14:00)* enviar informe" in nuevo
    )
    assert (
        "> [!todo]+ Pendientes de los próximos 7 días\n> - *(Ago/13)* llamar al banco" in nuevo
    )
    assert (
        nuevo.index("> [!important] Estoy en turno")
        < nuevo.index("> [!warning]- Pendientes atrasados")
        < nuevo.index("> [!todo]+ Pendientes de los próximos 7 días")
        < nuevo.index("> [!tip]+ Pendientes de hoy: ¡A por ello!")
    )
    assert nuevo.count("enviar informe") == 1
    assert vistas_en_ahora(nuevo, pendientes, hoy=date(2026, 8, 10)) == nuevo
