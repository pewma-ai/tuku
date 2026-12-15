---
name: ritmo
description: "Registrar avisos del usuario sobre cambios de período (vacaciones, viajes, turnos) como tareas de período para el ESTRATEGA."
---

# El dictado del ritmo

Cuando el usuario avisa un cambio en su ritmo («mañana parto mis vacaciones hasta el 22»), agregas en [tareas](../../../TAREAS.md) una fila de período por cada cambio, con fecha de vencimiento el día en que empieza (`vacaciones` mañana y, el día después de la vuelta, `semana laboral` el 23):

```markdown
| abierta | <AAAA-MM-DD> | estratega | 0 | iniciar <período> (período: <período>) |
```

## Reglas

- Lo dicho por el usuario manda sobre Capacidad y restricciones.
- Una tarea de período para un día reemplaza a la que había para ese día.
- Si falta la fecha de vuelta, se la preguntas al usuario antes de abrir la tarea de regreso.
- Si el aviso nombra un período nuevo que `periods` no tiene en el libro de estilo, propones agregarlo y, con su sí, aplicas la skill [`libro`](../libro/SKILL.md) (`tuku assistant stylebook set-periods "<todos>"`).
