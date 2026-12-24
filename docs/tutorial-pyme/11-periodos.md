# 11. Períodos

> El equipo marca en qué período vives, deja preparado el que sigue y abre lo que trae uno nuevo.

Un **período** es el tipo de tiempo que vives: `semana laboral`, `fin de semana`, `vacaciones`. Los nombres los declara el libro de estilo (`periods` en `Valores`) y el ritmo de Andrea está en su capítulo «Capacidad y restricciones». El período en curso es `period` en el frontmatter de `AHORA.md`. Lo cambia una **tarea de período**: una fila de `tuku/agents/TAREAS.md` con `(período: …)` al final, que vence el día en que ese período empieza y que la ronda del conserje aplica esa mañana.

## El viernes

Pasa al viernes 9 de octubre:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al viernes 9 de octubre.
>
> ```edit
> AGENTS.md: reemplaza "el lunes 5 de octubre de 2026" por "el viernes 9 de octubre de 2026"
> AGENTS.md: reemplaza "es el miércoles 7" por "es el domingo 11"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-05" por "TUKU_NOW=2026-10-09"
> ```

> [!tip] Dile a tu agente
> Conserje, hoy empieza la semana laboral. Haz tu ronda del día.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.
> - `tuku/agents/TAREAS.md` tiene una fila que vence el 2026-10-10 y termina en `(período: fin de semana)`: el agente leyó el ritmo de Andrea y dejó el período que sigue.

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
> - `tuku/agents/TAREAS.md` tiene una tarea con `(período: vacaciones)` que vence el 2026-10-10 y otra con `(período: semana laboral)` que vence el 2026-10-23.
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

> [!tip] Dile a tu agente
> Conserje, haz tu ronda del día y revisa las cadencias.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: vacaciones` en su frontmatter.
> - `PENDIENTES.md` tiene una fila nueva que nombra a don Rodolfo y el aviso de que no se despacha.

La cadencia «al entrar en» no la emite un comando: la evalúa el conserje.

Siguiente: [12. El reporte](12-el-reporte.md).
