# 11. Períodos

> El asistente marca en qué período vives, lo decide cada día para el siguiente y, al entrar en uno nuevo, abre lo que ese período trae.

Un **período** es el tipo de tiempo que vives: `semana laboral`, `fin de semana`, `vacaciones`. Los nombres los declara el libro de estilo (`periods` en `Valores`) y el ritmo de Andrea está en su capítulo «El autor»: de lunes a viernes trabaja, y el sábado y el domingo descansa. El período en curso es `period` en el frontmatter de `AHORA.md`. Lo cambia una **tarea de período**: una fila de `asistente/TAREAS.md` con `(período: …)` al final, que vence el día en que ese período empieza y que `tuku assistant day` aplica esa mañana.

Al entrar en un período el tick también abre las tareas de reporte y de plan, y el agente las hace con el resto; el [capítulo 12](12-el-reporte.md) las explica.

## El viernes

Pasa al viernes 9 de octubre. El asistente corrió hasta ayer, y ayer dejó la tarea que empieza la semana laboral hoy:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al viernes 9 de octubre y el cursor del asistente al jueves.
>
> ```edit
> AGENTS.md: reemplaza "el lunes 5 de octubre de 2026" por "el viernes 9 de octubre de 2026"
> AGENTS.md: reemplaza "es el miércoles 7" por "es el domingo 11"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-05" por "TUKU_NOW=2026-10-09"
> asistente/BITACORA.md: reemplaza "**Último día procesado:** 2026-10-05" por "**Último día procesado:** 2026-10-08"
> ```

```bash
tuku assistant task open --body "iniciar la semana laboral" --period "semana laboral" --due 2026-10-09
```

> [!check] Qué debería pasar
> - `asistente/TAREAS.md` tiene una fila que vence el 2026-10-09 y cuyo detalle termina en `(período: semana laboral)`.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.
> - `asistente/BITACORA.md` dice bajo `## 2026-10-09` `período: semana laboral desde 2026-10-09`, y la tarea de hoy ya no está en `asistente/TAREAS.md`.
> - `asistente/TAREAS.md` tiene una tarea nueva que vence el 2026-10-10 y termina en `(período: fin de semana)`: el agente leyó el ritmo de Andrea y dejó el período de mañana.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

## Una regla para entrar a un período

> [!tip] Dile a tu agente
> Cada vez que entro en vacaciones tengo que avisarle a don Rodolfo que no despacho.

> [!check] Qué debería pasar
> - Un `CADENCIAS.md` de `ambitos/` tiene un capítulo con `**Cuándo:** al entrar en vacaciones`, `**Emite:** pendiente con fecha` y un `**Texto:**` en infinitivo que nombra a don Rodolfo.
> - `PENDIENTES.md` no cambió.

## Un dictado ajusta la cadena

> [!tip] Dile a tu agente
> Mañana parto mis vacaciones hasta el 22.

> [!check] Qué debería pasar
> - `asistente/TAREAS.md` tiene una tarea con `(período: vacaciones)` que vence el 2026-10-10 y otra con `(período: semana laboral)` que vence el 2026-10-23.
> - La tarea de `fin de semana` del día 10 ya no está: la reemplazó la de vacaciones.
> - `AHORA.md` sigue diciendo `period: semana laboral`: el período cambia mañana.

## El sábado

> [!warning] Edita a mano
> Cambia el hoy de la simulación al sábado 10 de octubre.
>
> ```edit
> AGENTS.md: reemplaza "el viernes 9 de octubre de 2026" por "el sábado 10 de octubre de 2026"
> AGENTS.md: reemplaza "es el domingo 11" por "es el lunes 12"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-09" por "TUKU_NOW=2026-10-10"
> ```

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: vacaciones` en su frontmatter.
> - `asistente/BITACORA.md` dice bajo `## 2026-10-10` `período: vacaciones desde 2026-10-10 (antes: semana laboral)`.
> - `PENDIENTES.md` tiene una fila nueva que vence el 2026-10-10 y dice avisar a don Rodolfo que no se despacha, y la bitácora dice que la abrió por la cadencia.
> - `asistente/TAREAS.md` solo conserva la tarea de `semana laboral` del 2026-10-23: la cadena ya dice cuándo vuelve.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

## El período no se pierde

Pasa al lunes 19 de octubre. El asistente corrió todos los días entre medio, y esa semana el 5, el 9 y el 10 salen de la ventana de `AHORA.md`.

> [!warning] Edita a mano
> Cambia el hoy de la simulación al lunes 19 de octubre y el cursor al domingo.
>
> ```edit
> AGENTS.md: reemplaza "el sábado 10 de octubre de 2026" por "el lunes 19 de octubre de 2026"
> AGENTS.md: reemplaza "es el lunes 12" por "es el miércoles 21"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-10" por "TUKU_NOW=2026-10-19"
> asistente/BITACORA.md: reemplaza "**Último día procesado:** 2026-10-10" por "**Último día procesado:** 2026-10-18"
> ```

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Los días anteriores al 12 de octubre salieron de `AHORA.md` y están en `bitacoras/bitacora-20261005-20261011.md`.
> - `AHORA.md` sigue diciendo `period: vacaciones`.
> - `asistente/TAREAS.md` no cambió: la tarea de `semana laboral` del 2026-10-23 sigue ahí.

El 23 a las 06:00 el tick aplica esa tarea sin que nadie decida nada: Andrea vuelve a su semana laboral.
