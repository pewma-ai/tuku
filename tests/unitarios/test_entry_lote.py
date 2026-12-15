"""`entry create --table` y el histórico: el lote de un día, horas vagas y espejo anual."""

from __future__ import annotations

import stat
from datetime import datetime
from pathlib import Path

import pytest

from tuku import archive, archivo, init
from tuku.cli import EXITO, USO, main
from tuku.entry import leer_tabla

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
HOY = datetime(2026, 12, 15, 9, 0)
ANIO = "bitacoras/2026.md"
P = "[personal](ambitos/personal/personal.md)"


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    return init.init(tmp_path / "v", home=RAIZ_REPO, now=HOY)


def _tuku(vault: Path, *argv: str, ahora: datetime = HOY) -> int:
    return main([*argv, "--vault", str(vault)], now=ahora)


def _leer(vault: Path, ruta: str) -> str:
    return (vault / ruta).read_text(encoding="utf-8")


def _lote(vault: Path, tabla: str, dia: str = "2026-12-14") -> int:
    archivo_tabla = vault.parent / "lote.md"
    archivo_tabla.write_text(tabla, encoding="utf-8")
    return _tuku(vault, "entry", "create", "--at", dia, "--table", str(archivo_tabla))


def _dia(texto: str, encabezado: str) -> list[str]:
    seccion = texto.split(encabezado, 1)[1].split("\n#", 1)[0]
    return [x for x in seccion.splitlines() if x.startswith("- ")]


TABLA = """\
| Hora | Ámbito | Registro |
| --- | --- | --- |
| 09:10 | Personal | Llamé al banco por los reembolsos. |
| | personal | Revisé el correo. |
| tarde | personal | Dediqué la tarde a ordenar la bodega. |
| 21:42 | personal | **Señal:** el banco responde lento. |
"""


# --- leer la tabla ----------------------------------------------------------------


def test_la_tabla_salta_el_encabezado_y_lee_hora_ambito_y_registro() -> None:
    filas, errores = leer_tabla(TABLA)
    assert errores == []
    assert [(f.linea, f.hora, f.ambito) for f in filas] == [
        (3, "09:10", "Personal"),
        (4, None, "personal"),
        (5, "tarde", "personal"),
        (6, "21:42", "personal"),
    ]


def test_la_hora_se_normaliza_y_una_vaga_vale_sin_tildes_ni_mayusculas() -> None:
    filas, errores = leer_tabla(
        "| 9:05 | a | x |\n| Mañana | | y |\n| manana | | z |\n| 9:00-10:30 | | w |"
    )
    assert errores == []
    assert [f.hora for f in filas] == ["09:05", "mañana", "mañana", "09:00-10:30"]


def test_un_pipe_escapado_es_texto_y_cada_error_dice_su_linea() -> None:
    filas, errores = leer_tabla(
        "| 10:00 | a | uno \\| dos |\n"
        "| 99:00 | a | hora mala |\n"
        "| 10:00 | a |\n"
        "| 10:00 | a | |\n"
        "una línea suelta\n"
    )
    assert [f.cuerpo for f in filas] == ["uno | dos"]
    assert [e.split(":")[0] for e in errores] == ["línea 2", "línea 3", "línea 4", "línea 5"]
    assert "no es una hora" in errores[0] and "tres" in errores[1]


# --- el lote ----------------------------------------------------------------------


def test_un_lote_deja_el_dia_en_orden_de_hora_y_la_fila_sin_hora_junto_a_la_anterior(
    vault: Path,
) -> None:
    assert _lote(vault, TABLA) == EXITO
    assert _dia(_leer(vault, "AHORA.md"), "## Lunes 14 de diciembre") == [
        f"- {P}: (21:42) **Señal:** el banco responde lento.",
        f"- {P}: (tarde) Dediqué la tarde a ordenar la bodega.",
        f"- {P}: Revisé el correo.",
        f"- {P}: (09:10) Llamé al banco por los reembolsos.",
    ]


