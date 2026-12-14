"""`DEVEL.md`: lo que nombra existe (archivos, enlaces y comandos)."""

from __future__ import annotations

import re
from pathlib import Path

from tuku import cli as tuku_cli
from tuku.doctor import inexistentes

RAIZ = Path(__file__).resolve().parents[2]
DEVEL = (RAIZ / "DEVEL.md").read_text(encoding="utf-8")


def test_lo_que_devel_nombra_existe() -> None:
    enlaces = re.findall(r"\]\(([^)#]+)[^)]*\)", DEVEL)
    comandos = set(re.findall(r"`(tuku [a-z]+(?: [a-z]+)?)`", DEVEL))
    cli = tuku_cli.comandos()
    # A link that leaves the repo (`../AGENTS.md`, `../work_sessions/`) points at the
    # MaC workspace, which another checkout or CI does not have.
    propios = [e for e in enlaces if "://" not in e and not e.startswith("../")]
    faltan = [e for e in propios if not (RAIZ / e).exists()]
    faltan += inexistentes(
        [c.removeprefix("tuku ") for c in sorted(comandos)], cli
    )
    assert any(f.startswith("| `PENDIENTES.md`") for f in DEVEL.splitlines())
    assert not faltan, faltan
