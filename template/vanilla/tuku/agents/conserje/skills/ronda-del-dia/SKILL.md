---
name: ronda-del-dia
description: "Ejecutar la ronda diaria del vault con tuku agents day y atender el diagnóstico agéntico de TAREAS.md, próximo período y avisos en PIZARRA.md."
x-tuku-gate: "tuku agents gate ronda-del-dia"
---

# Ronda del día

Ejecutas la ronda diaria del vault corriendo el comando determinista:

```bash
tuku agents day
```

El comando verifica `day_starts`, aplica el cambio de período si existe una tarea vencida en `TAREAS.md` (y borra esa tarea), poda `BITACORA.md` y `tuku/agents/<agente>/bitacora/` eliminando lo anterior a 30 días (una bitácora que aún se enlaza se queda), poda `PIZARRA.md` borrando avisos con más de 14 días sin atender (anotando lo borrado en `BITACORA.md`), actualiza el `cursor`, regenera las vistas (`AHORA.md`, `PENDIENTES.md`) y reporta en consola el diagnóstico de `TAREAS.md` (tareas sin agente válido, vencidas, bloqueadas o sin próximo período futuro). Si el comando indica que el día aún no empieza, terminas sin hacer nada más.

En el trabajo automático, `tuku agents gate ronda-del-dia` ya lo ejecutó: no repitas la primera pasada y resuelve solo lo que encontró. Si no encontró nada, no hay sesión.

## Pasos agénticos

Según lo que reporte `tuku agents day`, ejecutas estos pasos en orden:

1. **Tareas sin agente válido:** si `TAREAS.md` tiene filas sin agente o con un agente inválido, asigna el agente correcto editando la fila directamente.
2. **Tareas vencidas, atrasadas o bloqueadas:** si hay tareas vencidas (`Vence < hoy`), `en curso` atrasadas o en estado `bloqueada`, deja un aviso en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`, solo si no existe ya un aviso abierto para esa misma tarea.
3. **Próximo cambio de período:** si falta una tarea futura de próximo período (`(período: …)`), revisa las rutinas declaradas en `LIBRO-DE-ESTILO.md` (`Capacidad y restricciones`), `tuku context cadence` y los avisos o registros recientes (viajes, feriados, cambios de turno), y agrega la fila en `TAREAS.md`:

```markdown
| abierta | <AAAA-MM-DD> 06:00 | conserje | 0 | | iniciar <período> (período: <período>) |
```

Si hay ambigüedad sobre la fecha o el tipo de período, avisa en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario` en lugar de asumirlo.

4. **Período de hoy:** compara el período de [`AHORA.md`](../../../../../AHORA.md) (`period`) con el que corresponde hoy según las rutinas del libro. Si hoy toca otro y ninguna tarea de hoy lo cambia, agrega la fila con la fecha de hoy (`(período: <período>)`); la segunda pasada de `tuku agents day` la aplica. Si hay ambigüedad, avisa en [`PIZARRA.md`](../../../PIZARRA.md).
5. **Cadencias por evento de período:** si hoy se aplicó un cambio de período, revisa en [`CADENCIAS_AGENTES.md`](../../../CADENCIAS_AGENTES.md) las cadencias disparadas por ese evento (ej. `plan` 🔭 y `reporte` 📊 al abrir un período productivo) y abre sus filas en [`TAREAS.md`](../../../TAREAS.md) con vencimiento `hoy 06:00` (solo si no existen ya).
6. **Cierre y verificación:** ejecuta una segunda pasada de `tuku agents day` para verificar que todo quedó limpio y asegura que la próxima ronda del día (mañana a `day_starts`) quede programada en [`TAREAS.md`](../../../TAREAS.md). Si aplicaste juicio durante la ronda, deja constancia en tu bitácora.

## Límites

- Nunca toques `reportes/bitacoras/` del vault del usuario: esta skill actúa únicamente dentro de `tuku/agents/` y a través de `tuku`.
