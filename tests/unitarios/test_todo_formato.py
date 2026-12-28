"""Vistas derivadas de `PENDIENTES.md`: callouts en `AHORA.md` y resumen por ámbito."""

from __future__ import annotations

from tuku import todo_core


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
    assert "x-tuku-priorities: [tuku, personal, externo]" in nuevo
    assert "x-tuku-focus-scopes" not in nuevo
    esperado_periodo = (
        "> [!attention] Estoy en turno. El foco de mis prioridades:\n"
        "> <!-- Autogenerado desde el foco de cada ámbito priorizado -->\n"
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
        "> [!danger]- Pendientes atrasados\n"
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
        < nuevo.index("> [!danger]- Pendientes atrasados")
        < nuevo.index("> [!todo]- Pendientes de los próximos 7 días")
    )
    assert nuevo.count("enviar informe") == 1
    assert (
        vistas_en_ahora(nuevo, pendientes, rutas, hoy=date(2026, 8, 10), metadata=meta) == nuevo
    )

    resumen = documento_ambitos(pendientes, ["tuku", "personal"], metadata=meta)
    assert (
        "## tuku\n\n"
        "> [!attention] (Activo) Foco: cerrar v0.2\n"
        "> <!-- Autogenerado desde el frontmatter del ámbito -->\n\n> [!todo]" in resumen
    )
    meta_solo_estado = {**meta, "personal": scope_meta("---\nx-tuku-status: pausado\n---\n")}
    resumen_estado = documento_ambitos(
        pendientes, ["tuku", "personal"], metadata=meta_solo_estado
    )
    assert (
        "## personal\n\n"
        "> [!quote] (Pausado)\n"
        "> <!-- Autogenerado desde el frontmatter del ámbito -->\n\n> [!todo]" in resumen_estado
    )
    meta_perm = {**meta, "personal": scope_meta("---\nx-tuku-status: permanente\n---\n")}
    resumen_perm = documento_ambitos(pendientes, ["tuku", "personal"], metadata=meta_perm)
    assert (
        "## personal\n\n"
        "> [!example] (Permanente)\n"
        "> <!-- Autogenerado desde el frontmatter del ámbito -->\n\n> [!todo]" in resumen_perm
    )
    assert "## personal\n\n> [!todo]" in resumen
    assert "draft" not in resumen
    assert "stable" not in resumen


def test_el_plan_del_periodo_es_el_primer_callout_y_va_plegado() -> None:
    from datetime import date

    from tuku.regenerate import vistas_en_ahora

    ahora = (
        "---\nperiod: semana laboral\n---\n# Actividad diaria\n\n"
        "## Lunes 10 de agosto\n- [personal](p.md): (09:40) Pagué en Previred.\n"
    )
    pendientes = f"{todo_core.CABECERA}\n| --- | --- | --- | --- | --- | --- |\n"
    plan = "---\ntype: Report\n---\n\n# Plan\n\n## Plan\n\nIntención.\n"
    reportes = {
        "2026-08-03-semana-laboral.md": plan,  # nombre viejo, sigue siendo legible
        "2026-08-10_2026-08-16_semana-laboral.md": plan,
        "2026-08-17_2026-08-23_semana-laboral.md": plan,  # empieza después de hoy
        "2026-08-10_2026-08-16_turno.md": plan,  # otro período
    }
    hoy = date(2026, 8, 10)
    nuevo = vistas_en_ahora(ahora, pendientes, hoy=hoy, reportes=reportes)
    callout = (
        "# Actividad diaria\n\n"
        "> [!abstract]- Plan\n"
        "> <!-- Autogenerado desde "
        "reportes/periodos/2026-08-10_2026-08-16_semana-laboral.md -->\n"
        "> ![[reportes/periodos/2026-08-10_2026-08-16_semana-laboral#Plan]]\n\n"
        "> [!attention] Estoy en semana laboral"
    )
    assert callout in nuevo
    assert vistas_en_ahora(nuevo, pendientes, hoy=hoy, reportes=reportes) == nuevo
    # Sin reporte con capítulo `Plan` el callout sale.
    sin_plan = {"2026-08-10_2026-08-16_semana-laboral.md": "# Reporte\n\n## Intenciones\n"}
    assert "[!abstract]" not in vistas_en_ahora(nuevo, pendientes, hoy=hoy, reportes=sin_plan)
    assert "[!abstract]" not in vistas_en_ahora(nuevo, pendientes, hoy=hoy)


def test_el_plan_con_nombre_viejo_sigue_siendo_legible() -> None:
    from datetime import date

    from tuku.regenerate import plan_stem

    plan = "---\ntype: Report\n---\n\n# Plan\n\n## Plan\n\nIntención.\n"
    reportes = {"2026-08-10-semana-laboral.md": plan}
    assert (
        plan_stem("semana laboral", date(2026, 8, 10), reportes)
        == "reportes/periodos/2026-08-10-semana-laboral"
    )
