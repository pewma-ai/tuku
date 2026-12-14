"""Comandos del sustantivo `assistant`: lo que el asistente corre y también se corre a mano."""

from __future__ import annotations

import argparse

from tuku import cadence
from tuku.cli.helpers import Handler, Subparsers, traducir
from tuku.cli.opciones import Opciones


def _cmd_assistant_cadence_emit(args: argparse.Namespace) -> int:
    return traducir(
        cadence.emit_in_vault(args.vault, now=args.now), "tuku assistant cadence emit"
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    assistant_p = sub.add_parser(
        "assistant",
        help="lo que hace el asistente: cadencias, tareas, períodos y reportes",
        description=(
            "La operación del asistente del vault. Cada pieza es un comando que el "
            "asistente corre solo y que también se corre a mano. Solo lo nombra "
            "`asistente/AGENTS.md`."
        ),
    )
    verbs = assistant_p.add_subparsers(dest="verb", required=True)

    cadence_p = verbs.add_parser(
        "cadence",
        help="cadencias: reglas que abren un pendiente con fecha cada cierto tiempo",
        description="Las cadencias viven en `CADENCIAS.md` de `asistente/` y de cada ámbito.",
    )
    actions = cadence_p.add_subparsers(dest="subverb", required=True)
    emit_p = actions.add_parser(
        "emit",
        help="abre los pendientes de las cadencias que caen en la ventana",
        description=(
            "Lee los `CADENCIAS.md` de `asistente/` y de los ámbitos vivos. Por cada "
            "cadencia de calendario con `Emite: pendiente con fecha`, abre como "
            "`tuku todo open --due` cada ocurrencia que cae entre hoy y `window_days` "
            "días más, y deja en `**Emitida hasta:**` el último día revisado, de modo que "
            "correrlo otra vez no abre nada. Una cadencia sin cursor parte hoy: nada se "
            "emite hacia atrás. Si el pendiente de la ocurrencia anterior sigue abierto, "
            "la cadencia espera: lo reemplaza o lo acumula quien la lee. Las de evento "
            "(`al …`) no se emiten aquí."
        ),
    )
    Opciones(emit_p).vault()
    return {("assistant", "cadence emit"): _cmd_assistant_cadence_emit}
