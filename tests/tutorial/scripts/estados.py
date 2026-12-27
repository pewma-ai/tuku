"""The vault of Andrea at the start of each chapter, built with `tuku` and no model.

`construir(n, dest)` installs a vault and runs every command of the days before chapter `n`.
The chapters show excerpts of these vaults, and `test_estados.py` compares them.

    uv run python tests/tutorial/scripts/estados.py 5 playground/estado-05
"""

from __future__ import annotations

import contextlib
import io
import os
import re
import sys
from datetime import datetime
from pathlib import Path

from tuku import cli
from tuku.init import init

RAIZ_REPO = Path(__file__).resolve().parents[3]

#: When each chapter begins, in the story of Andrea.
INICIO = {
    1: "2026-08-17 08:30",
    2: "2026-08-17 10:10",
    3: "2026-08-17 16:00",
    4: "2026-08-18 08:30",
    5: "2026-08-19 09:00",
    6: "2026-08-21 09:00",
    7: "2026-09-04 09:00",
    8: "2026-09-07 08:30",
}

_AUTOR = """\
## El autor

Soy Andrea Bustos. Vendo material escolar a colegios y trabajo sola.

Háblame de tú y avísame cuando algo venza o se me esté olvidando.

## Capacidad y restricciones

Trabajo de lunes a viernes. El fin de semana descanso.

"""

_CADENCIAS = """\
---
type: Cadences
scope: personal
description: "Lo que vuelve en personal."
---

## Arriendo de la bodega

**Cuándo:** el día 10 de cada mes
**Emite:** pendiente con fecha
**Texto:** pagar el arriendo de la bodega
"""

_COTIZACION = "enviar la cotización a Colegio Los Robles"
_REUNION = "asistir a la reunión de apoderados de Emilia"
_IVA = "pagar el IVA"


def _registro(cuerpo: str, ambito: str = "personal") -> list[str]:
    return ["entry", "create", "--body", cuerpo, "--scope", ambito]


def _tarea(periodo: str, dia: str) -> str:
    return (
        f"| abierta | {dia} 06:00 | conserje | 0 | | iniciar {periodo} (período: {periodo}) |\n"
    )


