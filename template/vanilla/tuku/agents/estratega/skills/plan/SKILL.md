---
name: plan
description: "Redactar el plan de un período con tuku agents plan reemplazando solo los bloques Por redactar, y derivar de él el foco de los ámbitos."
---

# Plan del período

Atiende la tarea `redactar el plan del período <Y>`: armas el capítulo `Plan` del reporte del período con la evidencia del vault.

## Procedimiento

1. Corre `tuku agents plan` (con `--period <Y>` si la tarea nombra el período). Escribe el capítulo `Plan` de `reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md` (desde y hasta, luego el período; p. ej. `reportes/periodos/2026-12-17_2026-12-22_turno.md`) con los pendientes con fecha, las cadencias y lo atrasado, y abre el pendiente de revisión para el usuario: no abras otro. Si el capítulo `Plan` ya existía, el comando no lo toca: termina avisándolo.
2. Lee el archivo generado y el contexto: `tuku context style` (capítulos El autor y Capacidad y restricciones), `tuku context todo`, `tuku context cadence` y `tuku context learned`. **Lee `PENDIENTES.md` completo**, incluidos los «más adelante» y los plazos lejanos: una buena intención sale de ver qué plazos caen en el descanso o justo después, no solo de lo que vence en el período. Resta de la capacidad el costo fijo (roles operativos, hijos, traslados) antes de proponer intenciones.
3. **Limpia el archivo generado.** El comando escribe listas que el usuario ya tiene en `AHORA.md`: borra `Pendientes con fecha en el período` y `Cadencias que emiten en el período`. Deja `Atrasado del período anterior`. Si el usuario dijo antes cuál es la urgencia del período, esa va primero.
4. Reemplaza cada `Por redactar.` (incluyendo su título delante para que el reemplazo sea único) en:
   - **Intención del período:** tres o cuatro objetivos de alta palanca, cada uno con su ámbito enlazado. Sin descanso biológico, cadencias domésticas ni compras rutinarias: esas ya viven en los pendientes con fecha. Reglas de redacción:
     - **Es una declaración fija.** Lo que el usuario escribe al comenzar el período queda para siempre; lo que pasó se registra al cierre, más abajo. Redáctala como objetivo en infinitivo, sin estado del momento («ya está impreso», «falta confirmar», «espera tu respuesta») y sin voz propia («me envió»).
     - **Sin fechas ni días de la semana:** el plan cubre todo el período («antes de que termine el turno», «a fin de año»).
     - **Lo que el usuario aún no resolvió** se escribe como `Decidir qué …` o `Por decidir: …`, nunca como una propuesta tuya ni un hecho.
     - Si el usuario nombra un objetivo como importante, va como intención propia, no dentro de otra.
   - **Lo que no entra:** directrices cualitativas y telegráficas («asegurar tiempo de descanso»). Sin repetir las fechas ni el ritmo del período, que el archivo ya dice.
   - **Señales a vigilar:** solo eventos observables o accionables dentro de este período, según dónde esté el usuario y qué pueda hacer.
   Redacta solo con lo que esas listas y el contexto sostienen. Si no hay base suficiente para una sección, escribe `Sin definir: lo propone el usuario al revisar.`.
5. **Deriva el foco del plan.** El foco que se ve arriba de `AHORA.md` sale de las intenciones que acabas de escribir:
   - Por cada ámbito que tenga una intención, fija su foco con `tuku scope update <ámbito> --focus "<frase>"`: una frase de 30 palabras o menos que diga en qué centrar la atención hoy, sacada de la intención y sin repetirla entera.
   - A cada ámbito que estaba en foco y ya no tiene intención en este período, quítale el foco con `tuku scope update <ámbito> --focus ""`.
   - Los ámbitos en foco hoy están en `x-tuku-focus-scopes` del frontmatter de [`AHORA.md`](../../../../../AHORA.md), y sus frases en la página de cada ámbito (`x-tuku-focus`).
   - Si el foco anterior traía una referencia útil entre paréntesis, como «(leer #regla-operativa)», consérvala en la frase nueva.
   - Si el plan quedó `Sin definir`, no cambies ningún foco.
   - Comprueba en el recuadro de foco de `AHORA.md` que cada frase se vea; si un ámbito aparece sin texto, avisa al usuario.

## Al cerrar

1. Escribe tu bitácora en `tuku/agents/estratega/bitacora/AAAA-MM-DD-plan-<período>.md` (la fecha es la del día en que redactas) con [template_bitacora.md](../../../template_bitacora.md).
2. Anota una línea con `tuku agents log --body "🔭 plan del período <Y> redactado ([bitácora](estratega/bitacora/AAAA-MM-DD-plan-<período>.md))"`.
3. Borra la fila de la tarea en `TAREAS.md`.
4. Si el usuario dejó algo para otro agente (por ejemplo, un debriefing o un pendiente), va a `PIZARRA.md` como `→ ⚡️`; los pendientes del usuario se abren con `tuku todo open`.
