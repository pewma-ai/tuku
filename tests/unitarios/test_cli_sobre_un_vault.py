"""`main` sobre un vault: un rechazo no deja nada a medias; un renombre, nada colgando."""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import bytes_snapshot, cli, read
from tuku import scope
from tuku.cli import EXITO, RECHAZO

HOY = "2026-08-11"


def test_un_rechazo_no_deja_nada_a_medias(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    casos: list[tuple[tuple[str, ...], str]] = [
        (
            (
                "entry",
                "create",
                "--at",
                f"{HOY} 09:00",
                "--scope",
                "depto centro",
                "--body",
                "x",
            ),
            "tuku scope create depto-centro",
        ),
        (
            ("entry", "create", "--body", "x", "--at", "2026-08-13 09:00"),
            "todo open --due 2026-08-13",
        ),
        (("scope", "create", "depto-centro", "--at", "2026-09-01 10:00"), "todavía no llega"),
        (("note", "create", "una nota sin cuerpo", "--body", ""), "falta el cuerpo"),
        (
            ("note", "create", "otra nota", "--body", "da igual", "--at", "2026-09-01"),
            "todavía no llega",
        ),
        *(
            (("note", "create", t, "--body", "x", "--at", f"{HOY} 10:00"), "")
            for t in ("", "  ", "¿?")
        ),
    ]
    for argv, dice in casos:
        antes = bytes_snapshot(vault)
        assert cli(vault, *argv) == RECHAZO, argv
        salida = capsys.readouterr()
        assert dice in salida.err + salida.out, argv
        assert "Traceback" not in salida.err + salida.out
        assert bytes_snapshot(vault) == antes, argv

    (vault / "PENDIENTES.md").write_text("---\ntype: Pending\n---\n", encoding="utf-8")
    assert cli(vault, "scope", "create", "depto-centro", "--at", f"{HOY} 18:45") == RECHAZO
    assert "tabla" in capsys.readouterr().err
    assert not (vault / "ambitos" / "depto-centro").exists()


def test_el_nombre_de_un_ambito_va_en_kebab_case_y_no_distingue_mayusculas(vault: Path) -> None:
    assert scope.normalizar("depto centro") == "depto-centro"
    assert scope.normalizar("  depto   centro ") == "depto-centro"
    assert scope.normalizar("[[depto centro]]") == "depto-centro"
    assert scope.normalizar("personal") == "personal"
    assert scope.normalizar("depto-centro") == "depto-centro"
    assert scope.normalizar("") == scope.normalizar("   ") == ""

    antes = sorted(p.name for p in (vault / "ambitos").iterdir())
    assert cli(vault, "scope", "create", "PERSONAL", "--at", f"{HOY} 10:00") == EXITO
    assert sorted(p.name for p in (vault / "ambitos").iterdir()) == antes

    assert cli(vault, "scope", "create", "Depto  Centro", "--at", f"{HOY} 18:45") == EXITO
    assert (vault / "ambitos" / "depto-centro" / "depto-centro.md").is_file()
    assert not (vault / "ambitos" / "depto centro").exists()

    assert cli(vault, "scope", "create", "Ñandú Rojo", "--at", f"{HOY} 10:00") == EXITO
    for cuerpo, hora, nombre in (("uno", "11:00", "ñandú rojo"), ("dos", "12:00", "PERSONAL")):
        argv = ("entry", "create", "--scope", nombre, "--body", cuerpo, "--at", f"{HOY} {hora}")
        assert cli(vault, *argv) == EXITO
    ahora = read(vault, "AHORA.md")
    assert "[ñandú-rojo](ambitos/ñandú-rojo/ñandú-rojo.md): (11:00) uno" in ahora
    assert "[personal](ambitos/personal/personal.md): (12:00) dos" in ahora


def test_scope_rename_arrastra_carpeta_links_y_ancla(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    crear = ("scope", "create", "depto-centro", "--at", f"{HOY} 18:45")
    assert cli(vault, *crear, "--keyword", "gastos", "--keyword", "SII") == EXITO
    argv = ("todo", "open", "--at", f"{HOY} 19:00", "--scope", "depto-centro")
    assert cli(vault, *argv, "--body", "pagar los gastos comunes") == EXITO
    assert cli(vault, "scope", "rename", "depto-centro", "depto-playa") == EXITO

    ambitos = vault / "ambitos"
    assert not (ambitos / "depto-centro").exists()
    assert (ambitos / "depto-playa" / "depto-playa.md").is_file()
    colgando = [
        str(p.relative_to(vault))
        for p in vault.rglob("*.md")
        if "ambitos/depto-centro/" in (t := p.read_text(encoding="utf-8"))
        or "[depto-centro](" in t
        or "^depto-centro" in t
    ]
    assert colgando == []
    assert "#^depto-playa" in read(vault, "ambitos", "depto-playa", "depto-playa.md")
    assert scope.keywords(read(vault, "ambitos", "depto-playa", "depto-playa.md")) == [
        "gastos",
        "sii",
    ]
    assert "^depto-playa" in read(vault, "ambitos", "RESUMEN-AMBITOS.md")
    capsys.readouterr()
    assert cli(vault, "doctor", "scope") == EXITO
    assert "sin hallazgos" in capsys.readouterr().out

    # un nombre ocupado, también escrito en mayúsculas, no mueve nada
    assert cli(vault, "scope", "create", "casa", "--at", f"{HOY} 10:00") == EXITO
    antes = bytes_snapshot(vault)
    for destino in ("personal", "CASA"):
        assert cli(vault, "scope", "rename", "depto-playa", destino) == RECHAZO, destino
        assert "ya existe" in capsys.readouterr().err
        assert bytes_snapshot(vault) == antes

    # y el nombre nuevo se escribe en kebab-case
    assert cli(vault, "scope", "rename", "casa", "Casa Playa") == EXITO
    assert "casa-playa.md" in [p.name for p in (ambitos / "casa-playa").iterdir()]


def test_batch_mode_skips_ahora_and_views_and_is_idempotent(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ahora_antes = (vault / "AHORA.md").read_bytes()
    vista_antes = (vault / "ambitos" / "RESUMEN-AMBITOS.md").read_bytes()

    # scope create --batch
    scope_cmd = ("scope", "create", "proyecto-x", "--keyword", "alpha", "--batch")
    assert cli(vault, *scope_cmd) == EXITO
    assert (vault / "ambitos" / "proyecto-x" / "proyecto-x.md").is_file()
    assert (vault / "AHORA.md").read_bytes() == ahora_antes
    assert (vault / "ambitos" / "RESUMEN-AMBITOS.md").read_bytes() == vista_antes
    foto = bytes_snapshot(vault)
    assert cli(vault, *scope_cmd) == EXITO
    assert bytes_snapshot(vault) == foto

    # todo open --batch
    todo_cmd = (
        "todo",
        "open",
        "--scope",
        "proyecto-x",
        "--body",
        "preparar el plan de migración",
        "--batch",
    )
    assert cli(vault, *todo_cmd) == EXITO
    assert "preparar el plan de migración" in read(vault, "PENDIENTES.md")
    assert (vault / "AHORA.md").read_bytes() == ahora_antes
    assert (vault / "ambitos" / "RESUMEN-AMBITOS.md").read_bytes() == vista_antes
    foto = bytes_snapshot(vault)
    assert cli(vault, *todo_cmd) == EXITO
    assert bytes_snapshot(vault) == foto

    # note create --batch
    note_cmd = (
        "note",
        "create",
        "Notas de migración",
        "--scope",
        "proyecto-x",
        "--body",
        "Contenido importado en lote.",
        "--batch",
    )
    assert cli(vault, *note_cmd) == EXITO
    assert (vault / "notas" / "notas-de-migracion.md").is_file()
    assert (vault / "AHORA.md").read_bytes() == ahora_antes
    assert (vault / "ambitos" / "RESUMEN-AMBITOS.md").read_bytes() == vista_antes
    foto = bytes_snapshot(vault)
    assert cli(vault, *note_cmd) == EXITO
    assert bytes_snapshot(vault) == foto

    # Después de regenerar, doctor todo pasa limpio aunque el pendiente no esté en AHORA.md
    assert cli(vault, "regenerate") == EXITO
    capsys.readouterr()
    assert cli(vault, "doctor", "todo") == EXITO
    assert "sin hallazgos" in capsys.readouterr().out
