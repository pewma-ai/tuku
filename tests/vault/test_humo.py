"""El código de `tuku/` responde."""

from __future__ import annotations

from tuku import cli


def test_el_cli_tiene_sus_comandos() -> None:
    assert {"doctor", "entry create", "todo open"} <= cli.comandos()
