"""`tuku regenerate`: valida el canónico antes de escribir, y cada tema regenera lo suyo."""

from __future__ import annotations

from pathlib import Path

from conftest import AHORA
from tuku import init, regenerate
from tuku.cli import EXITO, main
from tuku.regenerate import TEMAS, regenerar

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
A_MANO = "- [personal](ambitos/personal/personal.md): (10:00) escrito a mano"
VISTA = Path("ambitos") / "RESUMEN-AMBITOS.md"
PAGINA = Path("ambitos") / "personal" / "personal.md"


def _desfasado(tmp_path: Path) -> Path:
    """Un vault donde cada derivado está atrasado respecto de su fuente."""
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    ahora = v / "AHORA.md"
    ahora.write_text(
        ahora.read_text(encoding="utf-8") + f"\n## Martes 11 de agosto\n{A_MANO}\n",
        encoding="utf-8",
    )
    (v / VISTA).unlink()
    return v


def test_los_temas_son_dos_y_sin_tabla_se_rechaza(tmp_path: Path) -> None:
    assert TEMAS == ("todo", "scope")
    (tmp_path / "PENDIENTES.md").write_text("sin tabla", encoding="utf-8")
    r = regenerar(tmp_path)
    assert not r.ok
    assert "PENDIENTES.md" in r.mensaje


def test_cada_tema_regenera_lo_suyo_y_deja_lo_demas(tmp_path: Path) -> None:
    v = _desfasado(tmp_path / "todo")
    regenerar(v, tema="todo")
    assert (v / VISTA).is_file()
    assert "escrito a mano" not in (v / PAGINA).read_text(encoding="utf-8")

    v = _desfasado(tmp_path / "scope")
    regenerar(v, tema="scope")
    assert "escrito a mano" in (v / PAGINA).read_text(encoding="utf-8")
    assert not (v / VISTA).exists()

    v = _desfasado(tmp_path / "todos")
    regenerar(v)
    assert (v / VISTA).is_file()
    assert "escrito a mano" in (v / PAGINA).read_text(encoding="utf-8")


def test_cada_tema_es_idempotente_y_el_cli_los_acepta(tmp_path: Path) -> None:
    v = _desfasado(tmp_path)
    for tema in TEMAS:
        regenerar(v, tema=tema)
        regenerar(v, tema=tema)
        assert "al día" in regenerar(v, tema=tema).mensaje
        assert main(["regenerate", tema, "--vault", str(v)], now=AHORA) == EXITO


def test_cada_canonico_rehace_solo_los_temas_que_dependen_de_el() -> None:
    assert regenerate.temas_afectados(["PENDIENTES.md"]) == ["todo"]
    assert regenerate.temas_afectados(["AHORA.md"]) == ["todo", "scope"]
    assert regenerate.temas_afectados(["bitacoras/bitacora-2026-08-03.md"]) == ["scope"]
    assert regenerate.temas_afectados(["ambitos/"]) == ["todo", "scope"]
    assert regenerate.temas_afectados(["notas/x.md", "LIBRO-DE-ESTILO.md"]) == []


def test_regenerate_todo_pone_la_ventana_y_la_segunda_corrida_no_cambia_nada(
    tmp_path: Path,
) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    tabla = v / "PENDIENTES.md"
    tabla.write_text(
        tabla.read_text(encoding="utf-8")
        + "| con fecha | 2026-08-14 | 2026-08-01 |  | pagar la patente |\n"
        + "| esta semana |  | 2026-08-12 |  | ordenar el escritorio |\n",
        encoding="utf-8",
    )
    assert main(["regenerate", "todo", "--vault", str(v)], now=AHORA) == EXITO

    texto = (v / "AHORA.md").read_text(encoding="utf-8")
    assert "> [!todo]+ Pendientes de los próximos 7 días" in texto
    assert "*(Ago/14)* pagar la patente" in texto
    assert "## Viernes 14 de agosto" not in texto, "un día sin registros no nace"

    antes = {p: p.read_bytes() for p in v.rglob("*.md")}
    assert main(["regenerate", "todo", "--vault", str(v)], now=AHORA) == EXITO
    assert {p: p.read_bytes() for p in v.rglob("*.md")} == antes


def test_resumen_ambitos_includes_status_and_focus_outside_callout(tmp_path: Path) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    assert main(["scope", "create", "tuku", "--vault", str(v)], now=AHORA) == EXITO
    assert main(["scope", "create", "paranal", "--vault", str(v)], now=AHORA) == EXITO
    assert main(["scope", "create", "ocio", "--vault", str(v)], now=AHORA) == EXITO

    tuku_page = v / "ambitos" / "tuku" / "tuku.md"
    tuku_page.write_text(
        tuku_page.read_text(encoding="utf-8").replace(
            "type: Scope\n",
            'type: Scope\nstatus: activo\nfocus: "cerrar v1"\n',
            1,
        ),
        encoding="utf-8",
    )

    paranal_page = v / "ambitos" / "paranal" / "paranal.md"
    paranal_page.write_text(
        paranal_page.read_text(encoding="utf-8").replace(
            "type: Scope\n",
            'type: Scope\nstatus: en curso\nx-tuku-rule: "priorizar turno"\n',
            1,
        ),
        encoding="utf-8",
    )

    ocio_page = v / "ambitos" / "ocio" / "ocio.md"
    ocio_page.write_text(
        ocio_page.read_text(encoding="utf-8").replace(
            "type: Scope\n",
            'type: Scope\nfocus: "leer más"\nx-tuku-rule: "sin pantallas de noche"\n',
            1,
        ),
        encoding="utf-8",
    )

    tabla = v / "PENDIENTES.md"
    tabla.write_text(
        tabla.read_text(encoding="utf-8")
        + "| con fecha | 2026-08-14 | 2026-08-01 "
        + "| [tuku](ambitos/tuku/tuku.md) | cerrar PR |\n",
        encoding="utf-8",
    )

    assert main(["regenerate", "todo", "--vault", str(v)], now=AHORA) == EXITO
    resumen = (v / VISTA).read_text(encoding="utf-8")

    assert "# Resumen de ámbitos" in resumen
    assert 'description: "Resumen por ámbito' in resumen

    # `tuku`: status + focus rendered under `## Tuku` and outside the `> [!todo]` block
    assert (
        "## Tuku\n\n"
        "- **Estado:** activo\n"
        "- **Foco:** cerrar v1\n\n"
        "> [!todo] Pendientes en **Tuku** ^tuku\n"
        "> - *(Ago/14)* cerrar PR"
    ) in resumen

    # `paranal`: no open todos, still included with status + x-tuku-rule as Foco
    assert (
        "## Paranal\n\n"
        "- **Estado:** en curso\n"
        "- **Foco:** priorizar turno\n\n"
        "> [!todo] Pendientes en **Paranal** ^paranal"
    ) in resumen

    # `ocio`: both focus and x-tuku-rule rendered separately
    assert (
        "## Ocio\n\n"
        "- **Foco:** leer más\n"
        "- **Regla:** sin pantallas de noche\n\n"
        "> [!todo] Pendientes en **Ocio** ^ocio"
    ) in resumen

    # `personal`: without status/focus/x-tuku-rule, no metadata lines or extra blank lines
    assert "## Personal\n\n> [!todo] Pendientes en **Personal** ^personal" in resumen

    # Idempotent on second run
    assert main(["regenerate", "todo", "--vault", str(v)], now=AHORA) == EXITO
    assert (v / VISTA).read_text(encoding="utf-8") == resumen
