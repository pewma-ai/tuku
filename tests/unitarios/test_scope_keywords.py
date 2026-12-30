"""Las keywords de un ámbito: `scope create` las pide y `scope update` las suma."""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import cli, read
from tuku import scope
from tuku.cli import EXITO, RECHAZO, main

HOY = "2026-08-11"


def _crear(vault: Path, nombre: str, *extra: str) -> int:
    return cli(vault, "scope", "create", nombre, "--at", f"{HOY} 18:45", *extra)


def _keywords(vault: Path, *ruta: str) -> list[str]:
    return scope.keywords(vault.joinpath("ambitos", *ruta).read_text(encoding="utf-8"))


def _ahora(vault: Path) -> str:
    return (vault / "AHORA.md").read_text(encoding="utf-8")


def test_las_keywords_se_piden_se_normalizan_y_la_repetida_avisa(
    vault: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert _crear(vault, "catalogo-marzo", "--keyword", "paula") == EXITO
    assert capsys.readouterr().err == ""
    assert _crear(vault, "escuela-los-maitenes") == EXITO
    capsys.readouterr()

    assert cli(vault, "scope", "update", "escuela-los-maitenes", "--keyword", "Paula") == EXITO
    err = capsys.readouterr().err
    assert "warning" in err and "'paula'" in err and "catalogo-marzo" in err
    assert _keywords(vault, "escuela-los-maitenes", "escuela-los-maitenes.md") == ["paula"]

    # doctor lo pregunta sin fallar
    from tuku import doctor

    r = doctor.revisar_vault(vault, tema="scope")
    assert r.ok, "una pregunta no hace fallar"
    assert "scope: pregunta:" in r.mensaje and "'paula'" in r.mensaje
    assert "1 pregunta(s)" in r.mensaje
    assert main(["doctor", "scope", "--vault", str(vault)]) == EXITO
    capsys.readouterr()

    assert _crear(vault, "liceo", "--keyword", "paula") == EXITO
    assert "catalogo-marzo y escuela-los-maitenes" in capsys.readouterr().err

    assert cli(vault, "scope", "update", "liceo", "--keyword", "paula") == EXITO
    assert capsys.readouterr().err == "", "lo que ya estaba no vuelve a avisar"

    assert _crear(vault, "bodega") == EXITO
    avisos = scope.avisos_de_keywords(vault, "papeleria", ["bodega"])
    assert len(avisos) == 1 and "bodega" in avisos[0], "el nombre de un ámbito también cuenta"
    assert scope.avisos_de_keywords(vault, "bodega", ["bodega"]) == ()

    capsys.readouterr()
    assert _crear(vault, "papeleria") == EXITO
    salida = capsys.readouterr().out
    assert "Pregunta al autor" in salida
    assert "indican que algo es de 'papeleria'" in salida, (
        "las keywords no son sinónimos del nombre"
    )
    assert "tuku scope update papeleria --keyword PALABRA" in salida
    assert _keywords(vault, "papeleria", "papeleria.md") == []

    assert _crear(vault, "papeleria") == EXITO
    assert "Pregunta al autor" not in capsys.readouterr().out, "ya existe"

    assert _crear(vault, "libreria", "--keyword", "resmas", "--keyword", "SII") == EXITO
    assert "Pregunta al autor" not in capsys.readouterr().out
    assert _keywords(vault, "libreria", "libreria.md") == ["resmas", "sii"]

    assert _crear(vault, "imprenta", "--keyword", "casa matriz") == EXITO
    pagina = vault / "ambitos" / "imprenta" / "imprenta.md"
    antes = pagina.read_bytes()
    assert cli(vault, "scope", "update", "imprenta", "--keyword", "Casa-Matriz") == EXITO
    assert pagina.read_bytes() == antes, "otra grafía de la misma keyword no escribe"

    assert (
        _crear(
            vault, "importadora", "--keyword", "Los Robles, resmas", "--keyword", "cuadernos"
        )
        == EXITO
    )
    assert _keywords(vault, "importadora", "importadora.md") == [
        "los-robles",
        "resmas",
        "cuadernos",
    ]
    assert (
        cli(vault, "scope", "update", "importadora", "--keyword", "Paula  Reyes,SII") == EXITO
    )
    assert _keywords(vault, "importadora", "importadora.md")[-2:] == ["paula-reyes", "sii"]

    assert _crear(vault, "casa-matriz", "--keyword", "Casa Matriz, sede") == EXITO
    assert _keywords(vault, "casa-matriz", "casa-matriz.md") == ["sede"]
    assert cli(vault, "scope", "update", "casa-matriz", "--keyword", "CASA-MATRIZ") == EXITO
    assert _keywords(vault, "casa-matriz", "casa-matriz.md") == ["sede"]


def test_una_keyword_no_modifica_ni_enlaza_lo_ya_escrito(vault: Path) -> None:
    """Las keywords sirven para elegir el ámbito de lo que el autor dice, no para enlazar."""
    assert _crear(vault, "papeleria") == EXITO
    assert (
        cli(
            vault, "entry", "create", "--at", f"{HOY} 19:00", "--scope", "personal",
            "--body", "revisé en el SII la compra de resmas",
        )
        == EXITO
    )  # fmt: skip
    antes = _ahora(vault)
    assert (
        cli(
            vault, "scope", "update", "papeleria", "--keyword", "sii,resmas", "--keyword", "IVA"
        )
        == EXITO
    )
    assert _keywords(vault, "papeleria", "papeleria.md") == ["sii", "resmas", "iva"]
    assert _ahora(vault) == antes, "una keyword no modifica ni enlaza el body"
    assert (
        cli(vault, "scope", "update", "papeleria", "--keyword", "SII", "--keyword", "iva")
        == EXITO
    )
    assert _keywords(vault, "papeleria", "papeleria.md") == ["sii", "resmas", "iva"]

    body = "hablé de arriendo con Viana en el depto centro"
    assert (
        cli(
            vault, "entry", "create", "--at", f"{HOY} 20:00", "--scope", "personal",
            "--body", body,
        )
        == EXITO
    )  # fmt: skip
    assert _crear(vault, "depto-centro", "--keyword", "arriendo", "--keyword", "viana") == EXITO
    assert f") {body}\n" in _ahora(vault), "el body queda como lo dijo el autor"
    assert "[depto centro]" not in _ahora(vault)

    assert (
        cli(
            vault, "todo", "open", "--at", f"{HOY} 21:00", "--scope", "personal",
            "--body", "pagar los gastos comunes del depto centro",
        )
        == EXITO
    )  # fmt: skip
    assert cli(vault, "scope", "update", "depto-centro", "--keyword", "gastos comunes") == EXITO
    assert "pagar los gastos comunes del depto centro" in _ahora(vault), (
        "el pendiente queda en la ventana de AHORA.md, no como registro"
    )
    assert cli(vault, "doctor", "todo") == EXITO
    assert cli(vault, "doctor") == EXITO


def test_scope_update_rechaza_keywords_y_foco_que_no_caben_o_no_existen(
    vault: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert _crear(vault, "papeleria") == EXITO
    capsys.readouterr()
    casos = [
        (("scope", "update", "nada", "--keyword", "x"), "no existe el ámbito"),
        (("scope", "update", "papeleria", "--keyword", "[a]"), "corchetes"),
        (("scope", "update", "papeleria", "--keyword", " , "), "nada que actualizar"),
        (("scope", "update", "papeleria"), "nada que actualizar"),
    ]
    for argv, dice in casos:
        assert cli(vault, *argv) == RECHAZO, argv
        assert dice in capsys.readouterr().err, argv
    assert _keywords(vault, "papeleria", "papeleria.md") == []

    assert cli(vault, "scope", "update", "papeleria", "--focus", "una " * 31) == RECHAZO
    assert cli(vault, "scope", "update", "papeleria", "--focus", "a\nb") == RECHAZO
    assert cli(vault, "scope", "update", "papeleria") == RECHAZO
    assert cli(vault, "scope", "update", "no-existe", "--focus", "x") == RECHAZO
    assert "(falta escribir el foco)" in read(vault, "ambitos", "papeleria", "papeleria.md")


def test_scope_update_fija_el_foco_sin_tocar_prioridades_de_ahora(vault: Path) -> None:
    """`--focus` escribe `x-tuku-focus` sin alterar `x-tuku-priorities` y refresca vistas."""
    assert _crear(vault, "papeleria", "--keyword", "resmas") == EXITO
    pagina = vault / "ambitos" / "papeleria" / "papeleria.md"
    ahora = vault / "AHORA.md"
    ahora.write_text(
        ahora.read_text(encoding="utf-8").replace(
            "type: Logbook\n", "type: Logbook\nperiod: turno\n", 1
        ),
        encoding="utf-8",
    )
    assert cli(vault, "scope", "update", "papeleria", "--focus", "cerrar el pedido") == EXITO
    assert 'x-tuku-focus: "cerrar el pedido"' in pagina.read_text(encoding="utf-8")
    assert 'keywords: ["resmas"]' in pagina.read_text(encoding="utf-8")
    assert "x-tuku-priorities" not in _ahora(vault)
    assert "x-tuku-focus-scopes" not in _ahora(vault)

    # Si el ámbito está en `x-tuku-priorities`, `--focus` refresca el callout en AHORA.md.
    ahora.write_text(
        ahora.read_text(encoding="utf-8").replace(
            "period: turno\n", 'period: turno\nx-tuku-priorities: ["papeleria"]\n', 1
        ),
        encoding="utf-8",
    )
    assert (
        cli(vault, "scope", "update", "papeleria", "--focus", "cerrar pedido de resmas")
        == EXITO
    )
    assert "Mis prioridades son:" in _ahora(vault) and "cerrar pedido de resmas" in _ahora(
        vault
    )

    antes = (pagina.read_text(encoding="utf-8"), _ahora(vault))
    assert (
        cli(vault, "scope", "update", "papeleria", "--focus", "cerrar pedido de resmas")
        == EXITO
    )
    assert (pagina.read_text(encoding="utf-8"), _ahora(vault)) == antes, (
        "segunda corrida: delta vacío"
    )

    assert cli(vault, "scope", "update", "papeleria", "--focus", "") == EXITO
    assert 'x-tuku-focus: "(falta escribir el foco)"' in pagina.read_text(encoding="utf-8")
    assert ": (falta escribir el foco)" in _ahora(vault)
    assert 'x-tuku-priorities: ["papeleria"]' in _ahora(vault), "no quita de prioridades"
    assert _keywords(vault, "papeleria", "papeleria.md") == ["resmas"], "las keywords quedan"


def test_una_pagina_sin_foco_lo_dice_en_su_frontmatter_y_nada_mas(vault: Path) -> None:
    """La frase va al crear y al regenerar; el foco escrito queda y las vistas no la repiten."""
    falta = 'x-tuku-focus: "(falta escribir el foco)"\n'
    assert _crear(vault, "papeleria", "--keyword", "resmas") == EXITO
    pagina = vault / "ambitos" / "papeleria" / "papeleria.md"
    nueva = pagina.read_text(encoding="utf-8")
    assert nueva.count(falta) == 1
    for antes in ("", "x-tuku-focus:\n", 'x-tuku-focus: ""\n'):
        pagina.write_text(nueva.replace(falta, antes), encoding="utf-8")
        assert cli(vault, "regenerate") == EXITO
        assert pagina.read_text(encoding="utf-8").count(falta) == 1, repr(antes)
    for escrito in ("x-tuku-focus: vender resmas\n", "x-tuku-focus:\n  vender resmas\n"):
        pagina.write_text(nueva.replace(falta, escrito), encoding="utf-8")
        assert cli(vault, "regenerate") == EXITO
        assert escrito in pagina.read_text(encoding="utf-8")
    pagina.write_text(nueva, encoding="utf-8")
    assert cli(vault, "regenerate") == EXITO
    for vista in ("index.md", "ambitos/RESUMEN-AMBITOS.md"):
        assert "falta escribir" not in (vault / vista).read_text(encoding="utf-8")
