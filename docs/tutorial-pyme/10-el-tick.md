# 10. El tick

> Cada mañana el asistente corre su día: abre lo que toca, lo anota en su bitácora, y si estuvo dormido no se pone a recuperar lo perdido.

El asistente tiene su rincón en `asistente/`: `TAREAS.md` es su plan de trabajo y `BITACORA.md`, lo que hizo y lo que necesita de ti. Arriba de la bitácora, `**Último día procesado:**` dice hasta dónde llegó. `tuku assistant day` es el tick: no empieza el día antes de las 06:00 (`day_starts` en el libro de estilo) y correrlo dos veces el mismo día no cambia nada.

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

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `asistente/BITACORA.md` dice `**Último día procesado:** 2026-09-05`.
> - `PENDIENTES.md` tiene las mismas filas: el pago de Previred de septiembre ya está abierto y no se abre otro.
> - No hay tareas en `asistente/TAREAS.md`.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

## Pagar

> [!tip] Dile a tu agente
> Ya pagué el Previred de septiembre.

> [!check] Qué debería pasar
> - La fila de Previred salió de `PENDIENTES.md`, y `AHORA.md` tiene el cierre del pendiente.

## TUKU duerme

Pasa al lunes 5 de octubre: el asistente no corrió en un mes.

> [!warning] Edita a mano
> Cambia el hoy de la simulación al lunes 5 de octubre.
>
> ```edit
> AGENTS.md: reemplaza "el sábado 5 de septiembre de 2026" por "el lunes 5 de octubre de 2026"
> AGENTS.md: reemplaza "es el lunes 7" por "es el miércoles 7"
> AGENTS.md: reemplaza "TUKU_NOW=2026-09-05" por "TUKU_NOW=2026-10-05"
> ```

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `asistente/BITACORA.md` dice `**Último día procesado:** 2026-10-05`.
> - Bajo `## 2026-10-05` hay una línea con `- [ ]` que cuenta que TUKU no corrió 29 días y que no emitió lo atrasado.
> - Bajo el mismo día hay una línea que dice que abrió el pendiente de Previred, que vence el 2026-10-10.
> - `PENDIENTES.md` tiene una sola fila de Previred, con `Vence` 2026-10-10.
> - La tarea `preguntar cuánto ponerse al día` se abrió: sigue en `asistente/TAREAS.md`, o el agente la cerró y la bitácora lo dice con `tarea cerrada:`.

Lo atrasado no se emite: si TUKU durmió tres meses, no abre noventa días de pagos. Anota cuántos días no corrieron y le pregunta al usuario cuánto quiere recuperar.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Ningún archivo cambió.
