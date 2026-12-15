---
name: proximo-periodo
description: "Inferir cuándo comienza el próximo período del usuario y registrarlo en TAREAS.md si aún no existe una tarea futura."
---

# Próximo período

Cada día verificas que el próximo cambio de período del usuario quede programado en [TAREAS.md](../../../TAREAS.md).

## Procedimiento

1. Revisa [TAREAS.md](../../../TAREAS.md): si ya existe una tarea abierta en el futuro para el próximo cambio de período (`(período: …)`), omite y termina.
2. Si no hay ninguna, revisa las cadencias del usuario (`tuku context cadence`) y `Capacidad y restricciones` en `tuku context` (además de registros recientes sobre viajes, feriados o avisos) para inferir cuándo comienza el próximo período y cuál será entre los declarados en `periods`.
3. Registra la fila correspondiente en [TAREAS.md](../../../TAREAS.md):

```markdown
| abierta | <AAAA-MM-DD> | conserje | 0 | iniciar <período> (período: <período>) |
```
