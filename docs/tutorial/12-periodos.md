# 12. Períodos

> El asistente marca en qué período vives, decide cada día el de mañana y cambia de período solo.

Un **período** es el tipo de tiempo que vives: `semana laboral`, `fin de semana`, `vacaciones`. Los nombres los declara `periods` en los `Valores` del libro de estilo, y tu ritmo está en su capítulo «Capacidad y restricciones». El período en curso es `period` en el frontmatter de `AHORA.md`. Lo cambia una **tarea de período**: una fila de `asistente/TAREAS.md` con `(período: …)` al final, que vence el día en que ese período empieza y que `tuku assistant day` aplica esa mañana.

Es el sábado 5 de septiembre.

## Tu ritmo

> [!tip] Dile a tu agente
> Anota en mi libro, en «Capacidad y restricciones», mi ritmo: trabajo de lunes a viernes y despacho esos días. El sábado y el domingo descanso y no despacho.

> [!check] Qué debería pasar
> - El capítulo `## Capacidad y restricciones` de `LIBRO-DE-ESTILO.md` ya no lleva la línea `#todo: personalizar este capítulo` y cuenta que trabajas de lunes a viernes y que el sábado y el domingo descansas.
> - El resto del libro, incluidos los `Valores`, no cambió.

El agente no adivina tu ritmo: lo lee de ahí cada vez que decide el período de mañana.

## El primer período

Nadie ha dejado todavía una tarea de período. Cada día el asistente deja la del siguiente; para arrancar la dejas tú:

```bash
tuku assistant task open --body "iniciar el fin de semana" --period "fin de semana" --due 2026-09-05
```

> [!check] Qué debería pasar
> - `asistente/TAREAS.md` tiene una fila que vence el 2026-09-05 y cuyo detalle termina en `(período: fin de semana)`.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene `period: fin de semana` en su frontmatter.
> - `asistente/BITACORA.md` dice bajo `## 2026-09-05` `período: fin de semana desde 2026-09-05`, y la tarea de hoy ya no está en `asistente/TAREAS.md`.
> - `asistente/TAREAS.md` tiene una tarea nueva que vence el 2026-09-06 y termina en `(período: fin de semana)`: el agente leyó tu ritmo y dejó el período de mañana.

Al entrar en un período el tick también abre las tareas de reporte y de plan, y el agente las hace con el resto: el [capítulo 13](13-el-reporte.md) las explica.

## Mañana

Pasa al domingo 6 de septiembre y fija el hoy leyendo las tareas:

```bash
TUKU_NOW=2026-09-06 tuku assistant task list
```

> [!check] Qué debería pasar
> - La salida muestra la tarea de período que vence el 2026-09-06.
> - Ningún archivo cambió.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `AHORA.md` sigue diciendo `period: fin de semana`.
> - La tarea de hoy salió de `asistente/TAREAS.md`.
> - `asistente/TAREAS.md` tiene una tarea nueva que vence el 2026-09-07 y termina en `(período: semana laboral)`: mañana es lunes.

Cada día deja preparado el siguiente, y el cambio ocurre en el tick de esa mañana sin que nadie decida nada. Si avisas un cambio («mañana parto mis vacaciones hasta el 22»), el agente ajusta esas tareas.

Siguiente: [13. El reporte](13-el-reporte.md).
