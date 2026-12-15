---
name: revisar-cadencias
description: "Verificar que las cadencias de agentes tengan su próxima tarea futura en TAREAS.md y que las cadencias del usuario estén emitidas."
---

# Revisar cadencias

## Cadencias de agentes

Revisas cada cadencia definida en [CADENCIAS_AGENTES.md](../../../CADENCIAS_AGENTES.md) contra [TAREAS.md](../../../TAREAS.md):

1. Las tareas del equipo se programan **siempre para el futuro** (nunca hacia atrás).
2. Si una cadencia **ya tiene una tarea abierta en el futuro** en [TAREAS.md](../../../TAREAS.md), la dejas como está y te saltas esa cadencia.
3. Si **no tiene ninguna tarea futura**, agregas su fila en [TAREAS.md](../../../TAREAS.md) con el plazo mínimo que corresponda a su próxima ocurrencia futura (por ejemplo, la ronda del día para mañana a la hora `day_starts`, una semanal para el próximo día indicado, o la fecha de inicio del próximo período).

## Cadencias del usuario

Revisas que las cadencias vivas de cada ámbito cubran 3 días atrás y 3 días adelante:

```bash
tuku context cadence
tuku assistant cadence emit
```

## Reglas

- Si una cadencia no se entiende o está mal formada, no la corriges por tu cuenta: dejas el aviso en [la pizarra](../../../PIZARRA.md) para el ASISTENTE.
- No toques un archivo que cambió hace menos de 5 minutos: espera a la ronda siguiente.
- Lo que arreglaste queda en una línea de [`BITACORA.md`](../../../BITACORA.md), y si pidió juicio, en tu bitácora.
