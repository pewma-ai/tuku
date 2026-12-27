#!/usr/bin/env python3
"""Corre un tutorial con el agente, en pantalla, con todo lo que hace.

    uv run python tests/tutorial/scripts/test-tui.py tutorial          # los diez capítulos
    uv run python tests/tutorial/scripts/test-tui.py tutorial 3-6      # o 6, o 1,4,7
    uv run python tests/tutorial/scripts/test-tui.py tutorial 6 --listar
    uv run python tests/tutorial/scripts/test-tui.py tutorial-pyme 1-8

`tutorial` corre `docs/tutorial/` como prueba: las frases son los `> [!tip]` de cada
capítulo y cada `> [!check]` lo juzga Claude contra lo que cambió en el vault
(`--sin-juez` los deja para leer). Cada capítulo parte del vault del anterior,
archivado en `playground/010-NN-…/`, así que uno suelto exige haber corrido el previo.

`tutorial-pyme` hace lo mismo con `docs/tutorial-pyme/`: el capítulo 1 parte de su
`vault-inicial/` y la carpeta de cada capítulo en `playground/` es `011-NN-…`.

Responde el agente del arnés (`TUKU_AGENTE`; por defecto `claude`, Sonnet 5.6 en `low`).
Al terminar deja el vault y el `conversation-log.md` en `playground/`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import agente
import tui

import tutorial


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    p.add_argument("id", choices=("tutorial", "tutorial-pyme"), help="el tutorial a correr")
    p.add_argument(
        "capitulos", nargs="?", default="", help="con `tutorial`: 6, 3-6 o 1,4,7; sin él, todos"
    )
    p.add_argument(
        "--listar", action="store_true", help="con `tutorial`: solo mostrar los pasos"
    )
    p.add_argument("--sin-juez", action="store_true", help="con `tutorial`: los check, a mano")
    p.add_argument("--modelo-juez", default="sonnet")
    p.add_argument("--turnos", type=int, help="solo los primeros N turnos")
    p.add_argument("--raw", action="store_true", help="el JSON del arnés, sin dar formato")
    args = p.parse_args(argv)

    try:
        tutorial.seleccionar(args.id)
    except tutorial.CapituloNoEncontrado as e:
        print(f"test-tui: {e}", file=sys.stderr)
        return 1
    return _tutorial(args)


def _tutorial(args: argparse.Namespace) -> int:
    """Los capítulos pedidos del tutorial, en orden, cada uno sobre el vault del anterior."""
    try:
        numeros = tutorial.rango(args.capitulos, max(tutorial.archivos()))
        capitulos = [tutorial.leer_capitulo(n) for n in numeros]
        if args.listar:
            for cap in capitulos:
                print(f"{cap.archivo.name} · {cap.titulo}")
                for paso in cap.pasos:
                    print(f"  [{paso.tipo}] {paso.titulo or paso.seccion}: {paso.texto[:70]!r}")
                    for check in paso.checks:
                        print(f"      ✓? {check[:90]}")
            return 0
        motivo = agente.motivo_no_disponible()
        if motivo is not None:
            print(f"test-tui: {motivo}", file=sys.stderr)
            return 1
        juez = None
        if not args.sin_juez:

            def juez_base(prompt: str, total: int) -> list[tuple[bool, str]]:
                return tutorial.juzgar(prompt, total, args.modelo_juez)

            juez = tutorial.con_criterio(juez_base, args.modelo_juez)

        vista = tui.Vista(raw=args.raw)
        resultados = [
            tutorial.correr_capitulo(cap, vista, juez=juez, turnos=args.turnos)
            for cap in capitulos
        ]
    except (tutorial.CapituloNoEncontrado, tutorial.EdicionInvalida) as e:
        print(f"test-tui: {e}", file=sys.stderr)
        return 1
    vista._linea()
    vista._linea("━━ Resumen ━━", "negrita")
    for r in resultados:
        marca, color = tutorial._MARCA[r.grado]
        vista._linea(f"  {marca} {r.capitulo.numero}. {r.capitulo.titulo}: {r.grado}", color)
    return 0 if all(r.ok for r in resultados) else 2


def _correr(argv: list[str]) -> int:
    try:
        return main(argv)
    except KeyboardInterrupt:
        print(
            "\ntest-tui: interrumpido. El agente se detuvo. El vault quedó en el banco "
            "(/tmp/tuku-banco) y `playground/` no se tocó.",
            file=sys.stderr,
        )
        return 130


if __name__ == "__main__":
    sys.exit(_correr(sys.argv[1:]))
