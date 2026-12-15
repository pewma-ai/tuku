"""Comandos del sustantivo `assistant`: lo que el asistente corre y también se corre a mano."""

from __future__ import annotations

import argparse
import sys

from tuku import assistant, report
from tuku.assistant_core import LEVELS, MAX_ATTEMPTS, STATES
from tuku.cli.helpers import USO, Handler, Subparsers, traducir
from tuku.cli.opciones import Opciones, cuerpo_de_registro
from tuku.config import REPORTES_VALIDOS
from tuku.learned_core import MARKS, STATUSES


def _cmd_assistant_cadence_emit(args: argparse.Namespace) -> int:
    return traducir(
        assistant.emit_in_vault(args.vault, now=args.now), "tuku assistant cadence emit"
    )


def _cmd_assistant_day(args: argparse.Namespace) -> int:
    return traducir(assistant.day_in_vault(args.vault, now=args.now), "tuku assistant day")


def _cmd_assistant_log(args: argparse.Namespace) -> int:
    return traducir(
        assistant.log_in_vault(args.vault, body=args.body, ask=args.ask, now=args.now),
        "tuku assistant log",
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
        "tuku assistant report",
    )


def _cmd_assistant_learn(args: argparse.Namespace) -> int:
    if not args.body:
        print(
            "tuku assistant learn: falta `--body`: la regla que infieres, en una línea. "
            'Con `--evidence "AAAA-MM-DD: registro"` por cada registro que la sostiene; '
            "`learn list` y `learn mark` leen y marcan las ya anotadas.",
            file=sys.stderr,
        )
        return USO
    return traducir(
        assistant.learn_in_vault(
            args.vault,
            body=args.body,
            evidence=args.evidence or [],
            topic=args.topic,
            now=args.now,
        ),
        "tuku assistant learn",
    )


def _cmd_assistant_learn_list(args: argparse.Namespace) -> int:
    return traducir(
        assistant.learn_list_in_vault(args.vault, status=args.status),
        "tuku assistant learn list",
    )


def _cmd_assistant_learn_mark(args: argparse.Namespace) -> int:
    return traducir(
        assistant.learn_mark_in_vault(
            args.vault, text=args.texto, status=args.status, now=args.now
        ),
        "tuku assistant learn mark",
    )


def _cmd_assistant_plan(args: argparse.Namespace) -> int:
    return traducir(
        report.plan_in_vault(args.vault, period_name=args.period, now=args.now),
        "tuku assistant plan",
    )


def _cmd_assistant_task_open(args: argparse.Namespace) -> int:
    return traducir(
        assistant.open_task_in_vault(
            args.vault,
            detail=args.body,
            due=args.due.celda(),
            level=args.level,
            now=args.now,
            period_name=args.period,
        ),
        "tuku assistant task open",
    )


def _cmd_assistant_task_update(args: argparse.Namespace) -> int:
    return traducir(
        assistant.update_task_in_vault(
            args.vault,
            detail=args.texto,
            status=args.status,
            attempts=args.attempts,
            due=args.due.celda(),
            now=args.now,
        ),
        "tuku assistant task update",
    )


def _cmd_assistant_stylebook_set_periods(args: argparse.Namespace) -> int:
    return traducir(
        assistant.set_periods_in_vault(args.vault, names=args.valores, now=args.now),
        "tuku assistant stylebook set-periods",
    )


def _cmd_assistant_task_close(args: argparse.Namespace) -> int:
    return traducir(
        assistant.close_task_in_vault(
            args.vault, detail=args.texto, reason=args.reason, now=args.now
        ),
        "tuku assistant task close",
    )


def _cmd_assistant_task_list(args: argparse.Namespace) -> int:
    return traducir(assistant.list_tasks_in_vault(args.vault), "tuku assistant task list")


