"""`## Actividad reciente`: lo del ámbito en las bitácoras de los últimos doce meses."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from tuku import init, scope

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
ENLACE = "[colegio-los-robles](ambitos/colegio-los-robles/colegio-los-robles.md)"


def _bitacora(desde: str, hasta: str, dias: str) -> str:
    return f"---\ntype: Logbook\nstatus: stable\nfrom: {desde}\nto: {hasta}\n---\n\n{dias}"


def test_agrupa_por_mes_del_mas_reciente_al_mas_antiguo_y_deja_fuera_lo_anterior_a_scope_days(
    tmp_path: Path,
) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO)
    scope.crear(v, "colegio-los-robles")
    (v / "reportes" / "bitacoras").mkdir(parents=True, exist_ok=True)
    reciente = _bitacora(
        "2026-09-28",
        "2026-10-04",
        f"## Jueves 1 de octubre\n\n- {ENLACE}: (10:00) entregué 40 cuadernos\n\n"
        f"## Martes 29 de septiembre\n\n- {ENLACE}: (09:00) cotizé la reposición\n\n"
        f"## Lunes 28 de septiembre\n\n- {ENLACE}: (09:00) pedí la factura\n",
    )
    vieja = _bitacora(
        "2026-08-03",
        "2026-08-09",
        f"## Lunes 3 de agosto\n\n- {ENLACE}: (09:00) esto ya no cuenta\n",
    )
    (v / "reportes" / "bitacoras" / "bitacora-2026-09-28-2026-10-04.md").write_text(
        reciente, encoding="utf-8"
    )
    (v / "reportes" / "bitacoras" / "bitacora-2026-08-03-2026-08-09.md").write_text(
        vieja, encoding="utf-8"
    )

    scope.actualizar_pagina(v, "colegio-los-robles", date(2026, 10, 5))
    pagina = (v / "ambitos/colegio-los-robles/colegio-los-robles.md").read_text(
        encoding="utf-8"
    )
    recientes = pagina.split("## Actividad reciente", 1)[1]
    assert recientes.index("### Octubre 2026") < recientes.index("### Septiembre 2026")
    assert "- 1 - entregué 40 cuadernos" in recientes
    assert "- 29 - cotizé la reposición" in recientes
    assert recientes.index("- 29 - ") < recientes.index("- 28 - "), (
        "dentro del mes, el día más nuevo arriba"
    )
    assert "esto ya no cuenta" not in recientes


def test_la_ventana_de_la_pagina_es_scope_days_y_se_cambia_en_el_libro(tmp_path: Path) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO)
    scope.crear(v, "colegio-los-robles")
    (v / "reportes" / "bitacoras").mkdir(parents=True, exist_ok=True)
    (v / "reportes" / "bitacoras" / "bitacora-2026-09-28-2026-10-04.md").write_text(
        _bitacora(
            "2026-09-28",
            "2026-10-04",
            f"## Jueves 1 de octubre\n\n- {ENLACE}: (10:00) entregué 40 cuadernos\n\n"
            f"## Lunes 28 de septiembre\n\n- {ENLACE}: (09:00) pedí la factura\n",
        ),
        encoding="utf-8",
    )
    libro = v / "LIBRO-DE-ESTILO.md"
    libro.write_text(
        libro.read_text(encoding="utf-8").replace("scope_days: 30", "scope_days: 5"),
        encoding="utf-8",
    )
    scope.actualizar_pagina(v, "colegio-los-robles", date(2026, 10, 5))
    pagina = (v / "ambitos/colegio-los-robles/colegio-los-robles.md").read_text(
        encoding="utf-8"
    )
    recientes = pagina.split("## Actividad reciente", 1)[1]
    assert "- 1 - entregué 40 cuadernos" in recientes
    assert "pedí la factura" not in recientes


def test_update_pages_matches_single_page_update_and_is_idempotent(tmp_path: Path) -> None:
    from tuku import scope_tree

    v = init.init(tmp_path / "v", home=RAIZ_REPO)
    scope.crear(v, "colegio-los-robles")
    (v / "reportes" / "bitacoras").mkdir(parents=True, exist_ok=True)
    (v / "reportes" / "bitacoras" / "bitacora-2026-09-28-2026-10-04.md").write_text(
        _bitacora(
            "2026-09-28",
            "2026-10-04",
            f"## Jueves 1 de octubre\n\n- {ENLACE}: (10:00) entregué 40 cuadernos\n",
        ),
        encoding="utf-8",
    )

    rutas = scope_tree.rutas(v)
    changed = scope.update_pages(v, rutas, date(2026, 10, 5))
    assert any(p.name == "colegio-los-robles.md" for p in changed)
    assert scope.update_pages(v, rutas, date(2026, 10, 5)) == []
    assert scope.actualizar_pagina(v, "colegio-los-robles", date(2026, 10, 5)) is None
