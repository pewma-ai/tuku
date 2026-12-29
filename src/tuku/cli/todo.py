"""Comandos del sustantivo `todo`: compromisos abiertos en PENDIENTES.md."""

from __future__ import annotations

import argparse

from tuku import todo as core_todo
from tuku.cli.helpers import Handler, Subparsers, traducir
from tuku.cli.opciones import Opciones, cuerpo_de_registro
from tuku.config import ambito_por_defecto


def _cmd_todo_open(args: argparse.Namespace) -> int:
    return traducir(
        core_todo.abrir_en_vault(
            args.vault,
            body=args.body,
            scope=args.scope or ambito_por_defecto(args.vault),
            horizon=args.horizon,
            due=args.due.celda(),
            regenerar=not args.no_regenerate,
            batch=args.batch,
            day=args.at.dia,
            hour=args.at.hora,
            now=args.now,
        ),
        "tuku todo open",
    )


def _cmd_todo_close(args: argparse.Namespace) -> int:
    return traducir(
        core_todo.cerrar_en_vault(
            args.vault,
            body=args.texto,
            regenerar=not args.no_regenerate,
            day=args.at.dia,
            hour=args.at.hora,
            scope=args.scope,
            reason=args.reason,
            now=args.now,
        ),
        "todo close",
    )


def _cmd_todo_update(args: argparse.Namespace) -> int:
    return traducir(
        core_todo.actualizar_en_vault(
            args.vault,
            texto=args.texto,
            scope=args.scope,
            horizon=args.horizon,
            due=args.due.celda(),
            regenerar=not args.no_regenerate,
            now=args.now,
        ),
        "todo update",
    )


def _cmd_todo_delete(args: argparse.Namespace) -> int:
    return traducir(
        core_todo.delete_in_vault(
            args.vault,
            texto=args.texto,
            regenerar=not args.no_regenerate,
            now=args.now,
        ),
        "todo delete",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    todo_p = sub.add_parser(
        "todo",
        help="pendientes de PENDIENTES.md",
        description=(
            "Un pendiente es un compromiso abierto: una fila de `PENDIENTES.md`, la única "
            "fuente de lo que está por hacer. `tuku todo open` escribe la fila; "
            "`tuku todo close` escribe en `AHORA.md` el registro de cierre "
            "`**Pendiente:** ~~cuerpo~~ explicación` y borra la fila; `tuku todo delete` "
            "borra la fila sin dejar registro en `AHORA.md`. Sus vistas las "
            "regenera `tuku regenerate todo`."
        ),
    )
    todo_v = todo_p.add_subparsers(dest="verb", required=True)

    p_open = todo_v.add_parser(
        "open",
        help="abre un pendiente: fila en PENDIENTES.md",
        description=(
            "Agrega la fila a la tabla de `PENDIENTES.md` bajo su horizonte y regenera "
            "las vistas como `tuku regenerate todo`. No escribe registro en `AHORA.md`: "
            "el pendiente nace como fila, y cuándo se prometió queda en la columna "
            "`Creado`, que no se modifica. `--at` es cuándo se prometió y `--due`, "
            "cuándo vence. Si la fila ya estaba, no la repite."
        ),
    )
    p_close = todo_v.add_parser(
        "close",
        help="cierra un pendiente: registro tachado y fila borrada",
        description=(
            "Escribe en `AHORA.md` el registro `- [ámbito](ruta): (HH:MM) "
            "**Pendiente:** ~~cuerpo~~ explicación`, con la marca de pendiente, el texto "
            "tachado y la explicación de `--reason` sin tachar. Borra de `PENDIENTES.md` la "
            "fila cuyo detalle coincide palabra por palabra y regenera las vistas. Si "
            "ninguna fila coincide, "
            "avisa con un `warning` y deja solo el registro."
        ),
    )
    p_close.add_argument(
        "--reason",
        default="",
        type=lambda v: cuerpo_de_registro(v) if v.strip() else "",
        help="qué pasó, si hay algo que contar; va después del texto tachado, sin tachar",
    )
    p_close.add_argument(
        "texto",
        metavar="TEXTO",
        type=cuerpo_de_registro,
        help="el texto del pendiente a cerrar",
    )

    for verbo, p in (("open", p_open), ("close", p_close)):
        o = Opciones(p)
        if verbo == "open":
            o.body("el texto del pendiente")
        o.vault()
        o.scope()
        o.at("cuándo se prometió o se cerró; lo que falte, hoy y ahora")
        p.add_argument(
            "--no-regenerate",
            action="store_true",
            help="no regenera las vistas de pendientes; para el lote, que regenera al final",
        )
        if verbo == "open":
            plazo = p.add_mutually_exclusive_group()
            o.due(plazo)
            plazo.add_argument(
                "--horizon",
                dest="horizon",
                default=None,
                help=(
                    "escalón del pendiente sin fecha, de `horizons` en los Valores "
                    "del libro de estilo; por defecto, el primero"
                ),
            )
            p.add_argument(
                "--batch",
                action="store_true",
                help=(
                    "modo lote: solo escribe la fila en PENDIENTES.md, sin regenerar las "
                    "vistas ni archivar; `todo open` nunca registra en AHORA.md"
                ),
            )

    p_update = todo_v.add_parser(
        "update",
        help="actualiza plazo, horizonte o ámbito de un pendiente en PENDIENTES.md",
        description=(
            "Actualiza en `PENDIENTES.md` la fila que coincide con `TEXTO` (coincidencia "
            "exacta o subcadena única sin distinguir mayúsculas): cambia `--due` (pasa a "
            "`con fecha`), `--horizon` (limpia `Vence`) o `--scope`, reordena la tabla y "
            "regenera las vistas como `tuku regenerate todo`. Conserva `Creado`, `Autor` "
            "y el texto del pendiente."
        ),
    )
    p_update.add_argument(
        "texto",
        metavar="TEXTO",
        type=cuerpo_de_registro,
        help="el texto del pendiente o un fragmento único para ubicarlo",
    )
    o_update = Opciones(p_update)
    o_update.vault()
    o_update.scope()
    plazo_update = p_update.add_mutually_exclusive_group()
    o_update.due(plazo_update)
    plazo_update.add_argument(
        "--horizon",
        dest="horizon",
        default=None,
        help=(
            "escalón del pendiente sin fecha, de `horizons` en los Valores "
            "del libro de estilo; limpia `Vence`"
        ),
    )
    p_update.add_argument(
        "--no-regenerate",
        action="store_true",
        help="no regenera las vistas de pendientes; para el lote, que regenera al final",
    )

    p_delete = todo_v.add_parser(
        "delete",
        help="borra un pendiente de PENDIENTES.md sin dejar registro en AHORA.md",
        description=(
            "Borra de `PENDIENTES.md` la fila que coincide con `TEXTO` (coincidencia "
            "exacta o subcadena única sin distinguir mayúsculas) y regenera las vistas "
            "como `tuku regenerate todo`. No escribe ningún registro en `AHORA.md`."
        ),
    )
    p_delete.add_argument(
        "texto",
        metavar="TEXTO",
        type=cuerpo_de_registro,
        help="el texto del pendiente o un fragmento único para ubicarlo",
    )
    Opciones(p_delete).vault()
    p_delete.add_argument(
        "--no-regenerate",
        action="store_true",
        help="no regenera las vistas de pendientes; para el lote, que regenera al final",
    )

    return {
        ("todo", "open"): _cmd_todo_open,
        ("todo", "close"): _cmd_todo_close,
        ("todo", "update"): _cmd_todo_update,
        ("todo", "delete"): _cmd_todo_delete,
    }
