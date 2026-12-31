---
name: revisar-cadencias
description: "Verificar que las cadencias de agentes tengan su próxima tarea futura en TAREAS.md y que las cadencias del usuario estén emitidas."
x-tuku-gate: "tuku agents gate revisar-cadencias"
x-tuku-origin: "tuku"
---

# Revisar cadencias

En el trabajo automático, `tuku agents gate revisar-cadencias` ya emitió las cadencias del usuario y agendó las de los agentes que tienen fecha: resuelve solo lo que encontró.

## Cadencias de agentes

Revisas cada cadencia definida en `CADENCIAS_AGENTES.md` contra `TAREAS.md`:

1. Las tareas de calendario del equipo se programan **siempre para el futuro** (nunca hacia atrás).
2. **Cadencias por evento** (ej. «al abrir cada período productivo», como `plan` y `reporte`): **no** se pre-agendan con fecha en [`TAREAS.md`](../../../TAREAS.md); las emite [`ronda-del-dia`](../ronda-del-dia/SKILL.md) el día en que ocurre el evento.
3. Si una cadencia de calendario **ya tiene una tarea abierta en el futuro** en [`TAREAS.md`](../../../TAREAS.md), la dejas como está y te saltas esa cadencia.
4. Si **no tiene ninguna tarea futura**, agregas su fila en [`TAREAS.md`](../../../TAREAS.md) con el plazo mínimo que corresponda a su próxima ocurrencia futura, siempre con fecha y hora `AAAA-MM-DD HH:MM` (si no se especifica otra hora, usa `day_starts` de los Valores), poniendo el nombre de la skill en `Skill (opcional)` y dejando `Detalle (opcional)` vacío salvo que haga falta contexto adicional.

## Cadencias del usuario

Ejecutas la emisión automática y revisas las cadencias no deterministas:

```bash
tuku agents cadences
```

1. Las cadencias de calendario fijas las emite el comando automáticamente en `PENDIENTES.md`.
2. Si la salida incluye el bloque **«Cadencias para evaluar con criterio»** (condiciones en lenguaje natural como «si alguna vez visito a la Importadora Andina»; las de `al entrar en …` las abre `tuku` al empezar el período):
   - Consulta `tuku context todo`. Solo si la condición depende de algo más: `tuku context entry` por lo reciente o `tuku context cadence` por su procedimiento. Nunca `tuku context` completo.
   - Si la condición se cumple hoy o dentro de la ventana y el pendiente no está ya abierto, ábrelo con `tuku todo open --body "<texto>" --scope <ámbito> --due <fecha>`.
   - Si la condición no aplica en esta ventana, la omites sin avisar.
   - Si hay duda genuina, deja la consulta en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`.

## Reglas

- Solo si una cadencia está realmente rota o incompleta (sin `Texto` o ininteligible) dejas el aviso en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`, sin corregirla por tu cuenta.
- No toques un archivo que cambió hace menos de 5 minutos: espera a la ronda siguiente.
- Lo que arreglaste queda en una línea de `BITACORA.md`, y si aplicaste juicio sobre una cadencia no determinista, en tu bitácora.
