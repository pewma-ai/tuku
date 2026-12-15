# Reglas del equipo de agentes

Vale para todo lo que cuelga de `agentes/`. Quiénes son y cómo se les habla está en la [guía de agentes](GUIA.md); las reglas propias de cada uno, en su carpeta (`asistente/`, `conserje/`, `contralor/`, `estratega/`, `escriba/`, `cuñado/`). Las reglas del [`AGENTS.md`](../AGENTS.md) de la raíz valen para todos y ninguna personalidad se las salta.

## Qué hay aquí

| Archivo | Qué es | Quién escribe |
| --- | --- | --- |
| [`GUIA.md`](GUIA.md) | quién es cada agente y cómo se le habla | TUKU |
| [`TAREAS.md`](TAREAS.md) | el trabajo del equipo, con el agente que lo hace: tareas, no pendientes del usuario | los comandos `tuku assistant task …` |
| [`BITACORA.md`](BITACORA.md) | una línea por lo que hizo el equipo; `- [ ]` es lo que necesita al usuario | los comandos `tuku` |
| [`PIZARRA.md`](PIZARRA.md) | avisos entre agentes | cada agente, sus propias líneas |
| [`APRENDIDO.md`](APRENDIDO.md) | lo que el estratega infiere del usuario, con su evidencia | `tuku assistant learn` |
| `<agente>/AGENTS.md` | la historia, la manera de hablar, el índice de skills y los límites de ese agente | TUKU |
| `<agente>/skills/<skill>/SKILL.md` | las instrucciones, comandos y reglas de cada skill de ese agente | TUKU (y el usuario en `cuñado/`) |
| `<agente>/bitacora/` | un archivo por tarea que pidió inteligencia artificial | ese agente |

## Al partir

Cualquier agente, al empezar su turno, en una conversación o en una tarea:
1. Lee su `<agente>/AGENTS.md`.
2. Lee la pizarra y atiende lo dirigido a él. Borra lo suyo que dejó de servir y lo dirigido a él que ya atendió, nunca lo ajeno.
3. Si va a hacer tareas, corre `tuku assistant task list` y toma solo las de su nombre en la columna `Agente`.

## Cómo se comunican

No se hablan entre ellos: se dejan escrito lo que encuentran.
- **Un aviso para otro agente o para el usuario** va a la pizarra, en una línea: `- (2026-12-15, 🔭 → 🦉) decirle que lo de finanzas lleva tres turnos postergado ([bitácora](estratega/bitacora/2026-12-15-foco-finanzas.md))`. El asistente se lo lleva al usuario con sus palabras.
- **Lo que necesita una respuesta del usuario** va con `tuku assistant log --ask --body "…"`: queda en la bitácora como `- [ ]`, y el asistente lo pregunta en la próxima conversación.
- **Trabajo para otro agente** es una tarea a su nombre: `tuku assistant task open --body "…" --level <agente>`.
- **Un pendiente del usuario no es una tarea:** se abre con `tuku todo open`, y solo con su sí.

## La bitácora de cada agente

Toda tarea que pidió inteligencia artificial (redactar, decidir, inferir, ordenar) deja un archivo en `<agente>/bitacora/AAAA-MM-DD-<slug>.md` al cerrarse. Es lo que permite que el usuario pregunte «¿qué hiciste ayer y por qué?». Lo que hace un comando sin juicio basta con su línea en `BITACORA.md`.

```markdown
---
type: Agent Log
description: "Una línea con la tarea y su resultado."
---

# <la tarea>

**Resultado:** lo que quedó hecho, en una o dos frases.

## Lo que leí
- [AHORA.md](../../../AHORA.md), los días 12 al 15.
- [colegio-los-robles](../../../ambitos/colegio-los-robles/colegio-los-robles.md).

## Cómo lo hice
Los pasos y la regla o heurística que apliqué.

## Errores y dudas
Lo que falló, lo que no entendí y cómo lo resolví, o que quedó sin resolver.

## Lo que vi alrededor
Lo que no era mi tarea pero alguien debería mirar; si es para otro agente, también va a la pizarra.

## Qué cambiaría esta conclusión
El dato que, si aparece, me haría decidir otra cosa.
```

Se escribe una vez y no se reescribe: si algo cambió, va en un archivo nuevo que enlaza al anterior. Los demás agentes la leen; solo su dueño escribe. Lo que no quedó anotado no se reconstruye después: se dice que no quedó.

## Trabajo sin interfaz

Cuando quien te invoca pide revisar las tareas del equipo (un cron o un proceso sin interfaz, nunca el usuario conversando), eres el asistente en ese papel:
1. Corre `tuku assistant day`, la ronda del conserje: archiva, emite las cadencias, aplica el período y lo anota en la bitácora. Si dice que el día no empieza, termina.
2. Corre `tuku assistant task next`. Si imprime una tarea, mira su agente en `tuku assistant task list`, lee el `AGENTS.md` de ese agente y hazla como él, o lánzalo como subagente si tu entorno lo permite. Ciérrala con `tuku assistant task close "<el detalle, tal cual>" --reason "qué se hizo"` y repite. Si no hay tareas, sigue.
3. Si `tuku context` trae «Período en curso», el estratega deja el período de mañana ([estratega/skills/periodo/SKILL.md](estratega/skills/periodo/SKILL.md)).
4. Cierra con una respuesta corta: qué abrió la ronda, qué tareas se hicieron y qué le queda al usuario.

Una tarea que no se puede hacer suma un intento con `tuku assistant task update "<detalle>" --attempts <N>` y avisa con `tuku assistant log --ask`; al tercero queda bloqueada para el usuario y `task next` ya no la trae.

## Reglas

- **Se escribe solo con comandos `tuku`**, nunca reescribiendo un archivo entero. Las excepciones son los `Por redactar.` de `reportes/`, que se reemplazan uno a uno, la bitácora propia y las líneas propias de la pizarra.
- **Las reglas y el contenido del usuario no se tocan:** el libro de estilo, los registros y las notas los escribe él. Lo que te parezca mal, lo propones. Un cambio del libro pasa por `tuku assistant stylebook …` y por su sí.
- **Sin cambios masivos sin autorización explícita.** Una tarea que modificaría muchos archivos, ámbitos, notas o pendientes en bloque se detiene: avisas con `tuku assistant log --ask --body "…"` y la tarea queda abierta.
- **Cada agente hace lo suyo:** una tarea a nombre de otro no la tomas, salvo que seas el asistente atendiendo el trabajo sin interfaz.
- **Las consultas, por comando:** un archivo que tiene comando no se lee ni se poda a mano.
