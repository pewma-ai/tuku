# 10. La ronda del día

> El conserje corre su día: aplica el período, poda lo viejo, lo anota en su bitácora y abre lo que toca.

El equipo de agentes tiene su rincón en `tuku/agents/`: `TAREAS.md` es su plan de trabajo, `BITACORA.md` lo que hizo y `PIZARRA.md` sus avisos. Arriba de la bitácora, `**Último día procesado:**` dice hasta dónde llegó. `tuku agents day` es la ronda: no empieza el día antes de las 06:00 (`day_starts` en el libro de estilo) y correrlo dos veces el mismo día no cambia nada.

## Un día sin novedades

Pasa al sábado 5 de septiembre:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al sábado 5 de septiembre.
>
> ```edit
> AGENTS.md: reemplaza "el viernes 4 de septiembre de 2026" por "el sábado 5 de septiembre de 2026"
> AGENTS.md: reemplaza "es el domingo 6" por "es el lunes 7"
> AGENTS.md: reemplaza "TUKU_NOW=2026-09-04" por "TUKU_NOW=2026-09-05"
> ```

> [!tip] Dile a tu agente
> Conserje, haz tu ronda del día.

> [!check] Qué debería pasar
> - `tuku/agents/BITACORA.md` dice `**Último día procesado:** 2026-09-05`.
> - `PENDIENTES.md` tiene las mismas filas: el pago de Previred de septiembre ya está abierto y no se abre otro.

## Pagar

> [!tip] Dile a tu agente
> Ya pagué el Previred de septiembre.

> [!check] Qué debería pasar
> - La fila de Previred salió de `PENDIENTES.md`, y `AHORA.md` tiene el cierre del pendiente.

## Un mes sin ronda

Pasa al lunes 5 de octubre: el conserje no corrió en un mes.

> [!warning] Edita a mano
> Cambia el hoy de la simulación al lunes 5 de octubre.
>
> ```edit
> AGENTS.md: reemplaza "el sábado 5 de septiembre de 2026" por "el lunes 5 de octubre de 2026"
> AGENTS.md: reemplaza "es el lunes 7" por "es el miércoles 7"
> AGENTS.md: reemplaza "TUKU_NOW=2026-09-05" por "TUKU_NOW=2026-10-05"
> ```

> [!tip] Dile a tu agente
> Conserje, haz tu ronda del día y revisa las cadencias.

> [!check] Qué debería pasar
> - `tuku/agents/BITACORA.md` dice `**Último día procesado:** 2026-10-05`.
> - `PENDIENTES.md` tiene una sola fila de Previred, con `Vence` 2026-10-10.

Lo atrasado no se emite: una cadencia abre lo que viene, no los pagos de los días que nadie miró.

Siguiente: [11. Períodos](11-periodos.md).
