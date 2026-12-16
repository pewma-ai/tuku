"""Comandos del sistema: `init`, `process`, `doctor`, `fix`, `regenerate`, `context`."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from tuku import context
from tuku.cli.helpers import (
    ENTORNO,
    EXITO,
    RECHAZO,
    Handler,
    Subparsers,
    traducir,
)
from tuku.cli.opciones import Opciones
from tuku.doctor import TEMAS as TEMAS_DOCTOR
from tuku.fix import TEMAS as TEMAS_FIX
from tuku.init import (
    DestinoNoVacio,
    DestinoProhibido,
    TukuHomeInvalido,
    init,
)
from tuku.regenerate import TEMAS as TEMAS_REGENERATE


def _cmd_init(args: argparse.Namespace) -> int:
    try:
        destino = init(
            args.dir,
            variant=args.variant,
            force=args.force,
            now=args.now,
        )
    except (DestinoNoVacio, DestinoProhibido) as e:
        print(f"tuku init: {e}", file=sys.stderr)
        return RECHAZO
    except TukuHomeInvalido as e:
        print(f"tuku init: {e}", file=sys.stderr)
        return ENTORNO
    print(
        f"vault sembrado en {destino}. "
        "Abre tu agente en esa carpeta y cuéntale tu primer hecho."
    )
    return EXITO


def _crear_cmd_context(parser: argparse.ArgumentParser) -> Handler:
    def _cmd_context(args: argparse.Namespace) -> int:
        if args.late and args.tema != "todo":
            parser.error("--late solo vale con el tema `todo`: `tuku context todo --late`")
        if args.chapter and args.tema != "style":
            parser.error(
                "--chapter solo vale con el tema `style`: `tuku context style --chapter X`"
            )
        if args.day and args.tema != "entry":
            parser.error(
                "--day solo vale con el tema `entry`: `tuku context entry --day AAAA-MM-DD`"
            )
        if args.day and args.since:
            parser.error("--day no se combina con --since")
        return traducir(
            context.del_vault(
                args.vault,
                args.tema,
                args.since,
                now=args.now,
                late=args.late,
                chapter=args.chapter,
                day=args.day,
            ),
            "tuku context",
        )

    return _cmd_context


def _cmd_process(args: argparse.Namespace) -> int:
    from tuku import process

    return traducir(process.listar(args.vault), "tuku process")


def _crear_cmd_doctor(
    comandos_fn: Callable[[], frozenset[str]], parser: argparse.ArgumentParser
) -> Handler:
    def _cmd_doctor(args: argparse.Namespace) -> int:
        from tuku import doctor

        if args.file is not None and args.tema != "note":
            parser.error("ARCHIVO solo vale con el tema `note`: `tuku doctor note ARCHIVO`")
        return traducir(
            doctor.revisar_vault(
                args.vault,
                comandos=comandos_fn(),
                tema=args.tema,
                verbose=args.verbose,
                nota=args.file,
                hoy=args.now.date(),
            ),
            "tuku doctor",
        )

    return _cmd_doctor


def _crear_cmd_fix(comandos_fn: Callable[[], frozenset[str]]) -> Handler:
    def _cmd_fix(args: argparse.Namespace) -> int:
        from tuku import fix

        if args.tema is None:
            return traducir(
                fix.ciclo(args.vault, now=args.now, comandos=comandos_fn()), "tuku fix"
            )
        return traducir(
            fix.corregir(args.vault, args.tema, now=args.now), f"tuku fix {args.tema}"
        )

    return _cmd_fix


def _cmd_regenerate(args: argparse.Namespace) -> int:
    from tuku import regenerate

    nombre = f"tuku regenerate {args.tema}" if args.tema else "tuku regenerate"
    return traducir(
        regenerate.regenerar(args.vault, tema=args.tema, hoy=args.now.date()),
        nombre,
    )


def registrar(
    sub: Subparsers, comandos_fn: Callable[[], frozenset[str]]
) -> dict[tuple[str, str | None], Handler]:
    init_p = sub.add_parser(
        "init",
        help="siembra un vault nuevo en un directorio",
        description=(
            "Copia el template al directorio destino y escribe el primer registro, "
            "«Instalé Tuku», en `AHORA.md` y en `log.md`. Rechaza un destino con "
            "contenido y el home del usuario."
        ),
    )
    init_p.add_argument(
        "dir",
        nargs="?",
        default=".",
        type=Path,
        help="directorio destino (por defecto, el actual)",
    )
    init_p.add_argument(
        "--variant",
        dest="variant",
        default="vanilla",
        help="variante de template/ a copiar",
    )
    init_p.add_argument(
        "--force",
        action="store_true",
        help="reemplaza el destino aunque ya tenga contenido",
    )

    process_p = sub.add_parser(
        "process",
        help="las rutinas con nombre: las de tuku y las de procesos/",
        description=(
            "Lista los procesos del autor: los archivos `.md` de `procesos/`, que el agente "
            "ejecuta leyendo su archivo."
        ),
    )
    Opciones(process_p).vault("vault a leer")

    doctor_p = sub.add_parser(
        "doctor",
        help="corre todos los lint y revisa las tablas de contrato",
        description=(
            "Corre todos los lint y revisa el vault entero contra el libro de estilo: "
            "el bloque `Valores` del libro, los archivos requeridos, el frontmatter, los "
            "comandos que nombra `AGENTS.md`, los links, `AHORA.md`, `PENDIENTES.md` y "
            "los ámbitos. Con un TEMA, "
            f"el nombre de una revisión ({', '.join(TEMAS_DOCTOR)}), informa solo esa "
            "parte. No escribe nada: cada hallazgo dice cómo corregirlo."
        ),
    )
    doctor_p.add_argument(
        "tema",
        nargs="?",
        choices=TEMAS_DOCTOR,
        default=None,
        help="revisar solo este tema; sin tema, todo",
    )
    doctor_p.add_argument(
        "file",
        metavar="ARCHIVO",
        nargs="?",
        default=None,
        type=Path,
        help="solo con el tema `note`: la nota a revisar, aunque esté fuera de un vault",
    )
    doctor_p.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="muestra todas las revisiones; por defecto, solo hallazgos y avisos",
    )
    Opciones(doctor_p).vault("vault a revisar")

    context_p = sub.add_parser(
        "context",
        help="lo que el agente necesita para decidir, sin abrir archivos",
        description=(
            "Solo lee. `entry`: los registros desde `--since`, de `AHORA.md` y de las "
            "bitácoras de `bitacoras/` que cruza. `scope`: cada ámbito de `ambitos/` con "
            "su ruta y sus keywords. `todo`: los pendientes de `PENDIENTES.md`, con los "
            "atrasados marcados (con `--late`, solo esos). `style`: `LIBRO-DE-ESTILO.md` "
            "tal cual, o un capítulo con `--chapter`; sin tema, solo su capítulo `El autor`. "
            "`note`: nada todavía, las notas no están en el libro. `cadence`: las cadencias "
            "de todo `ambitos/`, cada una con su `CADENCIAS.md`. `learned`: las inferencias "
            "de `agents/APRENDIDO.md`, cada una con su estado y los registros que la "
            "sostienen; solo con el tema. Sin TEMA: `El autor`, "
            "`entry`, `scope` y `todo`. Sin `--since`, los `context_since_days` del bloque "
            "`Valores` del libro."
        ),
    )
    context_p.add_argument(
        "tema",
        nargs="?",
        choices=context.TEMAS,
        default=None,
        help="solo este tema; sin tema, todos",
    )
    context_p.add_argument(
        "--since",
        default=None,
        help=(
            f"desde cuándo leer los registros: un número de días o AAAA-MM-DD; "
            "por defecto, `context_since_days` de los Valores del libro "
            f"({context.DESDE_POR_DEFECTO} si no lo dice)"
        ),
    )
    context_p.add_argument(
        "--day",
        default=None,
        metavar="DIA",
        help=(
            "solo con el tema `entry`: únicamente los registros de ese día "
            "(AAAA-MM-DD, ayer o hoy)"
        ),
    )
    context_p.add_argument(
        "--chapter",
        default=None,
        metavar="NOMBRE",
        help="solo con el tema `style`: un capítulo del libro, por su nombre (`Pendiente`)",
    )
    context_p.add_argument(
        "--late",
        action="store_true",
        help="solo con el tema `todo`: únicamente los pendientes atrasados",
    )
    Opciones(context_p).vault("vault a leer")

    fix_p = sub.add_parser(
        "fix",
        help="repara lo que tuku doctor reporta; sin tema, el ciclo para un cron",
        description=(
            "Sin tema es el ciclo para un cron: aplica todos los arreglos, corre "
            "`tuku doctor` y deja solo lo que pide un agente (el vault sano es una línea "
            "y código 0; con hallazgos, código 1). Con tema repara solo ese. Tema `link`: "
            "reemplaza cada `[[nombre]]` por `[nombre](ruta/a/nombre.md)`, con la ruta "
            "relativa al archivo que lo contiene. Tema `todo`: borra de `AHORA.md` el "
            "registro `**Pendiente:**` que abrió un pendiente cerrado el mismo día. Lo que "
            "pide una decisión del autor no se escribe: sale listado, con código 1."
        ),
    )
    fix_p.add_argument(
        "tema",
        nargs="?",
        choices=tuple(TEMAS_FIX),
        default=None,
        help="el tema a reparar; sin tema, todos y luego `tuku doctor`",
    )
    Opciones(fix_p).vault("vault a reparar")

    regenerate_p = sub.add_parser(
        "regenerate",
        help="regenera lo derivado del vault desde el canónico",
        description=(
            "Reescribe lo que el vault deriva del canónico. Tema `todo`: arriba de "
            "`AHORA.md`, los pendientes de los próximos días (y saca los días sin "
            "registros), y en "
            "`ambitos/RESUMEN-AMBITOS.md`, resumen (estado, foco y pendientes) por ámbito con "
            "sus filas de "
            "`PENDIENTES.md`. Tema `scope`: la actividad de cada página de ámbito, "
            "tomada de los registros de `AHORA.md`, y el callout `En X:` de cada "
            "ámbito con las carpetas de sus ámbitos hijos, rehecho entero. Tema `index`: "
            "regenera `index.md` y `notas/index.md` (OKF 0.3) leyendo solo los frontmatters. "
            "Sin tema, todos; el libro de estilo es del autor y nunca se toca. Solo "
            "escribe lo que cambió; sobre un vault al día no toca nada."
        ),
    )
    regenerate_p.add_argument(
        "tema",
        nargs="?",
        choices=TEMAS_REGENERATE,
        default=None,
        help="regenerar solo este tema; sin tema, todos",
    )
    Opciones(regenerate_p).vault("vault a regenerar")

    return {
        ("init", None): _cmd_init,
        ("process", None): _cmd_process,
        ("doctor", None): _crear_cmd_doctor(comandos_fn, doctor_p),
        ("fix", None): _crear_cmd_fix(comandos_fn),
        ("regenerate", None): _cmd_regenerate,
        ("context", None): _crear_cmd_context(context_p),
    }