#: What happens during each chapter and until the next one: `(when, command)`. A command that
#: starts with `+` or `libro` is a file that the agent writes by hand.
PASOS: dict[int, list[tuple[str, list[str]]]] = {
    1: [
        ("2026-08-17 08:35", ["libro"]),
        ("2026-08-17 08:40", _registro("Partí revisando el stock de la bodega.")),
        ("2026-08-17 08:40", _registro("**Señal:** estoy baja en cuadernos universitarios.")),
    ],
    2: [
        (
            "2026-08-17 10:20",
            _registro(
                "Me llamó don Rodolfo, del Colegio Los Robles: quiere cotización de cuadernos "
                "y resmas para el segundo semestre."
            ),
        ),
        ("2026-08-17 10:22", ["todo", "open", "--body", _COTIZACION, "--due", "2026-08-18"]),
        ("2026-08-17 10:30", ["todo", "open", "--body", _REUNION, "--due", "2026-08-20 19:00"]),
    ],
    3: [
        ("2026-08-17 16:10", ["todo", "update", _REUNION, "--due", "2026-08-20 18:30"]),
    ],
    4: [
        (
            "2026-08-18 09:10",
            ["todo", "close", _COTIZACION, "--reason", "se la mandé por correo"],
        ),
        (
            "2026-08-18 17:40",
            _registro("Le mandé las facturas del mes a la Ximena, mi contadora."),
        ),
        ("2026-08-18 17:40", ["todo", "open", "--body", _IVA, "--due", "2026-08-20"]),
        (
            "2026-08-18 17:45",
            [
                *_registro("El Vicente amaneció con fiebre y lo fui a buscar al colegio."),
                "--at",
                "2026-08-18 11:00",
            ],
        ),
    ],
    5: [
        ("2026-08-19 09:10", ["scope", "create", "colegio-los-robles", "--keyword", "rodolfo"]),
        (
            "2026-08-19 09:12",
            [
                *("entry", "move", "2026-08-17", "--match", "don Rodolfo"),
                *("--scope", "colegio-los-robles"),
            ],
        ),
        (
            "2026-08-19 09:13",
            [
                *("entry", "move", "2026-08-18", "--match", "cotización"),
                *("--scope", "colegio-los-robles"),
            ],
        ),
        (
            "2026-08-19 09:20",
            _registro("Don Rodolfo pide la entrega en dos tandas.", "colegio-los-robles"),
        ),
        ("2026-08-20 09:30", ["todo", "close", _IVA]),
        ("2026-08-20 20:15", ["todo", "close", _REUNION]),
    ],
    6: [
        (
            "2026-08-21 09:10",
            [
                *("note", "create", "Rodolfo Cifuentes", "--alias", "don Rodolfo"),
                *("--scope", "colegio-los-robles"),
                *("--why", "para saber con quién tratar las compras del colegio"),
                "--body",
                "Rodolfo Cifuentes administra el Colegio Los Robles y decide las compras. "
                "Le importa más el plazo de entrega que el precio.",
            ],
        ),
        ("2026-08-25 11:00", _registro("Entregué la primera tanda.", "colegio-los-robles")),
        (
            "2026-08-31 06:10",
            ["+tuku/agents/TAREAS.md", _tarea("semana laboral", "2026-08-31")],
        ),
        ("2026-08-31 06:10", ["+tuku/agents/TAREAS.md", _tarea("fin de semana", "2026-09-05")]),
        ("2026-08-31 06:15", ["agents", "day"]),
        ("2026-09-02 15:20", _registro("Entregué la segunda tanda.", "colegio-los-robles")),
        (
            "2026-09-03 10:00",
            [
                *("todo", "open", "--body", "cobrar la factura a Colegio Los Robles"),
                *("--due", "2026-09-11", "--scope", "colegio-los-robles"),
            ],
        ),
    ],
    7: [
        ("2026-09-04 09:10", ["+ambitos/personal/CADENCIAS.md", _CADENCIAS]),
        ("2026-09-04 09:15", ["agents", "cadences"]),
        (
            "2026-09-05 06:10",
            ["+tuku/agents/TAREAS.md", _tarea("semana laboral", "2026-09-07")],
        ),
        ("2026-09-05 06:15", ["agents", "day"]),
        ("2026-09-07 06:10", ["+tuku/agents/TAREAS.md", _tarea("fin de semana", "2026-09-12")]),
        ("2026-09-07 06:15", ["agents", "day"]),
    ],
}


def _paso(vault: Path, cuando: str, orden: list[str]) -> None:
    if orden == ["libro"]:
        libro = vault / "LIBRO-DE-ESTILO.md"
        texto = libro.read_text("utf-8")
        nuevo, n = re.subn(
            r"^## El autor\n.*?(?=^## AHORA$)", lambda _: _AUTOR, texto, flags=re.M | re.S
        )
        if n != 1:
            raise RuntimeError("el libro de la plantilla cambió: ajusta `estados._paso`")
        libro.write_text(nuevo, encoding="utf-8")
        return
    if orden[0].startswith("+"):
        ruta = vault / orden[0][1:]
        previo = ruta.read_text("utf-8") if ruta.is_file() else ""
        ruta.write_text(previo + orden[1], encoding="utf-8")
        return
    salida = io.StringIO()
    anterior = os.environ.get("TUKU_NOW")
    os.environ["TUKU_NOW"] = cuando
    try:
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
            codigo = cli.main([*orden, "--vault", str(vault)])
    finally:
        if anterior is None:
            del os.environ["TUKU_NOW"]
        else:
            os.environ["TUKU_NOW"] = anterior
    if codigo:
        raise RuntimeError(f"tuku {' '.join(orden)} salió {codigo}: {salida.getvalue()}")


def construir(capitulo: int, destino: Path) -> Path:
    """The vault in which chapter `capitulo` begins, in `destino` (empty or missing)."""
    init(destino, home=RAIZ_REPO, now=datetime.fromisoformat(INICIO[1]))
    for n in range(1, capitulo):
        for cuando, orden in PASOS[n]:
            _paso(destino, cuando, orden)
    return destino


if __name__ == "__main__":
    print(construir(int(sys.argv[1]), Path(sys.argv[2])))
