"""Comandos del sistema: `process`, `doctor`, `fix`, `regenerate`, `context`, `update`."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path

from tuku import context
from tuku.cli.helpers import (
    Handler,
    Subparsers,
    traducir,
)
from tuku.cli.opciones import Opciones
from tuku.doctor import TEMAS as TEMAS_DOCTOR
from tuku.fix import TEMAS as TEMAS_FIX
from tuku.regenerate import TEMAS as TEMAS_REGENERATE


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
        result = context.del_vault(
            args.vault,
            args.tema,
            args.since,
            now=args.now,
            late=args.late,
            chapter=args.chapter,
            day=args.day,
        )
        if result.ok and args.tema is None and args.since is None:
            from tuku import auto

            auto.context_shown(args.vault, result.mensaje)
        return traducir(result, "tuku context")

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


def _cmd_update(args: argparse.Namespace) -> int:
    from tuku import latest

    return traducir(
        latest.update(args.vault, apply=args.apply, source=args.source), "tuku update"
    )


def registrar(
    sub: Subparsers, comandos_fn: Callable[[], frozenset[str]]
) -> dict[tuple[str, str | None], Handler]:
    update_p = sub.add_parser(
        "update",
        help="actualiza Tuku en el vault con la versión de su canal",
        description=(
            "Baja Tuku a `~/.tuku/descarga/` y lo compara con el vault sin escribir en él; "
            "con `--apply` aplica lo que no choca, con respaldo, usando esa misma descarga. "
            "Dice qué guía seguir. Baja la rama de `update_channel`, en los `Valores` del "
            "libro: `main`, la publicada, o `devel`; `TUKU_ORIGEN` y `--from` la reemplazan."
        ),
    )
    update_p.add_argument(
        "--apply", action="store_true", help="escribe en el vault lo que no choca"
    )
    update_p.add_argument(
        "--from",
        dest="source",
        metavar="ORIGEN",
        default=None,
        help="carpeta del repositorio o URL de un .tar.gz, en vez del canal del vault",
    )
    Opciones(update_p).vault("vault a actualizar")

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
            "bitácoras de `reportes/bitacoras/` que cruza. `scope`: cada ámbito de "
            "`ambitos/`, sangrado bajo el que lo contiene, con sus keywords. `todo`: los "
            "pendientes de `PENDIENTES.md`, con los atrasados marcados (con `--late`, solo "
            "esos). `style`: `LIBRO-DE-ESTILO.md` tal cual, o un capítulo con `--chapter`; "
            "sin tema, solo sus capítulos `El autor` y `Capacidad y restricciones`, más el "
            "período en curso. `user`: el modelo de usuario de "
            "`tuku/agents/MODELO-DE-USUARIO.md`. `note`: nada todavía, las notas no están "
            "en el libro. "
            "`cadence`: las cadencias de todo `ambitos/`, cada una con su `CADENCIAS.md`. "
            "`learned`: las inferencias de `tuku/agents/APRENDIDO.md`, cada una con su "
            "estado y los registros que la sostienen; solo con el tema. Sin TEMA: `style`, "
            "`user`, `entry` y `scope`; los pendientes atrasados y los que vencen dentro de "
            "`window_days` días llegan en el encabezado de `AHORA.md`, con `entry`. Sin "
            "`--since`, los `context_since_days` del bloque `Valores` del libro."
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
            "relativa al archivo que lo contiene. Lo que "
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
            "ámbito con las carpetas de sus ámbitos hijos, rehecho entero, más los índices. "
            "Tema `index`: "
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
        ("update", None): _cmd_update,
        ("process", None): _cmd_process,
        ("doctor", None): _crear_cmd_doctor(comandos_fn, doctor_p),
        ("fix", None): _crear_cmd_fix(comandos_fn),
        ("regenerate", None): _cmd_regenerate,
        ("context", None): _crear_cmd_context(context_p),
    }
