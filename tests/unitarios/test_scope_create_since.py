"""`scope create --since`: los registros de otros ámbitos que ya nombran al ámbito nuevo."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from conftest import AHORA, seed
from tuku import entry, scope
from tuku.cli import EXITO, main


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = seed(tmp_path, None)
    entry.add_al_vault(
        v,
        body="entregué 40 cuadernos al Colegio Los Robles",
        scope="personal",
        hour="09:10",
        now=AHORA,
    )
    entry.add_al_vault(v, body="comí con la Paula", scope="personal", hour="13:00", now=AHORA)
    return v


def test_lista_por_nombre_o_keyword_quienes_nombran_al_ambito_y_admite_since(
    vault: Path,
) -> None:
    r = scope.crear_con_constancia(vault, "colegio-los-robles", now=AHORA)
    assert r.ok
    hoy = AHORA.date().isoformat()
    assert f"- {hoy} 09:10 (personal): entregué 40 cuadernos al Colegio Los Robles" in r.mensaje
    assert "comí con la Paula" not in r.mensaje
    assert "--scope colegio-los-robles" in r.mensaje

    antes = (vault / "AHORA.md").read_bytes()
    r = scope.crear_con_constancia(vault, "colegio-los-robles", now=AHORA)
    assert "ya existe" in r.mensaje and "entregué 40 cuadernos" in r.mensaje
    assert (vault / "AHORA.md").read_bytes() == antes

    # una keyword también nombra, y lo ya movido no se lista
    entry.add_al_vault(
        vault, body="llamó don Rodolfo", scope="personal", hour="15:00", now=AHORA
    )
    r = scope.crear_con_constancia(vault, "liceo", palabras=["don Rodolfo"], now=AHORA)
    assert "llamó don Rodolfo" in r.mensaje
    entry.mover_en_vault(vault, match="don Rodolfo", scope="liceo")
    again = scope.crear_con_constancia(vault, "liceo", now=AHORA)
    assert "llamó don Rodolfo" not in again.mensaje

    # `--since`
    ayer = (AHORA.date() - timedelta(days=1)).isoformat()
    assert (
        main(
            ["scope", "create", "jardin", "--since", ayer, "--vault", str(vault)],
            now=AHORA,
        )
        == EXITO
    )
    assert not scope.crear_con_constancia(vault, "otro", since="ayer", now=AHORA).ok
