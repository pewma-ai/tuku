"""Comandos del sustantivo `cadence`: lo que vuelve cada cierto tiempo."""

from __future__ import annotations

import argparse

from tuku import cadence
from tuku.cli.helpers import Handler, Subparsers, fecha, traducir
from tuku.cli.opciones import Opciones


def _cmd_cadence_create(args: argparse.Namespace) -> int:
    return traducir(
        cadence.create_in_vault(
            args.vault,
            name=args.name,
            when=args.when,
            body=args.body,
            scope=args.scope,
            until=args.until,
            now=args.now,
        ),
        "tuku cadence create",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    cadence_p = sub.add_parser(
        "cadence",
        help="lo que vuelve cada cierto tiempo",
        description=(
            "Una cadencia es un capítulo de `ambitos/<ámbito>/CADENCIAS.md` que abre un "
            "pendiente con fecha cada vez que toca. Se leen con `tuku context cadence` y se "
            "revisan con `tuku doctor cadence`."
        ),
    )
    verbs = cadence_p.add_subparsers(dest="verb", required=True)
    create_p = verbs.add_parser(
        "create",
        help="crea una cadencia y abre su pendiente si ya toca",
        description=(
            "Agrega al final del `CADENCIAS.md` del ámbito, que crea si falta, un capítulo "
            "`## N. NOMBRE` con `**Cuándo:**`, `**Emite:** pendiente con fecha`, `**Texto:**` "
            "y, con `--until`, `**Hasta:**`. Si la próxima vez cae dentro de `window_days` "
            "días, abre su pendiente en `PENDIENTES.md`, y deja en `**Emitida hasta:**` el "
            "último día revisado. Las demás veces se abren solas con el primer mensaje de "
            "cada día. No toca las otras cadencias. Rechaza un nombre repetido y un `--when` "
            "que no entiende."
        ),
    )
    create_p.add_argument("name", metavar="NOMBRE", help="cómo se llama la cadencia")
    create_p.add_argument(
        "--when",
        required=True,
        help=(
            "cuándo vuelve: «cada lunes», «el día 10 de cada mes», «el día 10 de abril, junio "
            "y noviembre», «del día 31 al día 4 de cada mes», con la hora al final si la "
            "tiene («cada lunes a las 12:00»), o «al entrar en vacaciones»"
        ),
    )
    options = Opciones(create_p)
    options.body("el pendiente que abre, en infinitivo y sin la fecha")
    create_p.add_argument("--scope", required=True, help="ámbito, sin corchetes")
    create_p.add_argument(
        "--until", type=fecha, default=None, help="último día, si es temporal: AAAA-MM-DD"
    )
    options.vault()
    return {("cadence", "create"): _cmd_cadence_create}
