---
name: ritmo
description: "Registrar avisos del usuario sobre cambios de período (vacaciones, viajes, turnos) como tareas de período en TAREAS.md."
---

# El dictado del ritmo

Cuando el usuario avisa un cambio en su ritmo («mañana parto mis vacaciones hasta el 22»), agregas en [tareas](../../../TAREAS.md) una fila de período por cada cambio, con vencimiento el día en que empieza, a las 06:00 (`vacaciones` mañana y, el día después de la vuelta, el período de regreso el 23). La ronda del CONSERJE la aplica con `tuku agents day`.

```markdown
| abierta | <AAAA-MM-DD> 06:00 | conserje | 0 | iniciar <período> (período: <período>) |
```

## Reglas

- Lo dicho por el usuario manda sobre Capacidad y restricciones.
- **El período de regreso** es el que el usuario diga o, si no lo dice, el que tenía antes del aviso, siempre uno de `periods`. Si no se sabe, se lo preguntas.
- Una tarea de período para un día reemplaza a la que había para ese día. Las tareas de período con vencimiento entre el inicio y el regreso se borran, porque ya no calzan con el nuevo ritmo: dilo en una frase al usuario.
- Si falta la fecha de vuelta, se la preguntas al usuario antes de abrir la tarea de regreso.
- Si el aviso nombra un período nuevo que `periods` no tiene en el libro de estilo, propones agregarlo y, con su sí, aplicas la skill [`libro`](../libro/SKILL.md).
