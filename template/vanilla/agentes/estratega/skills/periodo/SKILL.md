---
name: periodo
description: "Decidir el período de hoy o de mañana y mantener continua la cadena de tareas de período."
---

# Período de hoy y de mañana

El período en curso (`period` en `AHORA.md`) cambia por tareas de período, y cada día dejas definida la del día siguiente.

## El período de mañana

1. Lee `tuku assistant task list`: si ya hay una tarea con `(período: …)` para después de hoy, la cadena está dicha y no abres otra.
2. Si no hay ninguna, lee el ritmo del usuario en `tuku context` (el capítulo Capacidad y restricciones) y lo reciente (viajes, feriados, avisos), y decide el período de mañana entre los declarados en `periods`.
3. Déjalo con:

```bash
tuku assistant task open --body "iniciar <período>" --period "<período>" --due <fecha de mañana> --level estratega
```

Si mañana sigue el mismo período, ábrela igualmente: así la cadena no se corta.

## Tarea `decidir el período de hoy`

Si la ronda no halló tarea de período para hoy y conservó el de ayer:

1. Decide el período de hoy con los mismos criterios que el de mañana.
2. Si es distinto al de ayer, abre la tarea con `--due` de hoy y corre `tuku assistant day`, que lo aplica.
3. Cierra la tarea con `tuku assistant task close`.
