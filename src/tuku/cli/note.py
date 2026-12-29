"""Comandos del sustantivo `note`: notas y zettelkasten en notas/."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tuku import agentic_core, note
from tuku.cli.helpers import (
    RECHAZO,
    Handler,
    Subparsers,
    cuerpo_de_la_nota,
    traducir,
)
from tuku.cli.opciones import Opciones


def _cmd_note_create(args: argparse.Namespace) -> int:
    cuerpo = cuerpo_de_la_nota(args)
    if cuerpo is None:
        print(
            "tuku note create: falta el cuerpo de la nota. "
            "Pasa --body, o --body-file con un archivo (`-` lee de stdin).",
            file=sys.stderr,
        )
        return RECHAZO
    return traducir(
        note.crear_con_constancia(
            args.vault,
            title=args.title,
            body=cuerpo,
            scope=args.scope,
            day=args.at.dia,
            hour=args.at.hora,
            record=not args.no_record,
            batch=args.batch,
            aliases=_aliases(args.alias),
            agent=args.agent,
            why=args.why,
            now=args.now,
        ),
        "tuku note create",
    )


def _aliases(valores: list[str]) -> list[str]:
    """Los `--alias` repetidos o separados por coma, sin vacíos ni repetidos."""
    vistos: list[str] = []
    for valor in valores:
        for nombre in valor.split(","):
            nombre = nombre.strip()
            if nombre and nombre not in vistos:
                vistos.append(nombre)
    return vistos


def _cmd_note_rename(args: argparse.Namespace) -> int:
    return traducir(
        note.renombrar_en_vault(args.vault, args.title, args.nuevo, now=args.now),
        "tuku note rename",
    )


def _cmd_note_archive(args: argparse.Namespace) -> int:
    return traducir(
        note.archive_in_vault(
            args.vault,
            args.note,
            superseded_by=args.superseded_by,
            batch=args.batch,
            now=args.now,
        ),
        "tuku note archive",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    note_p = sub.add_parser(
        "note",
        help="notas en notas/",
        description=(
            "Una nota es una idea que vale más allá de un día, en `notas/`, cerrada con `## "
            "Ver además`. Estos comandos crean notas registrándolas en la bitácora, las "
            "renombran y archivan sin romper sus links. Su estructura la revisa "
            "`tuku doctor note`."
        ),
    )
    note_v = note_p.add_subparsers(dest="verb", required=True)

    note_create_p = note_v.add_parser(
        "create",
        help="crea una nota y deja constancia en la bitácora",
        description=(
            "Escribe `notas/<título sin tildes, en minúsculas y con guiones>.md` con "
            "frontmatter (`type: Note`, `aliases` si se pasan, `created`, `updated`, "
            "`generated` y, con `--agent`, `x-tuku-authors`), "
            "el cuerpo y, si hay ámbito, `scope`, más `## Ver además` con el enlace al "
            "ámbito si se da `--why`. Registra en `AHORA.md` "
            "`Escribí la nota [título](notas/...)`. Una nota que ya existe no "
            "se reescribe."
            " Salvo con `--batch`, rehace `index.md` y `notas/index.md`."
        ),
    )
    note_create_p.add_argument("title", help="título de la nota")
    crear = Opciones(note_create_p)
    crear.body("cuerpo de la nota", requerido=False, una_linea=False)
    note_create_p.add_argument(
        "--body-file",
        dest="body_file",
        default=None,
        type=Path,
        help="archivo con el cuerpo de la nota; `-` lo lee de stdin",
    )
    crear.scope("ámbito al que pertenece la nota")
    note_create_p.add_argument(
        "--alias",
        action="append",
        default=[],
        metavar="NOMBRE",
        help=(
            "otro nombre con que se nombra la nota (repetible, o varios separados por coma); "
            "agrega `aliases` al frontmatter"
        ),
    )
    note_create_p.add_argument(
        "--why",
        default="",
        metavar="MOTIVO",
        help=(
            "por qué importa el ámbito para esta nota, en una frase; con `--scope`, escribe "
            "`## Ver además` con el enlace al ámbito y este motivo. Sin él, solo `scope`"
        ),
    )
    crear.at("cuándo se escribe, para la nota y su constancia; lo que falte, hoy y ahora")
    note_create_p.add_argument(
        "--agent",
        choices=agentic_core.LEVELS,
        default=None,
        metavar="AGENTE",
        help=(
            'agente que crea la nota; escribe `generated: { by: "agent:AGENTE", ... }` '
            'y `x-tuku-authors: ["agent:AGENTE"]` en el frontmatter (sin él, `by: "tuku"`)'
        ),
    )
    note_create_p.add_argument(
        "--no-record",
        dest="no_record",
        action="store_true",
        help="no agrega registro de constancia en AHORA.md",
    )
    note_create_p.add_argument(
        "--batch",
        action="store_true",
        help="modo lote: solo crea la nota, sin registrar en AHORA.md ni regenerar vistas",
    )
    crear.vault("vault destino")

    note_rename_p = note_v.add_parser(
        "rename",
        help="renombra una nota y arregla lo que la enlazaba",
        description=(
            "Renombra el archivo de la nota en `notas/`, su título y el texto y la ruta "
            "de cada link a ella en todo el vault, y rehace `index.md` y `notas/index.md`."
        ),
    )
    note_rename_p.add_argument("title", help="título actual de la nota")
    note_rename_p.add_argument("nuevo", help="título nuevo")
    Opciones(note_rename_p).vault("vault a modificar")

    note_archive_p = note_v.add_parser(
        "archive",
        help="archiva una nota bajo notas/ARCHIVADOS/ y arregla sus links",
        description=(
            "Mueve `notas/<slug>.md` a `notas/ARCHIVADOS/<slug>.md`, marca "
            "`status: deprecated` (y `superseded_by` si se pasa `--superseded-by`) "
            "en su frontmatter, recalcula todos los links Markdown del vault "
            "(incluidos los internos de la nota), registra `**Decisión:** archivé la "
            "nota` en `AHORA.md` (salvo con `--batch`) y regenera `index.md` y "
            "`notas/index.md`. Rechaza si la nota no existe en `notas/` o ya existe "
            "en `notas/ARCHIVADOS/`."
        ),
    )
    note_archive_p.add_argument(
        "note",
        help="nombre, slug o ruta (`notas/<slug>.md`) de la nota",
    )
    note_archive_p.add_argument(
        "--superseded-by",
        dest="superseded_by",
        default=None,
        metavar="RUTA",
        help="ruta de la nota que reemplaza a la archivada (`superseded_by` en el frontmatter)",
    )
    note_archive_p.add_argument(
        "--batch",
        action="store_true",
        help="modo lote: archiva sin registrar en AHORA.md",
    )
    Opciones(note_archive_p).vault("vault a modificar")

    return {
        ("note", "create"): _cmd_note_create,
        ("note", "rename"): _cmd_note_rename,
        ("note", "archive"): _cmd_note_archive,
    }
