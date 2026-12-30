"""Comandos del sustantivo `agents`: caja de herramientas que usan los agentes del vault."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

from tuku import agentic, agentic_core, auto, auto_core, fix, gates, report
from tuku.cli.helpers import Handler, Subparsers, fecha, traducir
from tuku.cli.opciones import Opciones
from tuku.resultado import Resultado


def _cmd_agents_cadences(args: argparse.Namespace) -> int:
    return traducir(agentic.emit_in_vault(args.vault, now=args.now), "tuku agents cadences")


def _cmd_agents_due(args: argparse.Namespace) -> int:
    auto.mark_open()
    return traducir(
        agentic.due_in_vault(args.vault, now=args.now, agente=args.agente),
        "tuku agents due",
    )


def _cmd_agents_take(args: argparse.Namespace) -> int:
    if auto.in_session():
        rejected = Resultado.rechazo("en una sesión automática usa `tuku agents next`.")
        return traducir(rejected, "tuku agents take")
    if opened := auto.start_day(args.vault, now=args.now):
        print(opened + "\n")
    return traducir(
        agentic.take_in_vault(args.vault, level=args.agente, now=args.now),
        "tuku agents take",
    )


def _cmd_agents_next(args: argparse.Namespace) -> int:
    return traducir(auto.next_in_vault(args.vault), "tuku agents next")


def _cmd_agents_done(args: argparse.Namespace) -> int:
    result = auto.done_in_vault(args.vault, now=args.now, level=args.agente, match=args.match)
    return traducir(result, "tuku agents done")


def _cmd_agents_message(args: argparse.Namespace) -> int:
    result = agentic.message_in_vault(
        args.vault,
        sender=args.sender,
        receiver=args.to,
        body=args.body,
        now=args.now,
        later=args.later,
    )
    return traducir(result, "tuku agents message")


def _cmd_agents_gate(args: argparse.Namespace) -> int:
    return traducir(
        gates.gate_in_vault(args.vault, skill=args.skill, now=args.now), "tuku agents gate"
    )


def _cmd_agents_release(args: argparse.Namespace) -> int:
    if args.delay is not None:
        result = auto.delay_in_vault(
            args.vault, level=args.agente, minutes=args.delay, now=args.now
        )
        return traducir(result, "tuku agents release")
    return traducir(
        auto.release_in_vault(args.vault, level=args.agente),
        "tuku agents release",
    )


def _cmd_agents_pulse(args: argparse.Namespace) -> int:
    if args.hook:
        unread = args.hook == "claude" or sys.stdin.isatty()
        payload = "" if unread else sys.stdin.read()
        if output := auto.hook(args.vault, harness=args.hook, payload=payload, now=args.now):
            print(output)
        return 0
    if args.check:
        return traducir(auto.check_in_vault(args.vault), "tuku agents pulse")
    if args.resume:
        return traducir(auto.resume_in_vault(args.vault), "tuku agents pulse")
    return traducir(auto.status_in_vault(args.vault, now=args.now), "tuku agents pulse")


def _cmd_agents_usage(args: argparse.Namespace) -> int:
    result = auto.usage_in_vault(
        args.vault, days=args.days, by_session=args.sessions, now=args.now
    )
    return traducir(result, "tuku agents usage")


def _cmd_agents_work(args: argparse.Namespace) -> int:
    # `args.now` is read once per command, and this one lasts: keep the clock moving.
    offset = args.now - datetime.now()
    auto.Worker(args.vault, lambda: datetime.now() + offset).run()
    return 0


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


def _cmd_assistant_plan(args: argparse.Namespace) -> int:
    return traducir(
        report.plan_in_vault(
            args.vault, period_name=args.period, agent=args.agent, now=args.now
        ),
        "tuku agents plan",
    )


def _cmd_agents_period(args: argparse.Namespace) -> int:
    return traducir(
        agentic.switch_in_vault(
            args.vault,
            name=args.periodo,
            start=args.start,
            until=args.until,
            then=args.then,
            now=args.now,
        ),
        "tuku agents period",
    )


def _cmd_assistant_stylebook_set_periods(args: argparse.Namespace) -> int:
    return traducir(
        agentic.set_periods_in_vault(args.vault, names=args.valores, now=args.now),
        "tuku agents stylebook set-periods",
    )


def registrar(sub: Subparsers) -> dict[tuple[str, str | None], Handler]:
    agents_p = sub.add_parser(
        "agents",
        help="caja de herramientas de los agentes: cadencias, día, períodos y planes",
        description=(
            "Caja de herramientas interna de Tuku a la que acuden los agentes del vault "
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
            "(`al …`) no se emiten aquí. Si existen `tuku/agents/BITACORA.md` y "
            "`tuku/agents/TAREAS.md`, anota en la bitácora cada pendiente que abre o deja "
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
            "`tuku/agents/TAREAS.md` que vencen hoy o antes (`(período: VALOR)` al final del "
            "detalle), toma la última, escribe `period: VALOR` en el frontmatter de "
            "`AHORA.md`, borra la tarea y anota `período: VALOR desde AAAA-MM-DD` en "
            "`tuku/agents/BITACORA.md`. Poda secciones de esa bitácora y archivos de "
            "`tuku/agents/<agente>/bitacora/` con más de 30 días, y borra avisos de "
            "`tuku/agents/PIZARRA.md` con más de 14 días anotándolo en la bitácora. Actualiza "
            "`**Último día procesado:**`, regenera `AHORA.md` y `PENDIENTES.md`, y "
            "muestra el diagnóstico de `tuku/agents/TAREAS.md` (sin agente válido, vencidas, "
            "bloqueadas o sin próximo período futuro). Correrlo otra vez el mismo día no "
            "escribe nada."
        ),
    )
    Opciones(day_p).vault()

    due_p = verbs.add_parser(
        "due",
        help="lista las tareas vencidas y abiertas, agrupadas por agente",
        description=(
            "Lee `tuku/agents/TAREAS.md` (si falta, lo considera vacío) y muestra las filas "
            "`abierta` cuyo `Vence` ya llegó, agrupadas por agente. Una fecha sin hora vence "
            "a la hora `day_starts` del libro. No escribe nada. `--agent` limita la lista a "
            "un agente."
        ),
    )
    Opciones(due_p).vault()
    due_p.add_argument(
        "--agent",
        dest="agente",
        choices=agentic_core.LEVELS,
        default=None,
        metavar="AGENTE",
        help="solo las tareas de este agente",
    )
    # The former name of `--agent`, still accepted.
    due_p.add_argument("--agente", choices=agentic_core.LEVELS, help=argparse.SUPPRESS)

    take_p = verbs.add_parser(
        "take",
        help="marca como `en curso` las tareas vencidas de un agente",
        description=(
            "Lee `tuku/agents/TAREAS.md` y cambia a `en curso` las filas `abierta` de AGENTE "
            "cuyo `Vence` ya llegó. Una fecha sin hora vence a la hora `day_starts` del "
            "libro. Las filas ya `en curso` no se vuelven a tomar. Si es lo primero que corre "
            "en el día, antes hace como `tuku agents day` y `tuku agents cadences`, y lo "
            "anota en `tuku/.runs/day`."
        ),
    )
    take_p.add_argument(
        "agente",
        choices=agentic_core.LEVELS,
        metavar="AGENTE",
        help="agente que toma sus tareas vencidas",
    )
    Opciones(take_p).vault()

    release_p = verbs.add_parser(
        "release",
        help="devuelve a `abierta` las tareas `en curso` de un agente",
        description=(
            "Lee `tuku/agents/TAREAS.md` y devuelve a `abierta` todas las filas `en curso` de "
            "AGENTE, estén vencidas o no. Si no hay ninguna, no escribe nada. Con "
            "`--delay MIN` además mueve su `Vence` a MIN minutos después de ahora."
        ),
    )
    release_p.add_argument(
        "agente",
        choices=agentic_core.LEVELS,
        metavar="AGENTE",
        help="agente cuyas tareas se liberan",
    )
    release_p.add_argument(
        "--delay",
        type=int,
        default=None,
        metavar="MIN",
        help="las devuelve para dentro de MIN minutos",
    )
    Opciones(release_p).vault()

    next_p = verbs.add_parser(
        "next",
        help="entrega a la sesión automática su próxima tarea",
        description=(
            "Solo dentro de una sesión de `tuku agents work`. Marca `en curso` la próxima "
            "tarea de su lista en `tuku/agents/TAREAS.md` y dice qué agente la hace, qué leer "
            "y qué encontró su filtro. No entrega otra hasta cerrar la anterior."
        ),
    )
    Opciones(next_p).vault()

    done_p = verbs.add_parser(
        "done",
        help="cierra una tarea en curso y agenda la próxima",
        description=(
            "Borra la fila de la tarea en `tuku/agents/TAREAS.md` y, si su skill tiene una "
            "cadencia de calendario en `tuku/agents/CADENCIAS_AGENTES.md`, agrega la "
            "siguiente. En una conversación se nombra al agente; si tiene varias en curso, se "
            "elige con `--match`. En una sesión de `tuku agents work` va sin argumentos: "
            "cierra lo que entregó `next` y, con mensajes, avanza `x-tuku-reviewed` en "
            "`tuku/agents/PIZARRA.md`."
        ),
    )
    done_p.add_argument(
        "agente",
        nargs="?",
        choices=agentic_core.LEVELS,
        help="en una conversación, el agente dueño de la tarea",
    )
    done_p.add_argument(
        "--match", default="", help="fragmento de la skill o del detalle de la tarea"
    )
    Opciones(done_p).vault()

    message_p = verbs.add_parser(
        "message",
        help="deja un mensaje en la pizarra, de un agente a otro o al usuario",
        description=(
            "Agrega a `tuku/agents/PIZARRA.md` la línea `- (AAAA-MM-DD HH:MM, DE → PARA) "
            "TEXTO`, con los emojis de los agentes. Sirve para avisar lo visto de paso, "
            "preguntar o encargar algo. Si el mismo texto ya está, no lo repite."
        ),
    )
    message_p.add_argument(
        "--from",
        dest="sender",
        required=True,
        choices=agentic_core.LEVELS,
        help="quién escribe",
    )
    message_p.add_argument(
        "--to",
        required=True,
        choices=(*agentic_core.LEVELS, "usuario"),
        help="a quién va: un agente o `usuario`",
    )
    message_p.add_argument(
        "--later",
        action="store_true",
        help="puede esperar: lo lee con su próxima tarea, a lo más en 3 días, sin abrir "
        "una sesión solo para eso",
    )
    o = Opciones(message_p)
    o.body("el mensaje, en una frase")
    o.vault()

    gate_p = verbs.add_parser(
        "gate",
        help="hace sin LLM la parte fija de una skill y dice si falta juicio",
        description=(
            "Es el filtro que corre antes de abrir una sesión; si no imprime nada, no hace "
            "falta un LLM. `ronda-del-dia` ejecuta `tuku agents day`. `revisar-cadencias` "
            "ejecuta `tuku agents cadences` y agrega a `tuku/agents/TAREAS.md` las filas que "
            "le faltan a `CADENCIAS_AGENTES.md`. `consolidar` (registros de ayer) y `radar` "
            "(lo ocurrido desde el último) solo leen. Cada `SKILL.md` declara el suyo en "
            "`x-tuku-gate`: puede ser cualquier comando que siga esta regla."
        ),
    )
    gate_p.add_argument("skill", choices=tuple(gates.GATES), metavar="SKILL", help="la skill")
    Opciones(gate_p).vault()

    pulse_p = verbs.add_parser(
        "pulse",
        help="trabajo automático de los agentes: estado, prueba y hook",
        description=(
            "Sin opciones muestra si el trabajo automático está activado, cuándo corrió "
            "el hook por última vez y qué espera, sin escribir nada. Con `--hook ARNÉS` es "
            "lo que corre en cada mensaje del usuario, sin LLM; si un agente lo corre a mano "
            "y el arnés no lo había hecho, le encarga arreglar el hook. "
            "El primero de cada día cambia el período si toca y abre lo que traen "
            "los `CADENCIAS.md`, como `tuku agents day` y `tuku agents cadences`, aunque el "
            "trabajo automático esté desactivado. Si está activado, busca "
            "tareas vencidas en `tuku/agents/TAREAS.md` y mensajes nuevos en "
            "`tuku/agents/PIZARRA.md` y, si hay, deja `tuku agents work` en segundo plano. "
            "Agrega la hora a los mensajes que no la tienen y guarda en `x-tuku-reviewed` "
            "hasta dónde leyó cada agente. Se configura en `tuku/agents/auto.toml`."
        ),
    )
    Opciones(pulse_p).vault()
    pulse_mode = pulse_p.add_mutually_exclusive_group()
    pulse_mode.add_argument(
        "--hook",
        choices=auto_core.HARNESSES,
        default=None,
        metavar="ARNÉS",
        help="responde como hook de claude, antigravity o hermes",
    )
    pulse_mode.add_argument(
        "--check",
        action="store_true",
        help="abre una sesión mínima (usa LLM) para comprobar el arnés y su hook",
    )
    pulse_mode.add_argument(
        "--resume", action="store_true", help="quita la pausa que dejó un error al abrir"
    )

    usage_p = verbs.add_parser(
        "usage",
        help="tokens que gastaron las sesiones automáticas, por día",
        description=(
            "Sin LLM. Suma los tokens que informó el arnés al terminar cada sesión de "
            "`tuku agents work`: entrada nueva, entrada leída de la caché y salida. El costo "
            "es la estimación de Claude Code a precio de lista, no un cobro. Guarda una "
            "línea por sesión en `tuku/.runs/usage.jsonl`, que no se poda. No incluye lo que "
            "gasta la conversación con el usuario."
        ),
    )
    usage_p.add_argument(
        "--days",
        type=int,
        default=7,
        metavar="N",
        help="cuántos días sumar, con hoy (por defecto, 7)",
    )
    usage_p.add_argument(
        "--sessions", action="store_true", help="una línea por sesión en vez de por día"
    )
    Opciones(usage_p).vault()

    work_p = verbs.add_parser(
        "work",
        help="hace en segundo plano el trabajo pendiente de los agentes",
        description=(
            "Lo lanza `tuku agents pulse --hook`. Primero cierra sin LLM las tareas cuyo "
            "filtro (`tuku agents gate`) no encuentra nada. Para el resto abre una sola "
            "sesión, que hace en orden lo de todos los agentes con `tuku agents next` y "
            "`tuku agents done`. Comprueba el resultado en `tuku/agents/TAREAS.md` y termina "
            "cuando no queda nada cercano. El registro queda en `tuku/.runs/` por 7 días."
        ),
    )
    Opciones(work_p).vault()

    plan_p = verbs.add_parser(
        "plan",
        help="escribe el borrador del plan del período que empieza en reportes/",
        description=(
            "Sin LLM y sin git. Escribe el capítulo `Plan` de "
            "`reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md`, el mismo archivo "
            "donde después se "
            "escribe "
            "el reporte a mano, con lo que quedó atrasado "
            "del anterior; la intención, lo que no entra y las señales a vigilar quedan como "
            "`Por redactar.`. Sin `--period` planea el período en curso de `AHORA.md`; su fin "
            "es el día antes de la siguiente tarea de período, o `window_days` días si no hay "
            "ninguna. Si el capítulo `Plan` ya existe no lo toca. Al crear el archivo "
            "escribe `generated` y `x-tuku-authors` con `agent:AGENTE` (`estratega` por "
            "defecto). Abre una vez el pendiente "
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
    plan_p.add_argument(
        "--agent",
        choices=agentic_core.LEVELS,
        default="estratega",
        metavar="AGENTE",
        help=(
            "agente que genera el plan; escribe `generated` y `x-tuku-authors` con "
            "`agent:AGENTE` al crear el archivo (por defecto, `estratega`)"
        ),
    )

    log_p = verbs.add_parser(
        "log",
        help="anota una línea en la bitácora de los agentes",
        description=(
            "Agrega a `tuku/agents/BITACORA.md`, bajo `## AAAA-MM-DD` de hoy, la línea "
            "`- (HH:MM) TEXTO`, y crea el archivo y la sección si faltan. Si la misma "
            "línea ya está bajo hoy, no la repite."
        ),
    )
    o = Opciones(log_p)
    o.body("lo que corrió, falló o sorprendió")
    o.vault()

    period_p = verbs.add_parser(
        "period",
        help="anota un cambio de período: vacaciones, turno, descanso",
        description=(
            "Escribe en `tuku/agents/TAREAS.md` la tarea que inicia PERÍODO el día `--from` "
            "(hoy por defecto) y, con `--until`, su último día, la que abre el que sigue al "
            "día siguiente: `--then`, o el que toca según las tareas ya escritas, el ritmo "
            "semanal (`period_starts`) o el período en curso. Reemplaza las tareas de "
            "período que caían en esos días. Si empieza hoy o antes, además hace como "
            "`tuku agents day`: cambia el `period` de `AHORA.md` y abre lo que traen las "
            "cadencias `al entrar en …`."
        ),
    )
    period_p.add_argument("periodo", metavar="PERÍODO", help="uno de `periods` del libro")
    period_p.add_argument(
        "--from", dest="start", type=fecha, default=None, metavar="FECHA", help="AAAA-MM-DD"
    )
    period_p.add_argument(
        "--until", type=fecha, default=None, metavar="FECHA", help="último día: AAAA-MM-DD"
    )
    period_p.add_argument("--then", default=None, metavar="PERÍODO", help="el que sigue")
    Opciones(period_p).vault()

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
            "vacíos, repetidos y un bloque que no quede legible. Con `NOMBRE=DÍA` "
            '(`"semana laboral=lunes"`) escribe además `period_starts`, el ritmo semanal; '
            "sin ningún día, el ritmo se queda si sus períodos siguen. Avisa si el "
            "período en curso "
            "de `AHORA.md` o una tarea de período abierta ya no están en la lista."
        ),
    )
    periods_p.add_argument(
        "valores",
        metavar="VALOR",
        nargs="+",
        help="un período por argumento, con `=DÍA` si empieza un día fijo "
        '(`"fin de semana=sábado"`)',
    )
    Opciones(periods_p).vault()

    link_p = verbs.add_parser(
        "link",
        help="corrige un link roto en un archivo o lo marca como (link roto)",
        description=(
            "Reescribe o desmonta un link roto en cualquier `.md` del vault (incluido "
            "`reportes/bitacoras/`), conservando la fecha de modificación. Con `--to RUTA` "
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
        ("agents", "due"): _cmd_agents_due,
        ("agents", "take"): _cmd_agents_take,
        ("agents", "release"): _cmd_agents_release,
        ("agents", "next"): _cmd_agents_next,
        ("agents", "done"): _cmd_agents_done,
        ("agents", "message"): _cmd_agents_message,
        ("agents", "gate"): _cmd_agents_gate,
        ("agents", "period"): _cmd_agents_period,
        ("agents", "pulse"): _cmd_agents_pulse,
        ("agents", "usage"): _cmd_agents_usage,
        ("agents", "work"): _cmd_agents_work,
        ("agents", "link"): _cmd_agents_link,
        ("agents", "plan"): _cmd_assistant_plan,
        ("agents", "log"): _cmd_assistant_log,
        ("agents", "stylebook set-periods"): _cmd_assistant_stylebook_set_periods,
    }
