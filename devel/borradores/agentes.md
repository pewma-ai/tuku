---
type: "Draft"
title: "El equipo de agentes: lo que falta"
description: "Lo que el equipo de agentes todavía no hace: despacho, seguridad y cuidado de sus archivos."
status: "borrador"
progress: "70"   # % estimado: equipo, skills, cadencias y comandos en uso; falta el despacho autónomo y la seguridad
Created: "2026-12-14"
Updated: "2026-12-24"
related: ["../../spec/tuku.md", "../../template/vanilla/tuku/agents/GUIA_DE_AGENTES.md", "../../src/tuku/agentic_core.py"]
---

# El equipo de agentes: lo que falta

Lo construido vive en la [guía de agentes](../../template/vanilla/tuku/agents/GUIA_DE_AGENTES.md), en los `AGENTS.md` y skills de [`tuku/agents/`](../../template/vanilla/tuku/agents/) y en [`spec/tuku.md`](../../spec/tuku.md). La intención es que los agentes se comuniquen por archivos del vault y que solo el asistente los lance, para evitar cascadas.

## Despacho

- **Defecto: nadie toma ni lanza las tareas ajenas.** `tuku agents take` existe y ningún `AGENTS.md` lo nombra. El paso 5 del [`AGENTS.md`](../../template/vanilla/AGENTS.md) manda cambiar el estado a mano, y el [asistente](../../template/vanilla/tuku/agents/asistente/AGENTS.md) corre `tuku agents due` sin instrucción de lanzar a los demás.
- **Despertador fuera de conversación.** Un proceso determinista corre `tuku agents due` y arranca el arnés solo si hay filas vencidas.
- **Tareas huérfanas.** Si un subagente muere, su fila queda `en curso` para siempre. Hace falta registrar cuándo se tomó y liberar las vencidas.
- **Claim atómico.** `take` necesita un candado sobre `TAREAS.md` para que dos procesos no tomen la misma fila.
- **Rastro.** `take` y `release` dejan su línea en `BITACORA.md`, con el motivo del fallo.

## Seguridad

Son requisito para encender el despertador.

- **Respaldos:** el texto anterior de cada archivo queda guardado antes de que un agente escriba. El vault puede no tener git.
- **Turno del usuario:** si un archivo cambió hace pocos minutos, la tarea espera.
- **Cambios masivos:** hoy la guarda es una instrucción; falta hacerla determinista en `tuku`.

## Sin decidir

Las preguntas abiertas están en la [lista única](README.md#decisiones-abiertas).

## Más adelante

- **`tuku doctor` cuida los archivos del equipo:** avisa si falta `TAREAS.md`, `BITACORA.md`, `PIZARRA.md` o `APRENDIDO.md`, y si cambió uno que pone TUKU.
- **La serendipia:** un colega que corre en paralelo, asocia ideas y deja en la pizarra las que se reactivan. Es un proyecto aparte, Peuma.
