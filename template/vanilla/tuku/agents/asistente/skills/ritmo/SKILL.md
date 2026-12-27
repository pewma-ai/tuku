---
name: "ritmo"
description: "Registrar avisos del usuario sobre cambios de período (vacaciones, viajes, turnos) como tareas de período en TAREAS.md."
---

# El dictado del ritmo

Ante aviso de cambio de ritmo («mañana parto vacaciones hasta el 22»), agregar en [`TAREAS.md`](../../../TAREAS.md) una fila por cambio (inicio y regreso al día siguiente de volver), venciendo a las `06:00` del día correspondiente. El CONSERJE las aplica con `tuku agents day`.

```markdown
| abierta | <AAAA-MM-DD> 06:00 | conserje | 0 | | iniciar <período> (período: <período>) |
```

## Reglas

- **Precedencia:** lo dicho por el usuario prevalece sobre [`Capacidad y restricciones`](../../../../../LIBRO-DE-ESTILO.md#capacidad-y-restricciones).
- **Regreso:** usar el período indicado por el usuario o, por defecto, el vigente antes del aviso (siempre dentro de `periods` en [`Valores`](../../../../../LIBRO-DE-ESTILO.md#valores)); si no consta, preguntar. Sin fecha de vuelta, preguntar antes de crear la fila de regreso.
- **Colisiones:** una fila nueva reemplaza la de ese mismo día. Borrar filas de período que queden entre inicio y regreso e informarlo en una frase al usuario.
- **Período nuevo:** si no existe en `periods`, proponer agregarlo y, con el sí, ejecutar skill [`libro`](../libro/SKILL.md).
