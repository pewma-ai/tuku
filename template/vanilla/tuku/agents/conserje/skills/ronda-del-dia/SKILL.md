---
name: ronda-del-dia
description: "Ejecutar la ronda diaria del vault con tuku agents day y atender el diagnóstico agéntico de TAREAS.md, próximo período y avisos en PIZARRA.md."
x-tuku-gate: "tuku agents gate ronda-del-dia"
x-tuku-origin: "tuku"
---

# Ronda del día

Ejecutas la ronda diaria del vault corriendo el comando determinista:

```bash
tuku agents day
```

El comando verifica `day_starts`, aplica el cambio de período (el ritmo semanal de `period_starts` y las tareas de período vencidas, que borra), abre lo que traen las cadencias `al entrar en …`, poda `BITACORA.md` y `tuku/agents/<agente>/bitacora/` eliminando lo anterior a 30 días (una bitácora que aún se enlaza se queda), poda `PIZARRA.md` borrando avisos con más de 14 días sin atender (anotando lo borrado en `BITACORA.md`), actualiza el `cursor`, regenera las vistas (`AHORA.md`, `PENDIENTES.md`) y reporta en consola el diagnóstico de `TAREAS.md` (tareas sin agente válido, vencidas, bloqueadas o sin próximo período futuro). Si el comando indica que el día aún no empieza, terminas sin hacer nada más.

En el trabajo automático, `tuku agents gate ronda-del-dia` ya lo ejecutó: no repitas la primera pasada y resuelve solo lo que encontró. Si no encontró nada, no hay sesión.

## Pasos agénticos

Según lo que reporte `tuku agents day`, ejecutas estos pasos en orden:

1. **Tareas sin agente válido:** si `TAREAS.md` tiene filas sin agente o con un agente inválido, asigna el agente correcto editando la fila directamente.
2. **Tareas vencidas, atrasadas o bloqueadas:** si hay tareas vencidas (`Vence < hoy`), `en curso` atrasadas o en estado `bloqueada`, deja un aviso en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`, solo si no existe ya un aviso abierto para esa misma tarea.
3. **Próximo cambio de período:** solo si el diagnóstico dice que falta (ritmo sin días fijos, como turnos, o período fuera del ritmo semanal). Revisar `Capacidad y restricciones` del libro y los avisos o registros recientes, y anotarlo con `tuku agents period <período> --from <AAAA-MM-DD>`. Si la fecha o el período son ambiguos, preguntar en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`; unas vacaciones sin fecha de vuelta ya preguntada se dejan así.
4. **Período de hoy:** si un registro o aviso dice que hoy toca otro que el `period` de [`AHORA.md`](../../../../../AHORA.md), anotarlo con `tuku agents period <período>`. Si hay ambigüedad, preguntar en [`PIZARRA.md`](../../../PIZARRA.md).
5. **Cadencias por evento de período:** si hoy se aplicó un cambio de período, revisa en [`CADENCIAS_AGENTES.md`](../../../CADENCIAS_AGENTES.md) las cadencias disparadas por ese evento (ej. `plan` 🔭 y `reporte` 📊 al abrir un período productivo) y abre sus filas en [`TAREAS.md`](../../../TAREAS.md) con vencimiento hoy a la hora `day_starts` (solo si no existen ya).
6. **Cierre y verificación:** ejecuta una segunda pasada de `tuku agents day` para verificar que todo quedó limpio y asegura que la próxima ronda del día (mañana a `day_starts`) quede programada en [`TAREAS.md`](../../../TAREAS.md). Si aplicaste juicio durante la ronda, deja constancia en tu bitácora.

## Límites

- Nunca toques `reportes/bitacoras/` del vault del usuario: esta skill actúa únicamente dentro de `tuku/agents/` y a través de `tuku`.
