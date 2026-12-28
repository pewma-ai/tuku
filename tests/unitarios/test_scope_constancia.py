"""Tests unitarios de la constancia que deja `tuku scope create` en la bitácora."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from conftest import AHORA
from tuku import init, scope
from tuku.cli import EXITO, main

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent


def test_la_constancia_lleva_la_ruta_del_ambito_y_dice_donde_quedo() -> None:
    assert scope.registro_de_constancia("depto-centro", hour="18:45") == (
        "- [depto-centro](ambitos/depto-centro/depto-centro.md): (18:45) "
        "**Decisión:** abrí el ámbito"
    )
    rutas = {"pewma": "ambitos/trabajo/pewma/pewma.md"}
    assert scope.registro_de_constancia("pewma", hour="09:00", rutas=rutas) == (
        "- [pewma](ambitos/trabajo/pewma/pewma.md): (09:00) **Decisión:** abrí el ámbito"
    )
    # los lectores la reconocen por el cuerpo fijo, sin depender de la hora
    assert scope.CONSTANCIA in scope.registro_de_constancia("x", hour="")

    rutas = {"bodega": "ambitos/negocio/bodega/bodega.md"}
    enlace = "[negocio](ambitos/negocio/negocio.md)"
    assert scope.registro_de_constancia("bodega", hour="07:48", rutas=rutas, bajo=enlace) == (
        "- [bodega](ambitos/negocio/bodega/bodega.md): (07:48) "
        f"**Decisión:** abrí el ámbito bajo {enlace}"
    )
    assert scope.registro_de_constancia("x", hour="07:48", bajo="clientes").endswith(
        "abrí el ámbito bajo clientes"
    )


def test_scope_crear_writes_authorship_only_when_today_is_given(tmp_path: Path) -> None:
    d_sin_fecha = scope.crear(tmp_path / "v1", "casa", today=None, regenerar=False)
    sin_fecha = (d_sin_fecha / "casa.md").read_text(encoding="utf-8")
    assert "generated:" not in sin_fecha and "x-tuku-authors:" not in sin_fecha

    d_tuku = scope.crear(tmp_path / "v2", "casa", today=date(2026, 8, 11), regenerar=False)
    con_tuku = (d_tuku / "casa.md").read_text(encoding="utf-8")
    assert 'generated: { by: "tuku", at: 2026-08-11 }\n' in con_tuku
    assert "x-tuku-authors:" not in con_tuku

    d_agente = scope.crear(
        tmp_path / "v3", "casa", today=date(2026, 8, 11), agent="conserje", regenerar=False
    )
    con_agente = (d_agente / "casa.md").read_text(encoding="utf-8")
    assert 'generated: { by: "agent:conserje", at: 2026-08-11 }\n' in con_agente
    assert 'x-tuku-authors: ["agent:conserje"]\n' in con_agente


def test_cli_scope_create_agent_flag_and_idempotency(tmp_path: Path) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    hoy = AHORA.date().isoformat()
    assert main(["scope", "create", "casa", "--vault", str(v)], now=AHORA) == EXITO
    casa = (v / "ambitos" / "casa" / "casa.md").read_text(encoding="utf-8")
    assert f'generated: {{ by: "tuku", at: {hoy} }}\n' in casa
    assert "x-tuku-authors:" not in casa

    assert (
        main(
            ["scope", "create", "taller", "--agent", "escribiente", "--vault", str(v)],
            now=AHORA,
        )
        == EXITO
    )
    taller_path = v / "ambitos" / "taller" / "taller.md"
    taller = taller_path.read_text(encoding="utf-8")
    assert f'generated: {{ by: "agent:escribiente", at: {hoy} }}\n' in taller
    assert 'x-tuku-authors: ["agent:escribiente"]\n' in taller

    assert (
        main(
            ["scope", "create", "taller", "--agent", "estratega", "--vault", str(v)],
            now=AHORA,
        )
        == EXITO
    )
    assert taller_path.read_text(encoding="utf-8") == taller
    assert main(["doctor", "frontmatter", "--vault", str(v)], now=AHORA) == EXITO


def test_scope_create_without_record_leaves_ahora_as_it_was(tmp_path: Path) -> None:
    now = datetime(2026, 8, 10, 7, 50)
    vault = init.init(tmp_path / "v", now=now)
    before = (vault / "AHORA.md").read_text("utf-8")

    r = scope.crear_con_constancia(vault, "unity", record=False, now=now)

    assert r.ok
    assert (vault / "ambitos" / "unity" / "unity.md").is_file()
    assert (vault / "AHORA.md").read_text("utf-8") == before