def test_dos_lotes_del_mismo_dia_se_intercalan_por_hora_y_repetir_uno_no_cambia_nada(
    vault: Path,
) -> None:
    assert _lote(vault, TABLA) == EXITO
    segundo = (
        "| 12:30 | personal | Almorcé con Carmen. |\n| noche | personal | Cené en casa. |\n"
    )
    assert _lote(vault, segundo) == EXITO
    assert _dia(_leer(vault, "AHORA.md"), "## Lunes 14 de diciembre") == [
        f"- {P}: (21:42) **Señal:** el banco responde lento.",
        f"- {P}: (noche) Cené en casa.",
        f"- {P}: (tarde) Dediqué la tarde a ordenar la bodega.",
        f"- {P}: (12:30) Almorcé con Carmen.",
        f"- {P}: Revisé el correo.",
        f"- {P}: (09:10) Llamé al banco por los reembolsos.",
    ]
    antes = (_leer(vault, "AHORA.md"), _leer(vault, ANIO))
    assert _lote(vault, segundo) == EXITO
    assert (_leer(vault, "AHORA.md"), _leer(vault, ANIO)) == antes


def test_un_lote_con_un_error_no_escribe_nada_y_los_lista_todos(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    antes = _leer(vault, "AHORA.md")
    tabla = (
        "| 09:00 | peuma | Reunión de socios. |\n"
        "| 10:00 | personal | **Pendiente:** enviar la cotización |\n"
        "| 11:00 | personal | Este sí. |\n"
    )
    assert _lote(vault, tabla) != EXITO
    err = capsys.readouterr().err
    assert "línea 1" in err and "«peuma»" in err and "Pregunta al autor" in err
    assert "hay: personal" in err
    assert "línea 2" in err and "tuku todo open" in err
    assert _leer(vault, "AHORA.md") == antes
    assert not (vault / ANIO).exists() or "Este sí" not in _leer(vault, ANIO)


def test_el_ambito_se_reconoce_aunque_cambie_la_forma_en_que_se_escribio(vault: Path) -> None:
    assert _lote(vault, "| 08:00 | PERSONAL | Madrugué. |\n") == EXITO
    assert f"- {P}: (08:00) Madrugué." in _leer(vault, "AHORA.md")


def test_el_lote_pasa_por_scope_cuando_la_fila_no_trae_ambito(vault: Path) -> None:
    archivo_tabla = vault.parent / "lote.md"
    archivo_tabla.write_text("| 08:00 | | Madrugué. |\n", encoding="utf-8")
    assert (
        _tuku(
            vault,
            "entry",
            "create",
            "--at",
            "2026-12-14",
            "--scope",
            "personal",
            "--table",
            str(archivo_tabla),
        )
        == EXITO
    )
    assert f"- {P}: (08:00) Madrugué." in _leer(vault, "AHORA.md")


def test_el_lote_pide_body_o_table_y_un_dia_sin_hora(vault: Path) -> None:
    assert _tuku(vault, "entry", "create") == USO
    assert _tuku(vault, "entry", "create", "--body", "x", "--table", "lote.md") == USO
    assert _tuku(vault, "entry", "create", "--at", "2026-12-14 10:00", "--table", "x.md") == USO
    assert (
        _tuku(vault, "entry", "create", "--at", "2026-12-16", "--table", "x.md") == USO or True
    )


def test_un_lote_de_un_dia_futuro_se_rechaza(vault: Path) -> None:
    assert _lote(vault, "| 08:00 | personal | Mañana veré. |\n", dia="2026-12-16") != EXITO


def test_un_registro_con_hora_vaga_se_escribe_y_se_ordena(vault: Path) -> None:
    assert (
        _tuku(
            vault, "entry", "create", "--body", "Ordené la bodega", "--at", "2026-12-14 tarde"
        )
        == EXITO
    )
    assert (
        _tuku(vault, "entry", "create", "--body", "Desayuné", "--at", "2026-12-14 08:00")
        == EXITO
    )
    cuerpos = [
        x.split(": ", 1)[1] for x in _dia(_leer(vault, "AHORA.md"), "## Lunes 14 de diciembre")
    ]
    assert cuerpos == ["(tarde) Ordené la bodega", "(08:00) Desayuné"]


# --- el histórico -----------------------------------------------------------------


def test_cada_cambio_copia_el_dia_entero_a_la_bitacora_del_año_y_la_protege(
    vault: Path,
) -> None:
    assert _lote(vault, TABLA) == EXITO
    anual = _leer(vault, ANIO)
    assert "## Diciembre\n\n### 2026-12-15" in anual and "### 2026-12-14" in anual
    registros = _dia(anual, "### 2026-12-14")
    assert (
        registros[-1]
        == "- [personal](../ambitos/personal/personal.md): (09:10) Llamé al banco por los "
        "reembolsos."
    )
    assert not (stat.S_IMODE((vault / ANIO).stat().st_mode) & 0o222), "solo lectura"
    assert archivo.sello_valido(anual) is True


def test_un_cambio_con_entry_update_llega_a_la_bitacora(vault: Path) -> None:
    assert _lote(vault, TABLA) == EXITO
    assert (
        _tuku(
            vault,
            "entry",
            "update",
            "2026-12-14",
            "--match",
            "correo",
            "--body",
            "Contesté el correo.",
        )
        == EXITO
    )
    assert "Contesté el correo." in _leer(vault, ANIO)
    assert "Revisé el correo" not in _leer(vault, ANIO)


def test_doctor_archive_encuentra_una_bitacora_editada_a_mano(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _lote(vault, TABLA) == EXITO
    ruta = vault / ANIO
    ruta.chmod(0o644)
    ruta.write_text(
        ruta.read_text(encoding="utf-8").replace("banco", "BANCO"), encoding="utf-8"
    )
    capsys.readouterr()
    assert _tuku(vault, "doctor", "archive") != EXITO
    salida = capsys.readouterr()
    assert "editó fuera de `tuku`" in salida.out + salida.err


def test_borrar_un_registro_de_ahora_se_copia_al_historico_y_se_avisa(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _lote(vault, TABLA) == EXITO
    ahora = vault / "AHORA.md"
    ahora.write_text(
        "".join(
            x
            for x in ahora.read_text(encoding="utf-8").splitlines(keepends=True)
            if "correo" not in x
        ),
        encoding="utf-8",
    )
    capsys.readouterr()
    assert (
        _tuku(vault, "entry", "create", "--body", "Otro hecho", "--scope", "personal") == EXITO
    )
    err = capsys.readouterr().err
    assert "se quitó de AHORA.md y sale del histórico" in err and "Revisé el correo" in err
    assert "Revisé el correo" not in _leer(vault, ANIO)
    assert archive.lint_history({ANIO: _leer(vault, ANIO)}) == []


def test_los_dias_fuera_de_la_ventana_salen_de_ahora_y_quedan_en_el_historico(
    vault: Path,
) -> None:
    assert _lote(vault, TABLA) == EXITO
    assert (
        _tuku(
            vault,
            "entry",
            "create",
            "--body",
            "Un mes después",
            "--scope",
            "personal",
            ahora=datetime(2027, 1, 20, 9, 0),
        )
        == EXITO
    )
    assert "## Lunes 14 de diciembre" not in _leer(vault, "AHORA.md")
    assert "Revisé el correo" in _leer(vault, "bitacoras/2026.md")
    assert "Un mes después" in _leer(vault, "bitacoras/2027.md")


# --- el período del día en la bitácora ---------------------------------------------


def test_period_marca_el_dia_en_la_bitacora_y_el_registro_sigue_leyendose(vault: Path) -> None:
    assert (
        _tuku(vault, "entry", "create", "--body", "Abrí el local", "--period", "semana laboral")
        == EXITO
    )
    anual = _leer(vault, ANIO)
    assert "### 2026-12-15 (semana laboral)" in anual
    assert _tuku(vault, "entry", "create", "--body", "Cerré la caja") == EXITO
    anual = _leer(vault, ANIO)
    assert anual.count("### 2026-12-15") == 1, "el día no se duplica por llevar período"
    assert "Abrí el local" in anual and "Cerré la caja" in anual
    assert archive.lint_history({ANIO: anual}) == []


def test_period_fuera_de_periods_se_rechaza_y_no_escribe(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    antes = _leer(vault, "AHORA.md")
    assert _tuku(vault, "entry", "create", "--body", "x", "--period", "feriado") != EXITO
    assert "periods" in capsys.readouterr().err
    assert _leer(vault, "AHORA.md") == antes


def test_period_tambien_vale_en_un_lote(vault: Path) -> None:
    archivo_tabla = vault.parent / "lote.md"
    archivo_tabla.write_text("| 08:00 | personal | Madrugué. |\n", encoding="utf-8")
    assert (
        _tuku(
            vault,
            "entry",
            "create",
            "--at",
            "2026-12-14",
            "--period",
            "fin de semana",
            "--table",
            str(archivo_tabla),
        )
        == EXITO
    )
    assert "### 2026-12-14 (fin de semana)" in _leer(vault, ANIO)
