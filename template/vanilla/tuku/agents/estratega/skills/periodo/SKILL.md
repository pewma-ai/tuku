---
name: periodo
description: "Decidir el período de hoy o de mañana y mantener continua la cadena de tareas de período."
---

SKILL deshabilitado por ahora, necesita refactor: no ejecutes sus pasos; solo anota la invocación omitida en BITACORA.md, cierra su fila en TAREAS.md si aplica, y termina. #TUKU-REFACTOR

# Período de hoy y de mañana

El período en curso (`period` en `AHORA.md`) cambia por tareas de período, y cada día dejas definida la del día siguiente.

## El período de mañana

1. Revisa `TAREAS.md`: si ya hay una tarea con `(período: …)` para después de hoy, la cadena está dicha y no abres otra.
2. Si no hay ninguna, lee el ritmo del usuario en `tuku context` (el capítulo Capacidad y restricciones) y lo reciente (viajes, feriados, avisos), y decide el período de mañana entre los declarados en `periods`.
3. Agrega la fila en `TAREAS.md`:

```markdown
| abierta | <fecha de mañana> | estratega | 0 | | iniciar <período> (período: <período>) |
```

Si mañana sigue el mismo período, ábrela igualmente: así la cadena no se corta.

## Tarea `decidir el período de hoy`

Si la ronda no halló tarea de período para hoy y conservó el de ayer:

1. Decide el período de hoy con los mismos criterios que el de mañana.
2. Si es distinto al de ayer, agrega la tarea en `TAREAS.md` con la fecha de hoy y corre `tuku agents day`, que lo aplica.
3. Cierra la tarea borrando su fila de `TAREAS.md`.

#TUKU-FIX
