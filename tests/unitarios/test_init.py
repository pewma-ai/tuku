"""Sembrar un vault: el destino prohibido y el primer registro que siembra."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from tuku.init import DestinoProhibido, init

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    h = tmp_path / "usuarios" / "ana"
    h.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(h))
    monkeypatch.setenv("USERPROFILE", str(h))  # Windows
    return h


def test_el_destino_nunca_es_el_home_ni_un_ancestro_ni_la_raiz(
    home: Path, tmp_path: Path
) -> None:
    (home / "documento.txt").write_text("importa", encoding="utf-8")
    enlace = tmp_path / "atajo"
    enlace.symlink_to(home, target_is_directory=True)

    for destino, force in [
        (home, False),
        (home, True),
        (home.parent, True),
        (Path(home.anchor), True),
        (enlace, True),
    ]:
        with pytest.raises(DestinoProhibido):
            init(destino, force=force)
    assert (home / "documento.txt").is_file()


def test_init_siembra_instale_tuku_en_ahora_y_deja_log_estatico(tmp_path: Path) -> None:
    vault = init(tmp_path / "v", home=RAIZ_REPO, now=datetime(2026, 8, 10, 7, 50))

    ahora = (vault / "AHORA.md").read_text(encoding="utf-8")
    assert "## Lunes 10 de agosto\n" in ahora
    assert "- [personal](ambitos/personal/personal.md): (07:50) Instalé Tuku." in ahora
    assert "## 2026-08-10" not in (vault / "log.md").read_text(encoding="utf-8")
    assert not (vault / "reglas").exists()
