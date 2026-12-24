"""Comandos del sustantivo `entry`: registros de la bitácora."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tuku import entry
from tuku.cli.helpers import USO, Handler, Subparsers, traducir
from tuku.cli.opciones import Momento, Opciones, momento_pasado
from tuku.config import ambito_por_defecto


def _tabla(origen: str) -> str:
    """El texto de la tabla de un lote: un archivo, o la entrada estándar con `-`."""
    return sys.stdin.read() if origen == "-" else Path(origen).read_text(encoding="utf-8")


def _cmd_entry_create(args: argparse.Namespace) -> int:
    if (args.table is None) == (args.body is None):
        print("tuku entry create: pasa --body, o --table para un lote.", file=sys.stderr)
        return USO
    if args.table is not None:
        if args.at.hora is not None:
            print(
                "tuku entry create: con --table, --at lleva solo el día; "
                "la hora va en la primera columna de cada fila.",
                file=sys.stderr,
            )
            return USO
        try:
            tabla = _tabla(args.table)
        except OSError as e:
            print(f"tuku entry create: no pude leer la tabla: {e}", file=sys.stderr)
            return USO
        return traducir(
            entry.add_tabla_al_vault(
                args.vault,
                tabla=tabla,
                scope=args.scope or ambito_por_defecto(args.vault),
                day=args.at.dia,
                period=args.period,
                now=args.now,
            ),
            "tuku entry create",
        )
    return traducir(
        entry.add_al_vault(
            args.vault,
            body=args.body,
            scope=args.scope or ambito_por_defecto(args.vault),
            day=args.at.dia,
            hour=args.at.hora,
            period=args.period,
            now=args.now,
        ),
        "tuku entry create",
    )


def _cmd_entry_update(args: argparse.Namespace) -> int:
    return traducir(
        entry.actualizar_en_vault(
            args.vault,
            match=args.match,
            body=args.body,
            day=args.at.dia,
            hour=args.at.hora,
            now=args.now,
        ),
        "tuku entry update",
    )


def _cmd_entry_move(args: argparse.Namespace) -> int:
    return traducir(
        entry.mover_en_vault(
            args.vault,
            match=args.match,
            scope=args.scope,
            day=args.at.dia,
            hour=args.at.hora,
            now=args.now,
        ),
        "tuku entry move",
    )


def _cmd_entry_merge(args: argparse.Namespace) -> int:
    return traducir(
        entry.combinar_en_vault(
            args.vault, matches=args.match, body=args.body, day=args.at.dia, now=args.now
        ),
        "tuku entry merge",
    )


def _ubicacion(o: Opciones) -> None:
    """`CUÁNDO` y `--match`: cómo `update` y `move` encuentran el registro."""
    o.parser.add_argument(
        "at",
        nargs="?",
        metavar="CUÁNDO",
        default=Momento(),
        type=momento_pasado,
        help="el día, o el día y la hora, donde buscar: AAAA-MM-DD o 'AAAA-MM-DD HH:MM'",
    )
    o.parser.add_argument(
        "--match",
        required=True,
        metavar="TEXTO",
        help="un fragmento del cuerpo actual; se elige el registro más reciente que calza",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    entry_p = sub.add_parser(
        "entry",
        help="registros de la bitácora",
        description=(
            "Un registro es una línea de `AHORA.md` que cuenta un hecho: hora, ámbito, "
            "clasificación y cuerpo. Estos comandos los escriben, corrigen y revisan. Los "
            "pendientes se abren y cierran con `tuku todo open` y `tuku todo close`."
        ),
    )
    entry_v = entry_p.add_subparsers(dest="verb", required=True)

    create_p = entry_v.add_parser(
        "create",
        help="escribe un registro en la bitácora",
        description=(
            "Escribe en `AHORA.md`, bajo el día y en orden de hora, la línea "
            "`- [ámbito](ambitos/ámbito/ámbito.md): (HH:MM) cuerpo`. El cuerpo puede "
            "empezar con una clasificación, `**Señal:** texto`. Quien invoca decide los "
            "campos; el comando les da la forma. Un `**Pendiente:**`, abierto o "
            "tachado, se rechaza: abrir y cerrar pendientes es de `tuku todo open` "
            "y `tuku todo close`. Con `--at` de un día anterior a la ventana de `AHORA.md` "
            "(`archive_weeks`), la línea va directo a "
            "`reportes/bitacoras/AAAA.md`, la bitácora de su "
            "año, que se crea si falta; con un día dentro de la ventana, va a `AHORA.md` y "
            "su día se copia entero a esa bitácora. La hora puede ser vaga: `tarde`. "
            "Con `--table` escribe todas las filas de un día a la vez, todo o nada: cada fila "
            "es `| hora | ámbito | registro |`, con la hora y el ámbito opcionales. "
            "El ámbito se reconoce por su nombre; uno que no existe rechaza el lote y el "
            "agente debe preguntar al autor a cuál corresponde."
        ),
    )
    create = Opciones(create_p)
    create.vault("vault destino")
    create.body(
        "el cuerpo, con su clasificación si la lleva: "
        "'**Señal:** la administradora responde tarde'",
        requerido=False,
    )
    create_p.add_argument(
        "--table",
        nargs="?",
        const="-",
        default=None,
        metavar="ARCHIVO",
        help=(
            "un lote de un día en vez de --body: una tabla `| hora | ámbito | registro |` "
            "de este archivo, o de la entrada estándar sin valor"
        ),
    )
    create.scope()
    create.at(
        "cuándo: AAAA-MM-DD HH:MM, AAAA-MM-DD, HH:MM o una hora vaga (mañana, tarde, "
        "noche). Sin --at, hoy y ahora; con un día y sin hora, el registro queda sin hora. "
        "Con --table, solo el día"
    )
    create_p.add_argument(
        "--period",
        default=None,
        metavar="PERÍODO",
        help="período del día en la bitácora histórica (de `periods` en LIBRO-DE-ESTILO.md)",
    )

    update_p = entry_v.add_parser(
        "update",
        help="corrige el cuerpo de un registro ya escrito",
        description=(
            "Reemplaza el cuerpo del registro más reciente de `AHORA.md` que contiene el "
            "fragmento de `--match` (sin distinguir mayúsculas ni tildes), sin tocar hora "
            "ni ámbito. `CUÁNDO` acota la búsqueda a un día o a un minuto, y un día que ya "
            "salió de `AHORA.md` se busca en `reportes/bitacoras/`. Si es un "
            "pendiente, reemplaza igual su fila en `PENDIENTES.md`: las dos copias deben "
            "coincidir para que el pendiente se pueda cerrar."
        ),
    )
    update = Opciones(update_p)
    _ubicacion(update)
    update.body("el cuerpo corregido, con su marca si la lleva")
    update.vault()

    move_p = entry_v.add_parser(
        "move",
        help="cambia el ámbito de un registro ya escrito",
        description=(
            "Cambia el link de ámbito del registro más reciente de `AHORA.md` que contiene el "
            "fragmento de `--match`, sin tocar hora ni cuerpo. Con `CUÁNDO` de un "
            "día que ya salió de `AHORA.md`, busca en la "
            "bitácora de `reportes/bitacoras/` que lo "
            "cubre. Si es "
            "un pendiente abierto, su fila de `PENDIENTES.md` cambia de ámbito con él."
        ),
    )
    move = Opciones(move_p)
    _ubicacion(move)
    move_p.add_argument("--scope", required=True, help="el ámbito al que pasa el registro")
    move.vault()

    merge_p = entry_v.add_parser(
        "merge",
        help="combina varios registros de un día y ámbito en uno",
        description=(
            "Reemplaza los registros que ubica cada `--match` por uno solo, con el "
            "`--body`. Los registros son del mismo día y del mismo ámbito, y ninguno es un "
            "pendiente abierto (uno ya cerrado sí). La hora del nuevo es el rango entre la "
            "más temprana y la más tardía de los combinados, y queda donde estaba el más "
            "temprano. Cada `--match` calza con un solo registro. `CUÁNDO` busca en una "
            "bitácora de `reportes/bitacoras/` si el día ya salió de `AHORA.md`."
        ),
    )
    merge = Opciones(merge_p)
    merge_p.add_argument(
        "at",
        nargs="?",
        metavar="CUÁNDO",
        default=Momento(),
        type=momento_pasado,
        help="el día donde buscar: AAAA-MM-DD",
    )
    merge_p.add_argument(
        "--match",
        action="append",
        required=True,
        metavar="TEXTO",
        help="un fragmento del cuerpo de un registro a combinar; se repite, una por registro",
    )
    merge.body("el cuerpo del registro combinado")
    merge.vault()

    return {
        ("entry", "create"): _cmd_entry_create,
        ("entry", "update"): _cmd_entry_update,
        ("entry", "move"): _cmd_entry_move,
        ("entry", "merge"): _cmd_entry_merge,
    }
