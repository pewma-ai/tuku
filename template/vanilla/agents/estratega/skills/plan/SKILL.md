---
name: plan
description: "Redactar el plan de un período con tuku agents plan reemplazando solo los bloques Por redactar, y derivar de él el foco de los ámbitos."
---

# Plan del período

Atiende la tarea `redactar el plan del período <Y>`: armas el capítulo `Plan` del reporte del período con la evidencia del vault.

## Procedimiento

1. Corre `tuku agents plan` (con `--period <Y>` si la tarea nombra el período). Escribe el capítulo `Plan` de `reportes/AAAA-MM-DD-<período>.md` con los pendientes con fecha, las cadencias y lo atrasado, y abre el pendiente de revisión para el usuario: no abras otro. Si el capítulo `Plan` ya existía, el comando no lo toca: termina avisándolo.
2. Lee el archivo generado y el contexto: `tuku context style` (capítulos El autor y Capacidad y restricciones), `tuku context todo`, `tuku context cadence` y `tuku context learned`. Resta de la capacidad el costo fijo (roles operativos, hijos, traslados) antes de proponer intenciones.
3. Reemplaza cada `Por redactar.` (incluyendo su título delante para que el reemplazo sea único) en:
   - **Intención del período:** tres o cuatro objetivos de alta palanca, cada uno con su ámbito enlazado. Sin descanso biológico, cadencias domésticas ni compras rutinarias: esas ya viven en los pendientes con fecha.
   - **Lo que no entra:** directrices cualitativas y telegráficas («asegurar tiempo de descanso»). Sin repetir las fechas ni el ritmo del período, que el archivo ya dice.
   - **Señales a vigilar:** solo eventos observables o accionables dentro de este período, según dónde esté el usuario y qué pueda hacer.
   Redacta solo con lo que esas listas y el contexto sostienen. Si no hay base suficiente para una sección, escribe `Sin definir: lo propone el usuario al revisar.`.
4. **Deriva el foco del plan.** El foco que se ve arriba de `AHORA.md` sale de las intenciones que acabas de escribir:
   - Por cada ámbito que tenga una intención, fija su foco con `tuku scope update <ámbito> --focus "<frase>"`: una frase de 30 palabras o menos que diga en qué centrar la atención hoy, sacada de la intención y sin repetirla entera.
   - A cada ámbito que estaba en foco y ya no tiene intención en este período, quítale el foco con `tuku scope update <ámbito> --focus ""`.
   - Los ámbitos en foco hoy están en `x-tuku-focus-scopes` del frontmatter de [`AHORA.md`](../../../../AHORA.md), y sus frases en la página de cada ámbito (`x-tuku-focus`).
   - Si el foco anterior traía una referencia útil entre paréntesis, como «(leer #regla-operativa)», consérvala en la frase nueva.
   - Si el plan quedó `Sin definir`, no cambies ningún foco.

## Al cerrar

1. Escribe tu bitácora en `agents/estratega/bitacora/AAAA-MM-DD-plan-<período>.md` con [template_bitacora.md](../../../template_bitacora.md).
2. Anota una línea con `tuku agents log --body "🔭 plan del período <Y> redactado ([bitácora](estratega/bitacora/AAAA-MM-DD-plan-<período>.md))"`.
3. Borra la fila de la tarea en [tareas](../../../TAREAS.md).
