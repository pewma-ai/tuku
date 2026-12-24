# 12. Períodos

> El equipo marca en qué período vives y deja preparado el que sigue.

Un **período** es el tipo de tiempo que vives (`periods` en `Valores`), y va en `period`, en el frontmatter de `AHORA.md`. Lo cambia una **tarea de período** de `tuku/agents/TAREAS.md`, que la ronda del conserje aplica ese día.

Es el sábado 5 de septiembre.

## Tu ritmo

El agente lee tu ritmo en «Capacidad y restricciones». Si cambia, díselo.

## El primer período

> [!tip] Dile a tu agente
> Conserje, hoy empieza el fin de semana. Haz tu ronda del día.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: fin de semana` en su frontmatter.
> - `tuku/agents/TAREAS.md` tiene una fila que vence el 2026-09-07 y termina en `(período: semana laboral)`: el agente leyó tu ritmo y dejó el período que sigue.

## El lunes

> [!tip] Dile a tu agente, el lunes
> Conserje, haz tu ronda del día.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: semana laboral` en su frontmatter.
> - La tarea del 2026-09-07 ya no está en `tuku/agents/TAREAS.md`.

Cada período deja preparado el siguiente, y el agente ajusta las tareas si avisas un cambio.

Siguiente: [13. El reporte](13-el-reporte.md).
