"""Los chequeos de `simular.py`, sin modelo."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import simular


def test_a_folder_without_install_fails_the_checks(tmp_path: Path) -> None:
    results = simular.check(tmp_path)

    assert ("ERROR", "el vault quedó instalado") in results
    assert ("ERROR", "primera nota sin el tema vetado") in results


def test_the_published_message_is_the_one_in_the_install_page() -> None:
    assert simular.first_message(published=True).startswith("Corre «curl")
