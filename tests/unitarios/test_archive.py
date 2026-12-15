"""El histórico: cada día de `AHORA.md` se copia a la bitácora de su año."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from tuku import archive, init
from tuku.archivo import sellar
from tuku.cli import EXITO, main
from tuku.plan import Change

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
P = "[personal](ambitos/personal/personal.md)"
P_ARCHIVADO = "[personal](../ambitos/personal/personal.md)"

#: Dos semanas y un poco más: la del lunes 19 (completa), la del 26 (completa) y el lunes 2.
AHORA = f"""---
type: Logbook
status: draft
---
# Actividad diaria

> [!abstract] Foco
> Cerrar la cotización.

> [!todo] Pendientes de los próximos 7 días
> - pagar la patente

## Lunes 2 de noviembre

- 08:00 - {P} sigue en la ventana

## Domingo 1 de noviembre

> [!todo] Pendientes del día
> - 18:00 - {P} - llevar las llaves

- 20:00 - {P} cena con [Carmen](notas/carmen.md)
- 09:00 - paseo

## Lunes 26 de octubre

- 10:00 - {P} reunión

## Domingo 25 de octubre

- 11:00 - {P} cierre de la semana

## Lunes 19 de octubre

- 07:30 - arranque
"""
ANIO = "bitacoras/2026.md"


def _plan(
    texto: str, hoy: date, history: dict[str, str] | None = None, weeks: int = 2
) -> Change:
    return archive.plan_archive(texto, history or {}, today=hoy, weeks=weeks)


def _aplicar(plan: Change, ahora: str, history: dict[str, str]) -> tuple[str, dict[str, str]]:
    nuevo = dict(history)
    nuevo.update({k: v for k, v in plan.files.items() if k != "AHORA.md"})
    return plan.files.get("AHORA.md", ahora), nuevo


def _registros(texto: str) -> list[str]:
    return [x for x in texto.splitlines() if x.startswith("- ")]


def test_la_ventana_empieza_el_lunes_de_la_semana_anterior() -> None:
    lunes, domingo = date(2026, 11, 2), date(2026, 11, 8)
    assert archive.window_start(lunes) == archive.window_start(domingo) == date(2026, 10, 26)
    assert archive.window_start(date(2026, 11, 9)) == date(2026, 11, 2)
    assert (lunes - archive.window_start(lunes)).days + 1 == 8
    assert (domingo - archive.window_start(domingo)).days + 1 == 14
    assert archive.window_start(lunes, 1) == lunes
    assert archive.window_start(lunes, 3) == date(2026, 10, 19)
    assert archive.week_of(date(2026, 10, 25)) == (date(2026, 10, 19), date(2026, 10, 25))


def test_el_domingo_conserva_la_semana_anterior_y_el_lunes_siguiente_la_suelta() -> None:
    domingo = _plan(AHORA, date(2026, 11, 8))
    assert "## Lunes 26 de octubre" in domingo.files["AHORA.md"]
    assert "## Domingo 25 de octubre" not in domingo.files["AHORA.md"]
    assert "### 2026-10-26" in domingo.files[ANIO], "la ventana se espeja también"

    lunes = _plan(AHORA, date(2026, 11, 9))
    assert "## Lunes 26 de octubre" not in lunes.files["AHORA.md"]
    assert "### 2026-10-26" in lunes.files[ANIO]


def test_cada_dia_se_copia_a_la_bitacora_del_año_por_mes_con_los_links_recalculados() -> None:
    plan = _plan(AHORA, date(2026, 11, 4))
    ahora, bitacora = plan.files["AHORA.md"], plan.files[ANIO]

    assert bitacora == (
        "---\ntype: Logbook\nstatus: stable\nfrom: 2026-01-01\nto: 2026-12-31\n---\n"
        "# 2026\n\n"
        "## Noviembre\n\n"
        "### 2026-11-02\n\n"
        f"- 08:00 - {P_ARCHIVADO} sigue en la ventana\n\n"
        "### 2026-11-01\n\n"
        f"- 20:00 - {P_ARCHIVADO} cena con [Carmen](../notas/carmen.md)\n"
        "- 09:00 - paseo\n\n"
        "## Octubre\n\n"
        "### 2026-10-26\n\n"
        f"- 10:00 - {P_ARCHIVADO} reunión\n\n"
        "### 2026-10-25\n\n"
        f"- 11:00 - {P_ARCHIVADO} cierre de la semana\n\n"
        "### 2026-10-19\n\n"
        "- 07:30 - arranque\n"
    )
    assert "Foco" not in bitacora and "Pendientes" not in bitacora
    assert "## Lunes 2 de noviembre" in ahora and "Foco" in ahora
    assert "## Domingo 1 de noviembre" in ahora and "cena con" in ahora
    assert "## Domingo 25 de octubre" not in ahora and "from:" not in ahora
    assert plan.regenerate == ("AHORA.md", "bitacoras/")


def test_un_ahora_solo_con_dias_de_la_ventana_solo_copia() -> None:
    plan = _plan(AHORA.partition("## Domingo 25")[0], date(2026, 11, 2))
    assert set(plan.files) == {ANIO}
    assert "### 2026-10-26" in plan.files[ANIO]


def test_la_copia_de_un_dia_reemplaza_a_la_anterior_y_avisa_de_lo_que_se_perdio() -> None:
    existente = (
        "---\ntype: Logbook\nstatus: stable\nfrom: 2026-01-01\nto: 2026-12-31\n---\n"
        "# 2026\n\n"
        "## Octubre\n\n"
        "### 2026-10-25\n\n"
        f"- 18:00 - {P_ARCHIVADO} borrado a mano de AHORA.md\n"
        f"- 11:00 - {P_ARCHIVADO} cierre de la semana\n"
    )
    plan = _plan(AHORA, date(2026, 11, 4), {ANIO: existente})
    assert (
        _registros(plan.files[ANIO]).count(f"- 11:00 - {P_ARCHIVADO} cierre de la semana") == 1
    )
    assert "borrado a mano" not in plan.files[ANIO]
    assert any(
        "se quitó de AHORA.md" in w and "borrado a mano" in w and ANIO in w
        for w in plan.warnings
    ), plan.warnings


def test_un_cambio_a_mano_se_informa_como_cambio_y_no_como_borrado_y_alta() -> None:
    existente = (
        "---\ntype: Logbook\nstatus: stable\nfrom: 2026-01-01\nto: 2026-12-31\n---\n"
        "# 2026\n\n## Octubre\n\n### 2026-10-26\n\n"
        f"- 10:00 - {P_ARCHIVADO} reunion\n"
    )
    plan = _plan(AHORA, date(2026, 11, 4), {ANIO: existente})
    assert any("se cambió" in w and "reunion" in w and "reunión" in w for w in plan.warnings)
    assert not any("se quitó" in w and "10:00" in w for w in plan.warnings)


def test_un_mes_o_un_dia_nuevo_entra_en_su_lugar_del_mas_nuevo_al_mas_viejo() -> None:
    existente = archive.new_year(2026)
    for dia, cuerpo in ((date(2026, 3, 2), "marzo"), (date(2026, 10, 5), "octubre")):
        existente = archive.add_to_year(existente, dia, [f"- (09:00) {cuerpo}"])
    existente = archive.add_to_year(existente, date(2026, 3, 9), ["- (10:00) más tarde"])
    existente = archive.add_to_year(existente, date(2026, 6, 1), ["- (08:00) junio"])
    titulos = [x for x in existente.splitlines() if x.startswith("#") and x != "# 2026"]
    assert titulos == [
        "## Octubre",
        "### 2026-10-05",
        "## Junio",
        "### 2026-06-01",
        "## Marzo",
        "### 2026-03-09",
        "### 2026-03-02",
    ]


def test_las_horas_vagas_se_intercalan_con_las_horas_del_dia() -> None:
    texto = archive.add_to_year(
        archive.new_year(2026),
        date(2026, 10, 5),
        ["- (08:00) temprano", "- (noche) cenamos", "- (11:15) reunión"],
    )
    texto = archive.add_to_year(texto, date(2026, 10, 5), ["- (tarde) cerré el informe"])
    assert _registros(texto) == [
        "- (noche) cenamos",
        "- (tarde) cerré el informe",
        "- (11:15) reunión",
        "- (08:00) temprano",
    ]


def test_archivar_dos_veces_no_cambia_nada() -> None:
    plan = _plan(AHORA, date(2026, 11, 9))
    ahora, history = _aplicar(plan, AHORA, {})
    otra = _plan(ahora, date(2026, 11, 9), history)
    assert otra.files == {} and otra.message == ""


def test_un_dia_sin_registros_se_descarta_sin_crear_bitacora() -> None:
    vacio = "---\ntype: Logbook\n---\n# Actividad diaria\n\n## Lunes 19 de octubre\n\n"
    plan = _plan(vacio, date(2026, 11, 9))
    assert set(plan.files) == {"AHORA.md"} and "## Lunes 19" not in plan.files["AHORA.md"]


def test_un_ahora_sembrado_con_ciclos_pierde_cycle_from_y_to_al_escribir() -> None:
    viejo = (
        "---\ntype: Logbook\nstatus: draft\ncycle: semana\nfrom: 2026-01-05\nto: 2026-01-11\n"
        "---\n# Actividad diaria\n\n## Lunes 7 de diciembre\n\n- 08:00 - hoy\n"
    )
    plan = _plan(viejo, date(2026, 12, 7))
    assert plan.files["AHORA.md"].startswith("---\ntype: Logbook\nstatus: draft\n---\n")
    assert "- 08:00 - hoy" in plan.files["AHORA.md"] and "- 08:00 - hoy" in plan.files[ANIO]
    assert (
        _plan(plan.files["AHORA.md"], date(2026, 12, 7), {ANIO: plan.files[ANIO]}).files == {}
    )
    assert len(archive.lint_legacy(viejo, ciclo_user_md=True)) == 2
    assert archive.lint_legacy(plan.files["AHORA.md"], ciclo_user_md=False) == []


# --- sobre un vault ------------------------------------------------------------


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    return init.init(tmp_path / "v", home=RAIZ_REPO)


def _tuku(vault: Path, ahora: datetime, *argv: str) -> int:
    return main([*argv, "--vault", str(vault)], now=ahora)


def _foto(vault: Path) -> dict[str, bytes]:
    return {str(p.relative_to(vault)): p.read_bytes() for p in vault.rglob("*") if p.is_file()}


def _leer(vault: Path, ruta: str) -> str:
    return (vault / ruta).read_text(encoding="utf-8")


SEMANA_1 = datetime(2026, 10, 28, 10, 0)
LUNES_2 = datetime(2026, 11, 9, 8, 0)


def test_un_comando_que_escribe_archiva_primero_y_repetirlo_no_cambia_nada(vault: Path) -> None:
    cuerpo = ("entry", "create", "--scope", "personal", "--body")
    assert _tuku(vault, SEMANA_1, *cuerpo, "reunión del miércoles") == EXITO
    assert "reunión del miércoles" in _leer(vault, "AHORA.md")

    assert _tuku(vault, LUNES_2, *cuerpo, "reunión del lunes siguiente") == EXITO
    ahora = _leer(vault, "AHORA.md")
    assert "reunión del lunes siguiente" in ahora and "reunión del miércoles" not in ahora
    semana = _leer(vault, ANIO)
    assert (
        "- [personal](../ambitos/personal/personal.md): (10:00) reunión del miércoles" in semana
    )
    assert "status: stable" in semana
    pagina = _leer(vault, "ambitos/personal/personal.md")
    antes, reciente = pagina.rsplit("## Actividad reciente", 1)
    assert "- 28 - reunión del miércoles" in reciente, "sale de la bitácora"
    assert "reunión del lunes siguiente" in antes

    foto = _foto(vault)
    assert _tuku(vault, LUNES_2, "regenerate", "todo") == EXITO
    assert _foto(vault) == foto


ESCRIBEN: list[tuple[str, ...]] = [
    ("entry", "create", "--body", "hoy"),
    ("todo", "open", "--body", "pagar la patente"),
    ("todo", "close", "pagar la patente"),
    ("note", "create", "Una nota", "--body", "x"),
    ("note", "rename", "Una nota", "Otra nota"),
    ("scope", "create", "taller"),
    ("scope", "update", "casa", "--keyword", "hogar"),
    ("scope", "move", "casa", "--parent", "personal"),
    ("scope", "rename", "casa", "hogar"),
    ("regenerate", "scope"),
]


@pytest.mark.parametrize("argv", ESCRIBEN, ids=lambda a: " ".join(a[:2]))
def test_cada_comando_que_escribe_archiva_primero(vault: Path, argv: tuple[str, ...]) -> None:
    assert _tuku(vault, SEMANA_1, "scope", "create", "casa") == EXITO
    assert _tuku(vault, SEMANA_1, "note", "create", "Una nota", "--body", "x") == EXITO
    assert _tuku(vault, SEMANA_1, "entry", "create", "--body", "del miércoles") == EXITO
    assert "del miércoles" in _leer(vault, ANIO), "el histórico se copia al escribir"
    assert "del miércoles" in _leer(vault, "AHORA.md")

    _tuku(vault, LUNES_2, *argv)
    assert "del miércoles" in _leer(vault, ANIO)
    assert "del miércoles" not in _leer(vault, "AHORA.md")


def test_los_comandos_que_solo_leen_no_archivan(vault: Path) -> None:
    assert _tuku(vault, SEMANA_1, "entry", "create", "--body", "algo de la semana") == EXITO
    foto = _foto(vault)
    for argv in (("context",), ("context", "entry"), ("doctor",), ("doctor", "archive")):
        _tuku(vault, LUNES_2, *argv)
        assert _foto(vault) == foto, argv


def test_un_registro_antiguo_va_a_su_bitacora_y_entry_update_y_move_lo_encuentran(
    vault: Path,
) -> None:
    semana = ANIO
    assert _tuku(vault, LUNES_2, "scope", "create", "casa", "--at", "2026-10-22 10:00") == EXITO
    assert "abrí el ámbito" in _leer(vault, semana)
    assert "casa" not in _leer(vault, "AHORA.md").split("# Actividad diaria")[1]

    crear = ("entry", "create", "--scope", "personal", "--at", "2026-10-21 09:00")
    assert _tuku(vault, LUNES_2, *crear, "--body", "llamé a Rodolfo") == EXITO
    registro = "- [personal](../ambitos/personal/personal.md): (09:00) llamé a Rodolfo"
    assert registro in _leer(vault, semana)
    assert "Rodolfo" not in _leer(vault, "AHORA.md")
    assert "from: 2026-01-01\nto: 2026-12-31" in _leer(vault, semana)
    assert _leer(vault, semana).index("2026-10-22") < _leer(vault, semana).index("2026-10-21")

    foto = _foto(vault)
    assert _tuku(vault, LUNES_2, *crear, "--body", "llamé a Rodolfo") == EXITO
    assert _foto(vault) == foto, "repetir el registro antiguo no cambia nada"

    actualizar = ("entry", "update", "2026-10-21", "--match", "Rodolfo")
    assert _tuku(vault, LUNES_2, *actualizar, "--body", "llamé a don Rodolfo") == EXITO
    mover = ("entry", "move", "2026-10-21", "--match", "Rodolfo", "--scope", "casa")
    assert _tuku(vault, LUNES_2, *mover) == EXITO
    assert "- [casa](../ambitos/casa/casa.md): (09:00) llamé a don Rodolfo" in _leer(
        vault, semana
    )


def test_un_dia_futuro_se_rechaza_y_no_deja_nada(vault: Path) -> None:
    foto = _foto(vault)
    futuro = ("entry", "create", "--at", "2026-11-20 09:00", "--body", "x")
    assert _tuku(vault, LUNES_2, *futuro) != EXITO
    archivado = {k: v for k, v in _foto(vault).items() if k not in foto}
    assert archivado == {} or all(k.startswith("bitacoras/") for k in archivado)


def test_doctor_archive_avisa_de_los_dias_antiguos_sin_archivarlos(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _tuku(vault, SEMANA_1, "entry", "create", "--body", "del miércoles") == EXITO
    capsys.readouterr()
    assert _tuku(vault, LUNES_2, "doctor", "archive") == EXITO
    salida = capsys.readouterr()
    assert "aviso: el día 2026-10-28 es anterior a la ventana" in salida.out + salida.err
    assert "del miércoles" in _leer(vault, "AHORA.md")


def test_un_vault_sembrado_con_ciclos_funciona_y_doctor_avisa_sin_fallar(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ahora = vault / "AHORA.md"
    ahora.write_text(
        _leer(vault, "AHORA.md").replace(
            "status: draft\n",
            "status: draft\ncycle: semana\nfrom: 2026-10-26\nto: 2026-11-01\n",
        ),
        encoding="utf-8",
    )
    capsys.readouterr()
    assert _tuku(vault, SEMANA_1, "doctor", "archive") == EXITO
    salida = capsys.readouterr()
    assert "`cycle`, `from` o `to`" in salida.out + salida.err

    assert _tuku(vault, SEMANA_1, "entry", "create", "--body", "hoy") == EXITO
    assert "cycle:" not in _leer(vault, "AHORA.md") and "hoy" in _leer(vault, "AHORA.md")


def archive_sin_sello(texto: str) -> str:
    return "".join(x for x in texto.splitlines(keepends=True) if "x-tuku-checksum" not in x)


def test_doctor_avisa_de_dias_antiguos_y_falla_si_la_bitacora_no_dice_su_nombre() -> None:
    avisos = archive.lint_window(AHORA, today=date(2026, 11, 9), weeks=2)
    assert len(avisos) == 4 and "2026-11-01" in avisos[0] and "quita" in avisos[0]
    assert archive.lint_window(AHORA, today=date(2026, 11, 2), weeks=2)[0].count("2026-10-25")
    assert archive.lint_window(AHORA, today=date(2026, 10, 28), weeks=2) == []

    bien = {k: sellar(v) for k, v in _plan(AHORA, date(2026, 11, 9)).files.items()}
    assert archive.lint_history({k: v for k, v in bien.items() if k != "AHORA.md"}) == []
    mal = {ANIO: sellar(bien[ANIO].replace("to: 2026-12-31", "to: 2026-11-02"))}
    (hallazgo,) = archive.lint_history(mal)
    assert ANIO in hallazgo and "error" in hallazgo and "2026-11-02" in hallazgo
    sin_rango = {ANIO: sellar("---\ntype: Logbook\n---\n")}
    assert "no tiene `from` y `to`" in archive.lint_history(sin_rango)[0]
    editada = {ANIO: bien[ANIO].replace("paseo", "paseo largo")}
    (hallazgo,) = archive.lint_history(editada)
    assert "error" in hallazgo and "editó fuera de `tuku`" in hallazgo
    assert "sello" in archive.lint_history({ANIO: archive_sin_sello(bien[ANIO])})[0]
    assert (
        archive.lint_history({"bitacoras/bitacora-2026-10-12-2026-10-18-semana.md": "x"}) == []
    )
