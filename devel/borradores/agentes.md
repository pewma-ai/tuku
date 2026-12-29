---
type: "Draft"
title: "El equipo de agentes"
description: "Cómo debería funcionar el equipo, cómo funciona hoy y cómo se llegó hasta aquí."
status: "borrador"
Created: "2026-12-14"
Updated: "2026-12-29"
related: ["../../docs/tuku.md", "../../template/vanilla/tuku/agents/GUIA_DE_AGENTES.md", "../../src/tuku/auto.py"]
---

# El equipo de agentes

## Cómo debería funcionar

La persona conversa con un solo agente y el resto trabaja sin que lo pida. Cada uno tiene un oficio y deja escrito lo que encuentra: el vault es la memoria del equipo, así que cualquier agente, o cualquier modelo que lo reemplace, retoma desde los archivos.

Los agentes se hablan por archivos, nunca de sesión a sesión: una tarea es una fila, un aviso es una línea en la pizarra. Solo uno lanza a los demás, para evitar cascadas. Lo que tiene una sola respuesta lo hace `tuku`, sin modelo; el modelo entra cuando hace falta juicio, y gasta lo menos posible.

El equipo puede equivocarse sin hacer daño: lo que escribe se puede deshacer, respeta lo que la persona está editando y pregunta antes de un cambio grande.

A futuro, un colega que corre en paralelo asocia ideas y deja en la pizarra las que se reactivan. Es un proyecto aparte, Peuma.

## Cómo funciona hoy

La [guía de agentes](../../template/vanilla/tuku/agents/GUIA_DE_AGENTES.md) presenta a los seis agentes y sus skills, y [`docs/tuku.md`](../../docs/tuku.md) los comandos.

| Pieza | Qué hace |
| --- | --- |
| `tuku/agents/TAREAS.md` | La cola: una fila por tarea, con agente y vencimiento. `take`, `done` y `release` la mueven |
| `tuku/agents/PIZARRA.md` | Mensajes entre agentes y a la persona (`tuku agents message`) |
| `tuku/agents/BITACORA.md` | Lo que hizo cada uno (`tuku agents log`) |
| `tuku agents pulse --hook` | Corre con cada mensaje de la persona, sin modelo. El primero del día cambia el período y abre las cadencias |
| `tuku agents work` | Si hay algo vencido, una sola sesión en segundo plano hace en orden lo de todos |
| `tuku agents gate` | El filtro de una skill, sin modelo: si no hay nada que juzgar, no se abre sesión |
| `tuku/agents/auto.toml` | Encendido, arnés (`claude`, `antigravity`, `hermes`), modelo y topes: 24 sesiones al día y 20 minutos por tarea |

El trabajo de fondo viene apagado; sin él, el asistente toma las tareas en la conversación. Las skills `brainstorm`, `foco-legacy`, `ofrecer`, `sugerir-cadencias`, `resumen-dia` y `medir` vienen apagadas. Antigravity y Hermes como ejecutores están sin probar.

## Lo que falta

- **Respaldos:** guardar el texto anterior antes de que un agente escriba. El vault puede no tener git.
- **Guardas deterministas:** el turno de la persona (no tocar lo recién editado) y los cambios masivos son hoy instrucciones al modelo.
- **Fuera de la conversación:** nada despierta al equipo si la persona no escribe.
- **Claim en el chat:** el candado cubre las sesiones de fondo; `take` no tiene uno propio.
- **Rastro:** `take` y `release` no dejan línea en `BITACORA.md`.
- **Cuidado de sus archivos:** `tuku doctor` revisa `APRENDIDO.md`; falta avisar si falta `TAREAS.md`, `BITACORA.md` o `PIZARRA.md`, y si cambió uno que pone Tuku.

Las preguntas abiertas están en la [lista única](README.md#decisiones-abiertas).

## Historia

| Fecha | Qué pasó |
| --- | --- |
| 2026-12-15 | Nace el equipo en la plantilla, con su guía. `tuku agents day` queda determinista; salen `task` y `learn` |
| 2026-12-16 | Despacho determinista por hora (`due`, `take`, `release`). El reporte lo redacta un agente, no un comando |
| 2026-12-24 | `agents/` pasa a `tuku/agents/`. El asistente toma las tareas del equipo y lanza a los demás |
| 2026-12-27 | Trabajo automático (`pulse`, `work`, `usage`), primero con una sesión por agente y el mismo día con una sola, filtros sin modelo. Las cadencias y el período se abren solos. Las skills declaran si son de Tuku o de la persona (`x-tuku-origin`) |
| 2026-12-28 | El contralor pasa a ser el reportero y el escriba, el escribiente. Las tareas se cierran también desde el chat. El trabajo automático se ofrece al tercer día |
| 2026-12-29 | Las skills cierran sus tareas con `tuku agents done` |
