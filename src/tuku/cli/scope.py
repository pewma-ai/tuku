"""Comandos del sustantivo `scope`: lo que el autor sigue por separado."""

from __future__ import annotations

import argparse

from tuku import agentic_core, scope
from tuku.cli.helpers import Handler, Subparsers, traducir
from tuku.cli.opciones import Opciones


def _cmd_scope_create(args: argparse.Namespace) -> int:
    return traducir(
        scope.crear_con_constancia(
            args.vault,
            args.name,
            parent=args.parent,
            day=args.at.dia,
            hour=args.at.hora,
            palabras=args.keyword,
            since=args.since,
            batch=args.batch,
            record=not args.no_record,
            agent=args.agent,
            now=args.now,
        ),
        "tuku scope create",
    )


def _cmd_scope_update(args: argparse.Namespace) -> int:
    return traducir(
        scope.actualizar(
            args.vault, args.name, args.keyword, focus=args.focus, today=args.now.date()
        ),
        "tuku scope update",
    )


def _cmd_scope_move(args: argparse.Namespace) -> int:
    return traducir(
        scope.mover_en_vault(args.vault, args.name, parent=args.parent, today=args.now.date()),
        "tuku scope move",
    )


def _cmd_scope_rename(args: argparse.Namespace) -> int:
    return traducir(
        scope.renombrar_en_vault(args.vault, args.name, args.nuevo, today=args.now.date()),
        "tuku scope rename",
    )


