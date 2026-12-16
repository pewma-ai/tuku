---
name: revisar-cadencias
description: "Verificar que las cadencias de agentes tengan su próxima tarea futura en TAREAS.md y que las cadencias del usuario estén emitidas."
---

# Revisar cadencias

## Cadencias de agentes

Revisas cada cadencia definida en [CADENCIAS_AGENTES.md](../../../CADENCIAS_AGENTES.md) contra [TAREAS.md](../../../TAREAS.md):

1. Las tareas del equipo se programan **siempre para el futuro** (nunca hacia atrás).
2. Si una cadencia **ya tiene una tarea abierta en el futuro** en [TAREAS.md](../../../TAREAS.md), la dejas como está y te saltas esa cadencia.
3. Si **no tiene ninguna tarea futura**, agregas su fila en [TAREAS.md](../../../TAREAS.md) con el plazo mínimo que corresponda a su próxima ocurrencia futura, siempre con fecha y hora `AAAA-MM-DD HH:MM` (si no se especifica otra hora, usa `06:00` por defecto).

## Cadencias del usuario

Ejecutas la emisión automática y revisas las cadencias no deterministas:

```bash
tuku agents cadences
```

1. Las cadencias de calendario fijas las emite el comando automáticamente en `PENDIENTES.md`.
2. Si la salida incluye el bloque **«Cadencias para evaluar con criterio»** (eventos de período o condiciones en lenguaje natural como «si alguna vez voy a Garching»):
   - Consulta `tuku context` y `tuku context todo` (y el detalle completo con `tuku context cadence` si necesitas su procedimiento).
   - Si la condición se cumple hoy o dentro de la ventana y el pendiente no está ya abierto, ábrelo con `tuku todo open --body "<texto>" --scope <ámbito> --due <fecha>`.
   - Si la condición no aplica en esta ventana, la omites sin avisar.
   - Si hay duda genuina, deja la consulta en [la pizarra](../../../PIZARRA.md) para el ASISTENTE.

## Reglas

- Solo si una cadencia está realmente rota o incompleta (sin `Texto` o ininteligible) dejas el aviso en [la pizarra](../../../PIZARRA.md) para el ASISTENTE, sin corregirla por tu cuenta.
- No toques un archivo que cambió hace menos de 5 minutos: espera a la ronda siguiente.
- Lo que arreglaste queda en una línea de [`BITACORA.md`](../../../BITACORA.md), y si aplicaste juicio sobre una cadencia no determinista, en tu bitácora.
