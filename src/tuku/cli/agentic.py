"""Comandos del sustantivo `agents`: caja de herramientas que usan los agentes del vault."""

from __future__ import annotations

import argparse

from tuku import agentic, fix, report
from tuku.cli.helpers import Handler, Subparsers, traducir
from tuku.cli.opciones import Opciones
from tuku.config import REPORTES_VALIDOS


def _cmd_agents_cadences(args: argparse.Namespace) -> int:
    return traducir(agentic.emit_in_vault(args.vault, now=args.now), "tuku agents cadences")


def _cmd_agents_link(args: argparse.Namespace) -> int:
    return traducir(
        fix.repair_link(
            args.vault,
            file_rel=args.archivo,
            target=args.destino,
            to=args.to,
            broken=args.broken,
        ),
        "tuku agents link",
    )


def _cmd_assistant_day(args: argparse.Namespace) -> int:
    return traducir(agentic.day_in_vault(args.vault, now=args.now), "tuku agents day")


def _cmd_assistant_log(args: argparse.Namespace) -> int:
    return traducir(
        agentic.log_in_vault(args.vault, body=args.body, now=args.now),
        "tuku agents log",
    )


def _cmd_assistant_report(args: argparse.Namespace) -> int:
    return traducir(
        report.write_in_vault(
            args.vault,
            start=args.start,
            end=args.end,
            period_name=args.period,
            now=args.now,
            level=args.report_level,
            ref=args.ref,
        ),
        "tuku agents report",
    )


def _cmd_assistant_plan(args: argparse.Namespace) -> int:
    return traducir(
        report.plan_in_vault(args.vault, period_name=args.period, now=args.now),
        "tuku agents plan",
    )


