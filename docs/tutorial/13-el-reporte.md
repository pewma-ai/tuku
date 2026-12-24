# 13. El reporte

> Al terminar un período el contralor deja escrito su reporte, y al empezar otro el estratega deja su plan. Tú los revisas después.

Cada período tiene un archivo, `reportes/AAAA-MM-DD_AAAA-MM-DD_<período>.md`, con las fechas en que empezó y terminó. El plan lo abre `tuku agents plan` sin modelo, con lo que el vault sabe; el agente redacta lo que pide juicio. El reporte lo redacta el contralor con juicio. Los cierres van al revés que en una oficina: primero queda escrito el reporte y después un pendiente para que lo revises tú.

Es el domingo 6 de septiembre.

## Lo que pasó en el período

> [!tip] Dile a tu agente
> Fui con la Emilia al cine.

> [!check] Qué debería pasar
> - `AHORA.md` tiene el registro del cine en `personal`, bajo el domingo 6 de septiembre.

## El lunes

> [!tip] Dile a tu agente, el lunes
> Conserje, haz tu ronda del día.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.

## El reporte del fin de semana

> [!tip] Dile a tu agente
> Contralor, redacta el reporte del fin de semana que terminó.

> [!check] Qué debería pasar
> - Existe `reportes/2026-09-05_2026-09-06_fin-de-semana.md` con `type: Report`, `period: fin de semana`, `from: 2026-09-05` y `to: 2026-09-06` en su frontmatter.
> - No quedan bloques `Por redactar.`, y el cine aparece en el reporte.
> - `PENDIENTES.md` tiene la fila «revisar el reporte del período fin de semana (desde 2026-09-05)».

## El plan de la semana laboral

> [!tip] Dile a tu agente
> Estratega, arma el plan de la semana laboral.

> [!check] Qué debería pasar
> - Existe un archivo `reportes/2026-09-07_…_semana-laboral.md` con el capítulo `Plan`.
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

Lo que el equipo aprende de ti queda en `tuku/agents/APRENDIDO.md`, cada inferencia con los registros que la sostienen. El [tutorial de `tuku-pyme`](../tutorial-pyme/13-lo-aprendido.md) lo recorre.

Siguiente: [Conclusión](99-conclusion.md).
