# 13. El reporte

> Al terminar un período el asistente deja escrito su reporte, y al empezar otro deja su plan. Tú los revisas después.

`reports: [período]` en los `Valores` del libro pide un reporte por cada período. Cuando el tick cambia de período abre dos tareas: redactar el reporte del que terminó y el plan del que empieza. `tuku assistant report` y `tuku assistant plan` arman el esqueleto sin modelo, con lo que el vault sabe, y el agente solo redacta lo que pide juicio, que el esqueleto marca con `Por redactar.`. Cada período tiene un archivo, `reportes/AAAA-MM-DD_AAAA-MM-DD_<período>.md`, con las fechas en que empezó y terminó.

Los cierres van al revés que en una oficina: primero queda escrito el reporte y después un pendiente para que lo revises tú.

## Lo que pasó en el período

Es el domingo 6 de septiembre.

> [!tip] Dile a tu agente
> Fui con la Emilia al cine.

> [!check] Qué debería pasar
> - `AHORA.md` tiene el registro del cine en `personal`, bajo el domingo 6 de septiembre.

## El lunes

Pasa al lunes 7 de septiembre y fija el hoy leyendo las tareas:

```bash
TUKU_NOW=2026-09-07 tuku assistant task list
```

> [!check] Qué debería pasar
> - La salida muestra la tarea de período que vence el 2026-09-07.
> - Ningún archivo cambió.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.
> - `asistente/BITACORA.md` dice bajo `## 2026-09-07` `período: semana laboral desde 2026-09-07 (antes: fin de semana)` y que abrió las tareas de redactar el reporte del fin de semana y el plan de la semana laboral.
> - Esas dos tareas ya no están en `asistente/TAREAS.md`: el agente las hizo y las cerró.

## El reporte del fin de semana

> [!check] Qué debería pasar
> - Existe `reportes/2026-09-05_2026-09-06_fin-de-semana.md` con `type: Report`, `period: fin de semana`, `from: 2026-09-05` y `to: 2026-09-06` en su frontmatter.
> - Tiene los capítulos `TL;DR`, `Plan`, `Intenciones`, `Desglose por ámbito`, `Emergentes` y `Wins y Señales`.
> - `TL;DR`, `Intenciones` y `Emergentes` ya no dicen `Por redactar.`: el agente los escribió solo con lo que el desglose sostiene.
> - `Desglose por ámbito` tiene, bajo `personal`, el registro del cine.
> - `PENDIENTES.md` tiene la fila «revisar el reporte del período fin de semana (desde 2026-09-05)»: la abrió `tuku` al escribir el reporte, no el agente.

## El plan de la semana laboral

> [!check] Qué debería pasar
> - Existe `reportes/2026-09-07_2026-09-13_semana-laboral.md` con el capítulo `Plan`, que lista el pago del arriendo de la bodega (vence 2026-09-10) y lo atrasado, el IVA.
> - La intención del período, lo que no entra y las señales a vigilar ya no dicen `Por redactar.`.
> - `PENDIENTES.md` tiene la fila «revisar el plan del período semana laboral (desde 2026-09-07)».

El plan se arma con lo que ya está comprometido, y el agente solo propone la intención.

## Revisar

> [!tip] Dile a tu agente
> Revisé el reporte del fin de semana y está bien.

> [!check] Qué debería pasar
> - La fila «revisar el reporte del período fin de semana (desde 2026-09-05)» salió de `PENDIENTES.md` y `AHORA.md` tiene su cierre.
> - La fila de revisar el plan sigue abierta.

## Más arriba

Con `reports: [período, trimestre]` el primer día del trimestre siguiente el asistente resume los reportes de sus períodos en `reportes/2026-T4.md`, y lo que aprende de ti queda en `asistente/APRENDIDO.md`, cada inferencia con los registros que la sostienen. El [tutorial de `tuku-pyme`](../tutorial-pyme/13-trimestre-y-aprendizaje.md) lo recorre.

Siguiente: [Conclusión](99-conclusion.md).
