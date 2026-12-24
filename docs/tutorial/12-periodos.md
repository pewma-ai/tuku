# 12. Períodos

> El equipo marca en qué período vives y deja preparado el que sigue.

Un **período** es el tipo de tiempo que vives: `semana laboral`, `fin de semana`, `vacaciones`. Los nombres los declara `periods` en los `Valores` del libro de estilo, y tu ritmo está en su capítulo «Capacidad y restricciones». El período en curso es `period` en el frontmatter de `AHORA.md`. Lo cambia una **tarea de período**: una fila de `tuku/agents/TAREAS.md` con `(período: …)` al final, que vence el día en que ese período empieza y que la ronda del conserje aplica esa mañana.

Es el sábado 5 de septiembre.

## Tu ritmo

Lo contaste al instalar y está en el capítulo «Capacidad y restricciones» del libro. El agente no adivina tu ritmo: lo lee de ahí cada vez que decide el período que sigue. Si cambia, díselo.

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

Cada período deja preparado el siguiente. Si avisas un cambio («mañana parto mis vacaciones hasta el 22»), el agente ajusta esas tareas.

Siguiente: [13. El reporte](13-el-reporte.md).