def _cmd_assistant_stylebook_set_periods(args: argparse.Namespace) -> int:
    return traducir(
        agentic.set_periods_in_vault(args.vault, names=args.valores, now=args.now),
        "tuku agents stylebook set-periods",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    agents_p = sub.add_parser(
        "agents",
        help="caja de herramientas de los agentes: cadencias, día, períodos y reportes",
        description=(
            "Caja de herramientas interna de TUKU a la que acuden los agentes del vault "
            "para operar sobre archivos protegidos. También se puede correr a mano."
        ),
    )
    verbs = agents_p.add_subparsers(dest="verb", required=True)

    cadences_p = verbs.add_parser(
        "cadences",
        help="emite los pendientes de las cadencias por ámbito en la ventana",
        description=(
            "Lee los `CADENCIAS.md` de los ámbitos vivos (`ambitos/`, sin archivados). "
            "Por cada cadencia de calendario con `Emite: pendiente con fecha`, abre como "
            "`tuku todo open --due` cada ocurrencia que cae entre hoy y `window_days` "
            "días más, y deja en `**Emitida hasta:**` el último día revisado, de modo que "
            "correrlo otra vez no abre nada. Una cadencia sin cursor parte hoy: nada se "
            "emite hacia atrás. Si el pendiente de la ocurrencia anterior sigue abierto, "
            "la cadencia espera: lo reemplaza o lo acumula quien la lee. Las de evento "
            "(`al …`) no se emiten aquí. Si existen `agents/BITACORA.md` y "
            "`agents/TAREAS.md`, anota en la bitácora cada pendiente que abre o deja "
            "esperando y, por cada cadencia que espera, abre la tarea `decidir qué hacer "
            "con el pendiente anterior de <cadencia>`; no crea esos archivos."
        ),
    )
    Opciones(cadences_p).vault()

    day_p = verbs.add_parser(
        "day",
        help="ronda del día: período, podas (30d/14d), cursor, vistas y diagnóstico",
        description=(
            "Procesa el día de hoy de forma determinista, sin LLM y sin git. Antes de la "
            "hora `day_starts` de los Valores del libro (06:00 por defecto) el día no "
            "empieza: lo dice y no escribe nada. Si hay tareas de período en "
            "`agents/TAREAS.md` que vencen hoy o antes (`(período: VALOR)` al final del "
            "detalle), toma la última, escribe `period: VALOR` en el frontmatter de "
            "`AHORA.md`, borra la tarea y anota `período: VALOR desde AAAA-MM-DD` en "
            "`agents/BITACORA.md`. Poda secciones de `agents/BITACORA.md` y archivos de "
            "`agents/<agente>/bitacora/` con más de 30 días, y borra avisos de "
            "`agents/PIZARRA.md` con más de 14 días anotándolo en la bitácora. Actualiza "
            "`**Último día procesado:**`, regenera `AHORA.md` y `PENDIENTES.md`, y "
            "muestra el diagnóstico de `agents/TAREAS.md` (sin agente válido, vencidas, "
            "bloqueadas o sin próximo período futuro). Correrlo otra vez el mismo día no "
            "escribe nada."
        ),
    )
    Opciones(day_p).vault()

    report_p = verbs.add_parser(
        "report",
        help="escribe el esqueleto del reporte de un período en reportes/",
        description=(
            "Sin LLM y sin git. Escribe `reportes/AAAA-MM-DD-<período>.md` (la fecha es el día "
            "en que el período empezó) con `type: Report` y los capítulos `TL;DR`, `Plan`, "
            "`Intenciones`, `Desglose por ámbito`, `Emergentes` y `Wins y Señales`. Sin "
            "opciones reporta el último período cerrado de `agents/BITACORA.md`, donde "
            "`tuku agents day` anota `período: X desde FECHA`; con `--from` y `--to`, ese "
            "rango (`--to` es hoy si falta). `Desglose por ámbito` se llena solo: por cada "
            "ámbito, los registros del rango de `AHORA.md` y `bitacoras/` con sus enlaces, las "
            "señales (`**Señal:**`), los pendientes cerrados (los wins), los abiertos y los "
            "atrasados de `PENDIENTES.md`. `Wins y Señales` lleva una línea por ámbito con "
            "actividad. `TL;DR`, `Intenciones` y `Emergentes` quedan como `Por redactar.` para "
            "el agente. Volver a correrlo rehace solo los dos capítulos derivados y deja lo "
            "redactado. Abre una vez el pendiente `revisar el reporte del período X (desde "
            "AAAA-MM-DD)`, con el ámbito por defecto: el cierre va al revés, primero el "
            "reporte y después la revisión. Rechaza si el vault no tiene ni período ni rango. "
            "Con `--level mes|trimestre|año` escribe en cambio el reporte de una unidad de "
            "calendario: `reportes/2026-12.md`, `reportes/2026-T4.md` o `reportes/2026.md`, "
            "con "
            "`type: Report`, `level`, `from` y `to`. Resume los reportes del nivel inferior "
            "que `reports` pide (período, mes o trimestre) cuyo `from` cae en el rango: en "
            "`Reportes incluidos`, uno por reporte, enlazado, con su `TL;DR` y sus `Wins y "
            "Señales` o `Lecciones` si ya están redactados, y en `Sin reporte` los que faltan. "
            "`TL;DR` y `Lecciones` quedan como `Por redactar.`. `--for 2026-T4` (o `2026`, "
            "`2026-12`) elige la unidad; sin él, la última terminada. Idempotente, rehace solo "
            "los dos capítulos derivados, y abre una vez el pendiente `revisar el reporte del "
            "trimestre 2026-T4`."
        ),
    )
    ro = Opciones(report_p)
    ro.vault()
    report_p.add_argument(
        "--level",
        dest="report_level",
        choices=REPORTES_VALIDOS,
        default="período",
        help="el nivel del reporte: `período` (por defecto) o una unidad de calendario",
    )
    report_p.add_argument(
        "--for",
        dest="ref",
        metavar="UNIDAD",
        default=None,
        help="la unidad: `2026-12`, `2026-T4` o `2026`; sin ella, la última terminada",
    )
    report_p.add_argument(
        "--from",
        dest="start",
        metavar="AAAA-MM-DD",
        default=None,
        help="primer día del rango; por defecto, el inicio del último período cerrado",
    )
    report_p.add_argument(
        "--to",
        dest="end",
        metavar="AAAA-MM-DD",
        default=None,
        help="último día del rango; hoy si hay `--from` y falta",
    )
    report_p.add_argument(
        "--period",
        metavar="VALOR",
        default=None,
        help="el período reportado, de `periods`; por defecto, el que dice la bitácora",
    )

    plan_p = verbs.add_parser(
        "plan",
        help="escribe el borrador del plan del período que empieza en reportes/",
        description=(
            "Sin LLM y sin git. Escribe el capítulo `Plan` de "
            "`reportes/AAAA-MM-DD-<período>.md`, "
            "el mismo archivo que después recibe el reporte, con los pendientes abiertos con "
            "fecha dentro del período, las cadencias que emiten en él y lo que quedó atrasado "
            "del anterior; la intención, lo que no entra y las señales a vigilar quedan como "
            "`Por redactar.`. Sin `--period` planea el período en curso de `AHORA.md`; su fin "
            "es el día antes de la siguiente tarea de período, o `window_days` días si no hay "
            "ninguna. Si el capítulo `Plan` ya existe no lo toca. Abre una vez el pendiente "
            "`revisar el plan del período X (desde AAAA-MM-DD)`, con el ámbito por defecto."
        ),
    )
    po = Opciones(plan_p)
    po.vault()
    plan_p.add_argument(
        "--period",
        metavar="VALOR",
        default=None,
        help="el período a planear, de `periods`; por defecto, el que está en curso",
    )

    log_p = verbs.add_parser(
        "log",
        help="anota una línea en la bitácora de los agentes",
        description=(
            "Agrega a `agents/BITACORA.md`, bajo `## AAAA-MM-DD` de hoy, la línea "
            "`- (HH:MM) TEXTO`, y crea el archivo y la sección si faltan. Si la misma "
            "línea ya está bajo hoy, no la repite."
        ),
    )
    o = Opciones(log_p)
    o.body("lo que corrió, falló o sorprendió")
    o.vault()

    stylebook_p = verbs.add_parser(
        "stylebook",
        help="cambios del libro de estilo que hace el asistente",
        description=(
            "Todo cambio que el asistente hace en `LIBRO-DE-ESTILO.md` pasa por aquí, para "
            "poder enganchar hooks. Cada uno conserva el resto del libro y comprueba que "
            "`## Valores` siga siendo YAML válido."
        ),
    )
    stylebook_actions = stylebook_p.add_subparsers(dest="subverb", required=True)
    periods_p = stylebook_actions.add_parser(
        "set-periods",
        help="fija el vocabulario de períodos del libro",
        description=(
            "Escribe `periods: [VALOR, …]` en el bloque YAML de `## Valores` de "
            "`LIBRO-DE-ESTILO.md`: reemplaza la línea si existe (con su comentario) y si no la "
            "agrega al final del bloque. Los demás valores quedan como estaban. Rechaza "
            "vacíos, repetidos y un bloque que no quede legible. Avisa si el período en curso "
            "de `AHORA.md` o una tarea de período abierta ya no están en la lista."
        ),
    )
    periods_p.add_argument(
        "valores",
        metavar="VALOR",
        nargs="+",
        help='los períodos, uno por argumento (`"fin de semana"` va entre comillas)',
    )
    Opciones(periods_p).vault()

    link_p = verbs.add_parser(
        "link",
        help="corrige un link roto en un archivo o lo marca como (link roto)",
        description=(
            "Reescribe o desmonta un link roto en cualquier `.md` del vault (incluido "
            "`bitacoras/`), conservando la fecha de modificación. Con `--to RUTA` "
            "valida que el destino exista y calcula la ruta relativa; con `--broken` "
            'reemplaza el link por `"Título" (link roto)`.'
        ),
    )
    link_p.add_argument("archivo", metavar="ARCHIVO", help="archivo relativo al vault")
    link_p.add_argument(
        "destino", metavar="DESTINO", help="destino roto del link o wikilink original"
    )
    accion = link_p.add_mutually_exclusive_group(required=True)
    accion.add_argument(
        "--to", metavar="RUTA", default=None, help="ruta nueva relativa al vault"
    )
    accion.add_argument(
        "--broken", action="store_true", help='reemplaza el link por `"Título" (link roto)`'
    )
    Opciones(link_p).vault()

    return {
        ("agents", "cadences"): _cmd_agents_cadences,
        ("agents", "day"): _cmd_assistant_day,
        ("agents", "link"): _cmd_agents_link,
        ("agents", "report"): _cmd_assistant_report,
        ("agents", "plan"): _cmd_assistant_plan,
        ("agents", "log"): _cmd_assistant_log,
        ("agents", "stylebook set-periods"): _cmd_assistant_stylebook_set_periods,
    }
