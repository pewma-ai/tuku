# 12. El reporte

> Al terminar un período el contralor deja escrito su reporte, y al empezar otro el estratega deja su plan. Tú los revisas después.

Cada período tiene un archivo, `reportes/AAAA-MM-DD_AAAA-MM-DD_<período>.md`, con las fechas en que empezó y terminó. El plan lo abre `tuku agents plan` sin modelo, con lo que el vault sabe, y el agente redacta lo que pide juicio. El reporte lo redacta el contralor. Los cierres van al revés: primero queda escrito el reporte y después un pendiente para que lo revises tú.

## El día en que vuelve la semana laboral

Pasa al viernes 23 de octubre. Las vacaciones empezaron el 10 y hoy vence la tarea que vuelve a la semana laboral:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al viernes 23 de octubre.
>
> ```edit
> AGENTS.md: reemplaza "el sábado 10 de octubre de 2026" por "el viernes 23 de octubre de 2026"
> AGENTS.md: reemplaza "es el lunes 12" por "es el domingo 25"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-10" por "TUKU_NOW=2026-10-23"
> ```

> [!tip] Dile a tu agente
> Conserje, haz tu ronda del día.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.

## El reporte de las vacaciones

> [!tip] Dile a tu agente
> Contralor, redacta el reporte de las vacaciones que terminaron.

> [!check] Qué debería pasar
> - Existe `reportes/2026-10-10_2026-10-22_vacaciones.md` con `type: Report`, `period: vacaciones`, `from: 2026-10-10` y `to: 2026-10-22` en su frontmatter.
> - No quedan bloques `Por redactar.`, y solo dice lo que el vault sostiene.
> - `PENDIENTES.md` tiene la fila «revisar el reporte del período vacaciones (desde 2026-10-10)».

## El plan de la semana laboral

> [!tip] Dile a tu agente
> Estratega, arma el plan de la semana laboral.

> [!check] Qué debería pasar
> - Existe un archivo `reportes/2026-10-23_…_semana-laboral.md` con el capítulo `Plan`.
> - La intención del período, lo que no entra y las señales a vigilar ya no dicen `Por redactar.`.
> - `PENDIENTES.md` tiene la fila «revisar el plan del período semana laboral (desde 2026-10-23)».

## Revisar

> [!tip] Dile a tu agente
> Revisé el reporte de las vacaciones y está bien.

> [!check] Qué debería pasar
> - La fila «revisar el reporte del período vacaciones (desde 2026-10-10)» salió de `PENDIENTES.md` y `AHORA.md` tiene su cierre.
> - La fila de revisar el plan sigue abierta.

Siguiente: [13. Lo aprendido](13-lo-aprendido.md).
