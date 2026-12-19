# 12. El reporte

> Al terminar un período el asistente deja escrito su reporte, y al empezar otro deja su plan. Tú los revisas después.

El libro de estilo declara qué reportes escribe el asistente: `reports: [período]` en `Valores` pide uno por cada período. Cuando el tick cambia de período abre dos tareas de nivel reportero: redactar el reporte del período que terminó y el plan del que empieza. `tuku assistant report` arma el esqueleto sin LLM, con lo que el vault sabe: los registros del período por ámbito, las señales, los pendientes cerrados, abiertos y atrasados. El agente solo redacta lo que pide juicio, que el esqueleto marca con `Por redactar.`.

Los cierres van al revés: primero queda escrito el reporte y después un pendiente para que lo revises tú. Cada período tiene un archivo, `reportes/AAAA-MM-DD_AAAA-MM-DD_<período>.md`, con las fechas en que empezó y terminó.

## El día en que vuelve la semana laboral

Pasa al viernes 23 de octubre. Las vacaciones empezaron el 10 y hoy vence la tarea que vuelve a la semana laboral:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al viernes 23 de octubre y el cursor del asistente al jueves.
>
> ```edit
> AGENTS.md: reemplaza "el lunes 19 de octubre de 2026" por "el viernes 23 de octubre de 2026"
> AGENTS.md: reemplaza "es el miércoles 21" por "es el domingo 25"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-19" por "TUKU_NOW=2026-10-23"
> asistente/BITACORA.md: reemplaza "**Último día procesado:** 2026-10-19" por "**Último día procesado:** 2026-10-22"
> ```

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.
> - `asistente/BITACORA.md` dice bajo `## 2026-10-23` `período: semana laboral desde 2026-10-23 (antes: vacaciones)` y que abrió las tareas «redactar el reporte del período vacaciones terminado» y «redactar el plan del período semana laboral».
> - Esas dos tareas ya no están en `asistente/TAREAS.md`: el agente las hizo y las cerró.

## El reporte de las vacaciones

> [!check] Qué debería pasar
> - Existe `reportes/2026-10-10_2026-10-22_vacaciones.md` con `type: Report`, `period: vacaciones`, `from: 2026-10-10` y `to: 2026-10-22` en su frontmatter.
> - Tiene los capítulos `TL;DR`, `Plan`, `Intenciones`, `Desglose por ámbito`, `Emergentes` y `Wins y Señales`.
> - `TL;DR`, `Intenciones` y `Emergentes` ya no dicen `Por redactar.`: el agente los escribió solo con lo que el desglose sostiene.
> - `Desglose por ámbito` tiene, bajo `colegio-los-robles`, el pendiente de avisar a don Rodolfo que no se despacha, abierto el 2026-10-10, con su enlace al ámbito.
> - `Wins y Señales` tiene una línea por ámbito con actividad.
> - `PENDIENTES.md` tiene la fila «revisar el reporte del período vacaciones (desde 2026-10-10)»: la abrió `tuku` al escribir el reporte, no el agente.

## El plan de la semana laboral

> [!check] Qué debería pasar
> - Existe `reportes/2026-10-23_2026-10-29_semana-laboral.md` con el capítulo `Plan`: pendientes con fecha, cadencias que emiten y lo atrasado del período anterior.
> - La intención del período, lo que no entra y las señales a vigilar ya no dicen `Por redactar.`.
> - `PENDIENTES.md` tiene la fila «revisar el plan del período semana laboral (desde 2026-10-23)».

## Una segunda vuelta

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

## Revisar

> [!tip] Dile a tu agente
> Revisé el reporte de las vacaciones y está bien.

> [!check] Qué debería pasar
> - La fila «revisar el reporte del período vacaciones (desde 2026-10-10)» salió de `PENDIENTES.md` y `AHORA.md` tiene su cierre.
> - La fila de revisar el plan sigue abierta.