def _cmd_assistant_task_next(args: argparse.Namespace) -> int:
    return traducir(
        assistant.next_task_in_vault(args.vault, now=args.now), "tuku assistant task next"
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    assistant_p = sub.add_parser(
        "assistant",
        help="lo que hace el asistente: cadencias, tareas, períodos y reportes",
        description=(
            "La operación del asistente del vault. Cada pieza es un comando que el "
            "asistente corre solo y que también se corre a mano. Solo lo nombra "
            "`agentes/AGENTS.md`."
        ),
    )
    verbs = assistant_p.add_subparsers(dest="verb", required=True)

    cadence_p = verbs.add_parser(
        "cadence",
        help="cadencias: reglas que abren un pendiente con fecha cada cierto tiempo",
        description="Las cadencias viven en `CADENCIAS.md` de `agentes/` y de cada ámbito.",
    )
    actions = cadence_p.add_subparsers(dest="subverb", required=True)
    emit_p = actions.add_parser(
        "emit",
        help="abre los pendientes de las cadencias que caen en la ventana",
        description=(
            "Lee los `CADENCIAS.md` de `agentes/` y de los ámbitos vivos. Por cada "
            "cadencia de calendario con `Emite: pendiente con fecha`, abre como "
            "`tuku todo open --due` cada ocurrencia que cae entre hoy y `window_days` "
            "días más, y deja en `**Emitida hasta:**` el último día revisado, de modo que "
            "correrlo otra vez no abre nada. Una cadencia sin cursor parte hoy: nada se "
            "emite hacia atrás. Si el pendiente de la ocurrencia anterior sigue abierto, "
            "la cadencia espera: lo reemplaza o lo acumula quien la lee. Las de evento "
            "(`al …`) no se emiten aquí. Si existen `agentes/BITACORA.md` y "
            "`agentes/TAREAS.md`, anota en la bitácora cada pendiente que abre o deja "
            "esperando y, por cada cadencia que espera, abre la tarea `decidir qué hacer "
            "con el pendiente anterior de <cadencia>`; no crea esos archivos."
        ),
    )
    Opciones(emit_p).vault()

    day_p = verbs.add_parser(
        "day",
        help="el tick del día: archiva, emite las cadencias y anota en la bitácora",
        description=(
            "Procesa el día de hoy, sin LLM y sin git. Antes de la hora `day_starts` de los "
            "Valores del libro (06:00 por defecto) el día no empieza: lo dice y no escribe "
            "nada. Después archiva `AHORA.md` como cualquier comando que escribe, abre los "
            "pendientes de las cadencias como `tuku assistant cadence emit`, rehace las "
            "vistas, anota en `agentes/BITACORA.md`, bajo `## AAAA-MM-DD`, cada pendiente "
            "que abrió o dejó esperando, y deja el día en `**Último día procesado:**`, arriba "
            "de esa bitácora. Si la ocurrencia anterior de una cadencia sigue abierta anota "
            "`no se completó …` y abre en `agentes/TAREAS.md` la tarea `decidir qué hacer "
            "con el pendiente anterior de <cadencia>`, del asistente, que vence hoy. "
            "Si el cursor "
            "está a dos o más días de hoy (TUKU durmió), no emite lo atrasado: procesa solo "
            "hoy, anota con `- [ ]` cuántos días no corrieron y abre la tarea `preguntar "
            "cuánto ponerse al día`. Sin cursor es la primera vez y nada está atrasado. "
            "Aplica el período: busca en `agentes/TAREAS.md` las tareas de período que "
            "vencen hoy o antes (`(período: VALOR)` al final del detalle), toma la última, "
            "escribe `period: VALOR` en el frontmatter de `AHORA.md`, anota en la bitácora "
            "`período: VALOR desde AAAA-MM-DD` y cierra la tarea. Al cambiar de período "
            "abre también los pendientes de las cadencias de evento de ese período "
            "(`Cuándo: al entrar en VALOR`, o `al entrar en VALOR, el jueves del período`). "
            "Sin tarea de período y si `AHORA.md` ya tiene `period`, lo conserva y abre la "
            "tarea `decidir el período de hoy` (del estratega, vence hoy), salvo que otra "
            "tarea "
            "de período futura ya diga cuándo cambia. "
            "Crea `agentes/TAREAS.md` y `agentes/BITACORA.md` si faltan. Correrlo otra "
            "vez el mismo día no cambia nada."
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
            "opciones reporta el último período cerrado de `agentes/BITACORA.md`, donde "
            "`tuku assistant day` anota `período: X desde FECHA`; con `--from` y `--to`, ese "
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

    learn_p = verbs.add_parser(
        "learn",
        help="anota lo que el asistente infiere del autor, con su evidencia",
        description=(
            "Agrega a `agentes/APRENDIDO.md` una inferencia: una sección con la regla en una "
            "línea (`--body`), `Estado: propuesta`, el `Tema:` si se da y la lista "
            "`Evidencia:` con una línea `- AAAA-MM-DD: registro` por cada `--evidence`. Una "
            "inferencia sin evidencia se rechaza. Idempotente por texto: si ya estaba, solo "
            "suma la evidencia nueva. Anota en `agentes/BITACORA.md` lo que hizo y crea los "
            "archivos si faltan. `learn list` imprime las inferencias y `learn mark` cambia el "
            "estado de una. `tuku context learned` las trae con su evidencia. En un `learn "
            "list` o `learn mark`, `--vault` va después del verbo."
        ),
    )
    lo = Opciones(learn_p)
    lo.body("la regla que infieres, en una línea", requerido=False)
    lo.vault()
    learn_p.add_argument(
        "--evidence",
        action="append",
        metavar="AAAA-MM-DD: REGISTRO",
        type=cuerpo_de_registro,
        help="un registro que la sostiene, con su fecha; una vez por registro",
    )
    learn_p.add_argument(
        "--topic", metavar="TEMA", default=None, help="de qué trata, en una palabra"
    )
    learn_actions = learn_p.add_subparsers(dest="subverb", required=False)
    learn_list_p = learn_actions.add_parser(
        "list",
        help="lista las inferencias de agentes/APRENDIDO.md",
        description=(
            "Imprime una línea por inferencia, con su estado, su evidencia y su tema, en el "
            "orden del archivo; con `--status`, solo las de ese estado. No escribe."
        ),
    )
    learn_list_p.add_argument(
        "--status", choices=STATUSES, default=None, help="solo las inferencias de este estado"
    )
    Opciones(learn_list_p).vault()
    learn_mark_p = learn_actions.add_parser(
        "mark",
        help="cambia el estado de una inferencia",
        description=(
            "Cambia el `Estado:` de la inferencia cuyo texto coincide palabra por palabra, o "
            "que contiene el fragmento dado si solo una lo contiene. `--status ofrecida` deja "
            "además en `agentes/BITACORA.md` la línea `- [ ] preguntar al autor si es así: "
            "«…»`, que el agente que conversa le pregunta en su próxima sesión; `aceptada` y "
            "`descartada` registran su respuesta. Repetir el cambio no hace nada."
        ),
    )
    learn_mark_p.add_argument(
        "texto", metavar="TEXTO", type=cuerpo_de_registro, help="la inferencia, o un fragmento"
    )
    learn_mark_p.add_argument(
        "--status", choices=MARKS, required=True, help="el estado nuevo de la inferencia"
    )
    Opciones(learn_mark_p).vault()

    log_p = verbs.add_parser(
        "log",
        help="anota una línea en la bitácora del asistente",
        description=(
            "Agrega a `agentes/BITACORA.md`, bajo `## AAAA-MM-DD` de hoy, la línea "
            "`- (HH:MM) TEXTO`, y crea el archivo y la sección si faltan. Con `--ask` la "
            "línea es `- [ ] (HH:MM) TEXTO`: lo que el asistente necesita del autor, hasta "
            "que él lo tacha. Si la misma línea ya está bajo hoy, no la repite."
        ),
    )
    o = Opciones(log_p)
    o.body("lo que corrió, falló o sorprendió, o lo que necesita del autor")
    o.vault()
    log_p.add_argument(
        "--ask", action="store_true", help="lo anota como `- [ ]`: necesita al autor"
    )

    task_p = verbs.add_parser(
        "task",
        help="tareas del asistente: su plan de trabajo en agentes/TAREAS.md",
        description=(
            "Una tarea es trabajo del equipo, no un compromiso del autor: una fila de "
            "`agentes/TAREAS.md`, con `Estado` (abierta, en curso, bloqueada), `Vence`, "
            "`Agente` (asistente, conserje, contralor, estratega, escriba, cuñado), "
            "`Intentos` y `Detalle`. Una tarea "
            "hecha sale de la tabla y queda en `agentes/BITACORA.md`."
        ),
    )
    task_actions = task_p.add_subparsers(dest="subverb", required=True)

    open_p = task_actions.add_parser(
        "open",
        help="abre una tarea: una fila en agentes/TAREAS.md",
        description=(
            "Agrega al final de la tabla de `agentes/TAREAS.md` la fila "
            "`| abierta | VENCE | AGENTE | 0 | DETALLE |`, y crea el archivo si falta. "
            "`--due` es cuándo vence (hoy por defecto) y `--level`, qué agente la hace "
            "(el conserje por defecto). Si ya hay una tarea con el mismo detalle, "
            "no la repite. "
            "Con `--period` es una tarea de período: el detalle termina en "
            "`(período: VALOR)` y vence el día en que ese período empieza (`--due`, sin "
            "hora); `tuku assistant day` la aplica ese día. VALOR debe estar en `periods` de "
            "los Valores del libro. Otra tarea del mismo período y día es la misma; una de "
            "otro período para ese día se reemplaza, porque manda la última."
        ),
    )
    o = Opciones(open_p)
    o.body("el texto de la tarea, en infinitivo")
    o.vault()
    o.due()
    open_p.add_argument(
        "--level",
        choices=LEVELS,
        default="conserje",
        help="el agente que la hace; por defecto, el conserje",
    )
    open_p.add_argument(
        "--period",
        metavar="VALOR",
        default=None,
        help="tarea de período: el período que empieza el día de `--due`, de `periods`",
    )

    update_p = task_actions.add_parser(
        "update",
        help="cambia el estado, los intentos o el vencimiento de una tarea",
        description=(
            "Cambia en `agentes/TAREAS.md` la fila cuyo detalle coincide palabra por "
            "palabra: `--status` (abierta, en curso o bloqueada), `--attempts` (los "
            "intentos fallidos, en total) o `--due` (el nuevo `Vence`). Con "
            f"{MAX_ATTEMPTS} intentos la tarea pasa a `bloqueada`, `task next` la omite y "
            "queda en `agentes/BITACORA.md` como `- [ ]` para el autor. Repetir el mismo "
            "cambio no hace nada."
        ),
    )
    update_p.add_argument(
        "texto",
        metavar="TEXTO",
        type=cuerpo_de_registro,
        help="el detalle de la tarea a cambiar",
    )
    update_p.add_argument(
        "--status", choices=STATES, default=None, help="el estado nuevo de la tarea"
    )
    update_p.add_argument(
        "--attempts",
        type=int,
        default=None,
        metavar="N",
        help=f"los intentos fallidos en total; con {MAX_ATTEMPTS} queda bloqueada",
    )
    uo = Opciones(update_p)
    uo.vault()
    uo.due()

    close_p = task_actions.add_parser(
        "close",
        help="cierra una tarea: la fila sale de la tabla y queda en la bitácora",
        description=(
            "Borra de `agentes/TAREAS.md` la fila cuyo detalle coincide palabra por "
            "palabra y anota en `agentes/BITACORA.md`, bajo el día de hoy, la línea "
            "`- (HH:MM) tarea cerrada: DETALLE. RAZÓN`. Si la tarea ya estaba cerrada, no "
            "repite nada. Si ninguna fila coincide ni se cerró antes, lo rechaza y lista "
            "las abiertas."
        ),
    )
    close_p.add_argument(
        "texto",
        metavar="TEXTO",
        type=cuerpo_de_registro,
        help="el detalle de la tarea a cerrar",
    )
    close_p.add_argument(
        "--reason",
        default="",
        type=lambda v: cuerpo_de_registro(v) if v.strip() else "",
        help="qué pasó, si hay algo que contar; va en la línea de la bitácora",
    )
    Opciones(close_p).vault()

    list_p = task_actions.add_parser(
        "list",
        help="lista las tareas de agentes/TAREAS.md",
        description=(
            "Lee la tabla de `agentes/TAREAS.md` e imprime una línea por tarea, en el "
            "orden del archivo. No escribe."
        ),
    )
    Opciones(list_p).vault()

    next_p = task_actions.add_parser(
        "next",
        help="la primera tarea abierta y vencida; el código dice si hay una",
        description=(
            "Lee `agentes/TAREAS.md` e imprime la primera tarea en estado `abierta` cuyo "
            "`Vence` llegó, ordenadas por `Vence` y luego por su lugar en el archivo. Sale con "
            "código 0 si hay una. Si no hay ninguna lo dice por `stdout` y sale con código 1, "
            "sin que sea un error: un cron lo usa para decidir si lanza el modo agéntico. "
            "No escribe."
        ),
    )
    Opciones(next_p).vault()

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

    return {
        ("assistant", "cadence emit"): _cmd_assistant_cadence_emit,
        ("assistant", "day"): _cmd_assistant_day,
        ("assistant", "report"): _cmd_assistant_report,
        ("assistant", "plan"): _cmd_assistant_plan,
        ("assistant", "learn"): _cmd_assistant_learn,
        ("assistant", "learn list"): _cmd_assistant_learn_list,
        ("assistant", "learn mark"): _cmd_assistant_learn_mark,
        ("assistant", "log"): _cmd_assistant_log,
        ("assistant", "task open"): _cmd_assistant_task_open,
        ("assistant", "task close"): _cmd_assistant_task_close,
        ("assistant", "task update"): _cmd_assistant_task_update,
        ("assistant", "stylebook set-periods"): _cmd_assistant_stylebook_set_periods,
        ("assistant", "task list"): _cmd_assistant_task_list,
        ("assistant", "task next"): _cmd_assistant_task_next,
    }
