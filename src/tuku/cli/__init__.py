"""CLI de Tuku: capa fina de argparse sobre las funciones de `tuku/`.

`tuku <noun> <verb>`, todo en inglés. La lógica no vive acá: cada comando llama
a una función importable de `tuku/` y traduce su resultado a texto y a un código
de salida. El contrato de esa traducción está en `spec/cli.md`.
"""

from __future__ import annotations

import argparse
import functools
import os
import sys
from datetime import datetime
from pathlib import Path

from tuku import archivo
from tuku.cli import agentic, cadence, ejemplos, entry, note, scope, system, todo
from tuku.cli.helpers import (
    ENTORNO,
    EXITO,
    RECHAZO,
    USO,
    Handler,
)
from tuku.cli.helpers import (
    cuerpo_de_la_nota as _cuerpo_de_la_nota,
)
from tuku.cli.opciones import completar, sin_anio
from tuku.config import VaultInvalido, exigir_vault
from tuku.init import version_de_tuku
from tuku.todo import SinTabla

__all__ = [
    "ENTORNO",
    "EXITO",
    "RECHAZO",
    "USO",
    "_COMANDOS",
    "_construir_parser",
    "_cuerpo_de_la_nota",
    "comandos",
    "main",
]

_COMANDOS: dict[tuple[str, str | None], Handler] = {}


def comandos() -> frozenset[str]:
    """Todo lo invocable, como `"entry create"` o `"doctor"`.

    Sale del parser y no de una lista escrita aparte: una lista se desincroniza
    en silencio, y lo que `tuku doctor` afirma con esto es justamente que un
    documento del vault no nombre un comando que no existe.
    """
    if not _COMANDOS:
        _construir_parser()
    return frozenset(noun if verb is None else f"{noun} {verb}" for noun, verb in _COMANDOS)


@functools.cache
def _construir_parser() -> argparse.ArgumentParser:
    """El árbol entero de comandos. Se arma una vez por proceso.

    Armarlo cuesta tanto como el comando más común, y `main` se llama muchas
    veces en el mismo proceso cuando lo invocan los tests o un lote.
    """
    global _COMANDOS
    parser = argparse.ArgumentParser(
        prog="tuku",
        description=(
            "Tuku: gestión personal en archivos Markdown (Management as Code). Cada "
            "comando escribe o revisa archivos del vault que también se editan con "
            "cualquier editor; su ayuda dice cuáles y cómo."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"tuku {version_de_tuku()}",
        help="muestra la versión y sale",
    )
    sub = parser.add_subparsers(dest="noun", required=True)

    cmds: dict[tuple[str, str | None], Handler] = {}
    cmds.update(system.registrar(sub, comandos))
    cmds.update(entry.registrar(sub))
    cmds.update(todo.registrar(sub))
    cmds.update(cadence.registrar(sub))
    cmds.update(scope.registrar(sub))
    cmds.update(note.registrar(sub))
    cmds.update(agentic.registrar(sub))

    ejemplos.aplicar(parser)
    _COMANDOS = cmds
    return parser


def _reloj(args: argparse.Namespace) -> datetime:
    """The system's clock. A simulation sets another now with `TUKU_NOW`."""
    return datetime.now()


def instante_simulado(valor: str, reloj: datetime) -> datetime:
    """The now `TUKU_NOW` sets: `AAAA-MM-DD HH:MM`, or `AAAA-MM-DD` with the hour of `reloj`.

    A simulation fixes the day; the hour, unless it is given, keeps running.
    Raises `ValueError` if `valor` is neither form.
    """
    texto = valor.strip()
    try:
        return datetime.strptime(texto, "%Y-%m-%d %H:%M")
    except ValueError:
        dia = datetime.strptime(texto, "%Y-%m-%d").date()
        return datetime.combine(dia, reloj.time().replace(second=0, microsecond=0))


def main(argv: list[str] | None = None, *, now: datetime | None = None) -> int:
    """Corre un comando. El reloj se lee acá, una vez, y baja como `args.now`.

    `now` lo fijan quienes necesitan un día determinado (el arnés de escenarios).
    Sin él manda `TUKU_NOW` si está, para un vault de simulación; si no, la hora de
    la zona `TZ` del vault, o la del sistema.
    """
    argv = sys.argv[1:] if argv is None else argv
    args = _construir_parser().parse_args(argv)
    if now is None and (simulado := os.environ.get("TUKU_NOW", "").strip()):
        try:
            now = instante_simulado(simulado, _reloj(args))
        except ValueError:
            print(
                f"tuku: TUKU_NOW={simulado!r} no es una fecha: usa «AAAA-MM-DD HH:MM» o "
                "«AAAA-MM-DD», o quita la variable para usar el reloj.",
                file=sys.stderr,
            )
            return USO
    args.now = now or _reloj(args)
    # The launcher found the vault from a subfolder: the default `--vault` is that root.
    if getattr(args, "vault", None) == Path(".") and (root := os.environ.get("TUKU_VAULT")):
        args.vault = Path(root)
    completar(args, args.now)
    if error := sin_anio(args, argv):
        print(f"tuku: {error}", file=sys.stderr)
        return USO
    verbo = getattr(args, "verb", None)
    if subverbo := getattr(args, "subverb", None):
        verbo = f"{verbo} {subverbo}"
    comando = _COMANDOS[(args.noun, verbo)]
    try:
        # `doctor note <archivo>` revisa un archivo suelto y no lee el vault.
        if getattr(args, "file", None) is None and (vault := getattr(args, "vault", None)):
            exigir_vault(vault)
        return archivo.con_reintentos(lambda: comando(args))
    except archivo.SinReintentos as e:
        nombre = " ".join(filter(None, (args.noun, verbo)))
        base = getattr(args, "vault", None) or Path()
        print(f"tuku {nombre}: {e.mensaje(base)}", file=sys.stderr)
        return RECHAZO
    except (
        VaultInvalido,
        SinTabla,
    ) as e:
        print(f"tuku {args.noun}: {e}", file=sys.stderr)
        return RECHAZO
