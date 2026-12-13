"""mypy de `src/` y de los tests habilitados.

Los tests pausados (`HABILITADOS` en `conftest.py`) pueden nombrar código que ya
no existe: no se revisan hasta que se habiliten. Uso: `uv run python tests/tipos.py`.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from mypy import api

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

from conftest import HABILITADOS  # noqa: E402

archivos = [
    str(TESTS / "conftest.py"),
    str(Path(__file__)),
    *sorted(str(p) for p in TESTS.rglob("test_*.py") if p.name in HABILITADOS),
]
# conftest.py imports the tutorial's scripts from their folder, as pytest does.
os.environ["MYPYPATH"] = str(TESTS / "tutorial" / "scripts")
salida, error, codigo = api.run(["src", *archivos])
print(salida, end="")
print(error, end="", file=sys.stderr)
sys.exit(codigo)
