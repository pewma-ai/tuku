---
type: "Design"
title: "Deuda del CLI: lo que miente y lo que falta"
description: "Ayuda, docstrings y libro que no calzan con el código, y lo que está prometido sin implementar."
status: "borrador"
progress: 0
Created: "2026-12-24"
Updated: "2026-12-24"
origin: "Contraste de spec/tuku.md con el código (9e6ce67)"
---

# Deuda del CLI: lo que miente y lo que falta

[`spec/tuku.md`](../../spec/tuku.md) describe lo que el comando hace. Aquí queda lo que todavía dice otra cosa. Cada punto sale de la lista al corregirse.

## Por implementar

- **Cadencias de evento (`al entrar en …`).** El [libro de estilo](../../template/vanilla/LIBRO-DE-ESTILO.md#cadencias) promete que el conserje abre el pendiente y que vence el día en que empieza el período. Ningún comando lo abre: [`cadence.plan_events`](../../src/tuku/cadence.py) está escrito y probado, y nadie lo llama desde `9d41237`. `tuku agents cadences` las lista para que el agente las evalúe y `tuku agents plan` las anuncia en el plan. Falta decidir: las emite `tuku agents day` al aplicar el período, o el libro dice que las abre el agente y `plan_events` se borra.
- **Validar el `type`.** [`doctor.py`](../../src/tuku/doctor.py) toma los tipos válidos del capítulo «Formato OKF» del libro de estilo, que ya no existe, así que solo exige que `type` exista. Falta decidir si la lista vuelve al libro, pasa al código o se borra la validación.

## Ayuda que miente

| Ayuda | Dice | El comando hace |
| --- | --- | --- |
| `tuku context -h` | Sin tema trae `todo` | Trae `style`, `entry` y `scope`; los pendientes llegan en el encabezado de `AHORA.md` |
| `tuku context -h` | Sin tema, del libro trae `El autor` | Trae además `Capacidad y restricciones` y el período en curso |
| `tuku context -h` | `scope` muestra la ruta de cada ámbito | Muestra el nombre, sangrado según el árbol |
| `tuku note create -h` | `tuku context note` ofrece los `aliases` | `context note` responde que no hay tipos de nota |
| `tuku note -h` y `tuku scope -h` | Revisan la estructura de las notas y el árbol | Revisa `tuku doctor note` y `tuku doctor scope` |
| `tuku todo open -h`, `--batch` | Omite el registro en `AHORA.md` | `todo open` nunca escribe registro; `--batch` omite regenerar las vistas y archivar |

## Docstrings que mienten

- [`agentic_core.py`](../../src/tuku/agentic_core.py) describe un tick que emite cadencias, abre `decidir el período de hoy` y `preguntar cuánto ponerse al día`, y habla del rincón del `assistant`. `CATCH_UP_TASK` y `DECIDE_PERIOD_TASK` no se usan.
- [`cadence.py`](../../src/tuku/cadence.py) dice que `assistant day` dispara los eventos.
- Varios módulos de [`src/tuku/`](../../src/tuku) citan como contrato `spec/cli.md`, `spec/vault.md`, `spec/bitacora.md`, `spec/pendientes.md`, `spec/ambitos.md` y `spec/notas.md`. La única spec es [`tuku.md`](../../spec/tuku.md).

## Incoherencias por decidir

- **`tuku agents due --json`** contradice las [reglas de implementación](../../DEVEL.md#reglas-de-implementación-src): una sola salida en prosa, sin `--json`.
- **Hora de una tarea sin hora.** `tuku agents day` la completa con `day_starts`; `due` y `take` asumen las 06:00. Difieren si el autor cambia `day_starts`.