def _cmd_scope_archive(args: argparse.Namespace) -> int:
    return traducir(
        scope.archive_in_vault(
            args.vault,
            args.name,
            batch=args.batch,
            now=args.now,
        ),
        "tuku scope archive",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    scope_p = sub.add_parser(
        "scope",
        help="árbol de ámbitos y categorías",
        description=(
            "Un ámbito es una parte de la vida o del trabajo del autor que se sigue por "
            "separado (un cliente, un proyecto, la casa): una carpeta de `ambitos/` "
            "con su página. Una carpeta sin página es una categoría y solo agrupa. Un "
            "ámbito puede ir dentro "
            "de otro. Estos comandos crean, mueven, renombran y archivan ámbitos sin "
            "romper sus links y rehacen `index.md`. El árbol lo revisa `tuku doctor scope`."
        ),
    )
    scope_v = scope_p.add_subparsers(dest="verb", required=True)

    scope_create_p = scope_v.add_parser(
        "create",
        help="crea un ámbito bajo ambitos/",
        description=(
            "Crea `ambitos/<nombre>/` con su página `<nombre>.md` (`type: Scope`, "
            "`keywords: []`, `generated`, `x-tuku-authors` con `--agent` y la "
            "transclusión de su callout en `ambitos/RESUMEN-AMBITOS.md`). Con `--parent`, "
            "la carpeta va dentro de la "
            "del ámbito padre, que debe existir. Registra en `AHORA.md` "
            "`**Decisión:** abrí el ámbito` (con `--parent`, `bajo` el padre) y no cambia "
            "nada de lo ya escrito. Sobre un ámbito existente no escribe nada. Sin "
            "`--keyword`, la salida pide preguntar al autor qué palabras, al mencionarlas, "
            "indican que algo es del ámbito."
        ),
    )
    scope_create_p.add_argument("name", help="nombre del ámbito")
    scope_create_p.add_argument(
        "--keyword",
        action="append",
        default=[],
        metavar="PALABRA",
        help="palabra que delata el ámbito (repetible, o varias separadas por coma)",
    )
    scope_create_p.add_argument(
        "--since",
        default=None,
        help=(
            "desde cuándo buscar registros que nombran al ámbito: un número de días o "
            "AAAA-MM-DD; por defecto, 7 días"
        ),
    )
    scope_create_p.add_argument(
        "--agent",
        choices=agentic_core.LEVELS,
        default=None,
        metavar="AGENTE",
        help=(
            'agente que crea el ámbito; escribe `generated: { by: "agent:AGENTE", ... }` '
            'y `x-tuku-authors: ["agent:AGENTE"]` en el frontmatter (sin él, `by: "tuku"`)'
        ),
    )
    scope_create_p.add_argument(
        "--no-record",
        action="store_true",
        help="no agrega registro de constancia en AHORA.md",
    )
    scope_create_p.add_argument(
        "--batch",
        action="store_true",
        help="modo lote: solo crea el ámbito, sin registrar en AHORA.md ni regenerar vistas",
    )
    Opciones(scope_create_p).parent()
    Opciones(scope_create_p).at("cuándo se abre, para la constancia; lo que falte, hoy y ahora")
    Opciones(scope_create_p).vault("vault a modificar")

    scope_update_p = scope_v.add_parser(
        "update",
        help="suma keywords o fija el foco de un ámbito",
        description=(
            "Suma cada `--keyword` a las `keywords` del frontmatter de la página del ámbito, "
            "que debe existir: siglas, sistemas, personas y proyectos que, al mencionarlos, "
            "indican que algo es de ese ámbito. Sirven para elegir el ámbito de lo que el "
            "autor dice. Cada `--keyword` admite varias palabras separadas por coma, y cada "
            "palabra va en kebab-case: minúsculas y guiones en lugar de espacios. Con "
            "`--keyword` solo escribe la página del ámbito, y los registros no cambian. Lo que "
            "ya estaba no se repite, y si nada es nuevo no escribe nada. Con `--focus` fija el "
            'foco propio del ámbito: escribe `x-tuku-focus: "frase"` en el frontmatter de su '
            "página y rehace el resumen de ámbitos y `AHORA.md` (sin agregar ni quitar el "
            "ámbito de `x-tuku-priorities`). La frase es de una línea y de 30 palabras "
            'como máximo; `--focus ""` lo borra y deja «(falta escribir el foco)». '
            "Repetirlo con la misma frase no escribe nada. Hace falta `--keyword`, "
            "`--focus` o ambos."
        ),
    )
    scope_update_p.add_argument("name", help="nombre del ámbito")
    scope_update_p.add_argument(
        "--keyword",
        action="append",
        default=[],
        metavar="PALABRA",
        help="palabra que delata el ámbito (repetible, o varias separadas por coma)",
    )
    scope_update_p.add_argument(
        "--focus",
        default=None,
        metavar="FRASE",
        help="el foco del ámbito, una frase de hasta 30 palabras; vacío lo borra",
    )
    Opciones(scope_update_p).vault("vault a modificar")

    scope_move_p = scope_v.add_parser(
        "move",
        help="mueve un ámbito dentro de otro y arregla lo que lo enlazaba",
        description=(
            "Mueve la carpeta `ambitos/<nombre>/` dentro de la del ámbito `--parent`, o a la "
            "raíz de `ambitos/` si no se da. Recalcula la ruta de cada link del vault que "
            "apunta al ámbito, la de los links de sus propios archivos y la transclusión de "
            "su página. Si algo lo impide, rechaza sin tocar nada; si ya está ahí, no "
            "escribe nada."
        ),
    )
    scope_move_p.add_argument("name", help="nombre del ámbito a mover")
    Opciones(scope_move_p).parent()
    Opciones(scope_move_p).vault("vault a modificar")

    scope_rename_p = scope_v.add_parser(
        "rename",
        help="renombra un ámbito y arregla lo que lo enlazaba",
        description=(
            "Renombra `ambitos/<nombre>/` y su página, las `keywords`, el ancla de la "
            "transclusión y el texto y la ruta de cada link al ámbito en todo el vault. "
            "Si algo lo impide, rechaza sin tocar nada."
        ),
    )
    scope_rename_p.add_argument("name", help="nombre actual del ámbito")
    scope_rename_p.add_argument("nuevo", help="nombre nuevo")
    Opciones(scope_rename_p).vault("vault a modificar")

    scope_archive_p = scope_v.add_parser(
        "archive",
        help="archiva un ámbito bajo ambitos/ARCHIVADOS/ y arregla sus links",
        description=(
            "Mueve `ambitos/.../<nombre>/` a `ambitos/ARCHIVADOS/<nombre>/`, marca "
            "`status: deprecated` en el frontmatter de su página, recalcula los links del "
            "vault que lo apuntan, actualiza los hijos del ámbito padre si lo tenía, "
            "registra `**Decisión:** archivé el ámbito <nombre>` en `AHORA.md` (salvo con "
            "`--batch`) y regenera `ambitos/RESUMEN-AMBITOS.md`. Rechaza si el ámbito es "
            "`scope_default`, tiene subámbitos vivos o ya existe en `ARCHIVADOS/`."
        ),
    )
    scope_archive_p.add_argument("name", help="nombre del ámbito")
    scope_archive_p.add_argument(
        "--batch",
        action="store_true",
        help="modo lote: archiva sin registrar en AHORA.md",
    )
    Opciones(scope_archive_p).vault("vault a modificar")

    return {
        ("scope", "create"): _cmd_scope_create,
        ("scope", "update"): _cmd_scope_update,
        ("scope", "move"): _cmd_scope_move,
        ("scope", "rename"): _cmd_scope_rename,
        ("scope", "archive"): _cmd_scope_archive,
    }
