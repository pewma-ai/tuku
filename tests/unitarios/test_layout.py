"""Cada reporte vive en `reportes/<tipo>/`; lo que no está ahí se mueve con sus enlaces."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from tuku import archive, archivo, layout

PERIODO = "reportes/2026-12-17_2026-12-22_turno.md"
MOM = "reportes/2026-12-17_2026-12-22_turno_mom.md"
REPORTE = "---\ntype: Report\n---\n"
FILES = {
    "AHORA.md": (
        "> <!-- Autogenerado desde reportes/2026-12-17_2026-12-22_turno.md -->\n"
        "> ![[reportes/2026-12-17_2026-12-22_turno#Plan]]\n"
        f"- [mom]({MOM})\n"
    ),
    "bitacoras/2026.md": (
        "- [casa](../ambitos/casa/casa.md) "
        "[mom](../reportes/2026-12-17_2026-12-22_turno_mom.md)\n"
    ),
    PERIODO: REPORTE + "[mom](2026-12-17_2026-12-22_turno_mom.md)\n",
    MOM: '---\ntype: "Report"\n---\n',
    "notas/a.md": "[x](./b.md)\n",
}


def test_cada_archivo_va_a_la_carpeta_de_su_tipo_y_los_enlaces_lo_siguen() -> None:
    m = layout.plan_migration(FILES)
    assert m.moves == {
        "bitacoras/2026.md": "reportes/bitacoras/2026.md",
        PERIODO: "reportes/periodos/2026-12-17_2026-12-22_turno.md",
        MOM: "reportes/mom/2026-12-17_2026-12-22_turno.md",
    }
    assert m.texts["AHORA.md"] == (
        "> <!-- Autogenerado desde reportes/periodos/2026-12-17_2026-12-22_turno.md -->\n"
        "> ![[reportes/periodos/2026-12-17_2026-12-22_turno#Plan]]\n"
        "- [mom](reportes/mom/2026-12-17_2026-12-22_turno.md)\n"
    )
    assert m.texts["reportes/bitacoras/2026.md"] == (
        "- [casa](../../ambitos/casa/casa.md) [mom](../mom/2026-12-17_2026-12-22_turno.md)\n"
    )
    assert "(../mom/2026-12-17_2026-12-22_turno.md)" in m.texts[m.moves[PERIODO]]
    assert "notas/a.md" not in m.texts
    migrated = {m.moves.get(k, k): m.texts.get(m.moves.get(k, k), v) for k, v in FILES.items()}
    assert layout.plan_migration(migrated) == layout.Migration()


def test_un_destino_distinto_o_un_archivo_sin_tipo_se_quedan() -> None:
    files = {
        "bitacoras/2026.md": "viejo\n",
        "reportes/bitacoras/2026.md": "otro\n",
        "reportes/suelto.md": REPORTE,
    }
    m = layout.plan_migration(files)
    assert m.moves == {} and m.conflicts == ("bitacoras/2026.md",)


def test_migrar_mueve_vuelve_a_sellar_y_quita_bitacoras(tmp_path: Path) -> None:
    (tmp_path / "bitacoras").mkdir()
    old = tmp_path / "bitacoras" / "2026.md"
    archivo.escribir(old, archive.new_year(2026))
    assert layout.lint_layout(tmp_path)
    layout.migrate_vault(tmp_path)
    new = tmp_path / archive.year_path(date(2026, 1, 1))
    assert archivo.sello_valido(new.read_text(encoding="utf-8"))
    assert not (tmp_path / "bitacoras").exists()
    assert layout.lint_layout(tmp_path) == []
