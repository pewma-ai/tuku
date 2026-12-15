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

    from tuku.regenerate import documento_ambitos, scope_meta, vistas_en_ahora

    ahora = (
        "---\nperiod: turno\nx-tuku-focus-scopes: [tuku, personal, externo]\n---\n\n"
        "# Actividad diaria\n\n## Lunes 10 de agosto\n- hecho\n"
    )
    pendientes = (
        f"{todo_core.CABECERA}\n| --- | --- | --- | --- | --- | --- |\n"
        "| con fecha | 2026-08-05 | 2026-08-01 |  |  | pagar patente |\n"
        "| con fecha | 2026-08-10 14:00 | 2026-08-08 |  |  | enviar informe |\n"
        "| con fecha | 2026-08-13 | 2026-08-10 |  |  | llamar al banco |\n"
    )
    rutas = {
        "tuku": "ambitos/tuku/tuku.md",
        "personal": "ambitos/personal/personal.md",
    }
    meta = {
        "tuku": scope_meta(
            "---\nstatus: draft\nx-tuku-status: activo\nx-tuku-focus: cerrar v0.2\n---\n"
        ),
        "personal": scope_meta("---\nstatus: stable\n---\n"),
    }
    nuevo = vistas_en_ahora(ahora, pendientes, rutas, hoy=date(2026, 8, 10), metadata=meta)
    esperado_periodo = (
        "> [!important] Estoy en turno. Foco:\n"
        "> <!-- Autogenerado desde el foco de cada ámbito -->\n"
        "> - [tuku](ambitos/tuku/tuku.md): cerrar v0.2\n"
        "> - [personal](ambitos/personal/personal.md)\n"
        "> - externo"
    )
    assert esperado_periodo in nuevo
    assert (
        "> [!tip] Pendientes de hoy: ¡A por ello!\n"
        "> <!-- Autogenerado desde PENDIENTES.md -->\n"
        "> - *(Ago/10 14:00)* enviar informe" in nuevo
    )
    assert (
        "> [!warning]- Pendientes atrasados\n"
        "> <!-- Autogenerado desde PENDIENTES.md -->\n"
        "> - *(Ago/05)* pagar patente" in nuevo
    )
    assert (
        "> [!todo]- Pendientes de los próximos 7 días\n"
        "> <!-- Autogenerado desde PENDIENTES.md -->\n"
        "> - *(Ago/13)* llamar al banco" in nuevo
    )
    assert (
        nuevo.index(esperado_periodo)
        < nuevo.index("> [!tip] Pendientes de hoy: ¡A por ello!")
        < nuevo.index("> [!warning]- Pendientes atrasados")
        < nuevo.index("> [!todo]- Pendientes de los próximos 7 días")
    )
    assert nuevo.count("enviar informe") == 1
    assert (
        vistas_en_ahora(nuevo, pendientes, rutas, hoy=date(2026, 8, 10), metadata=meta) == nuevo
    )

    resumen = documento_ambitos(pendientes, ["tuku", "personal"], metadata=meta)
    assert (
        "## tuku\n\n- **Estado:** activo\n\n"
        "> [!important] Foco: cerrar v0.2\n"
        "> <!-- Autogenerado desde el frontmatter del ámbito -->\n\n> [!todo]" in resumen
    )
    assert "## personal\n\n> [!todo]" in resumen
    assert "draft" not in resumen
    assert "stable" not in resumen
