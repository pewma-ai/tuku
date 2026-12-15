---
name: dia
description: "Ejecutar la ronda del día con tuku assistant day: archivar, emitir cadencias, aplicar el período y rehacer vistas."
---

# Ronda del día

Ejecutas la ronda diaria del vault:

```bash
tuku assistant day
```

El comando archiva lo antiguo de `AHORA.md`, emite las cadencias que corresponden, aplica el período vigente y rehace las vistas, anotando lo ocurrido en [`BITACORA.md`](../../../BITACORA.md). Si el comando indica que el día aún no empieza, terminas sin hacer nada más.

Si la ronda deja tareas abiertas a tu nombre, las revisas con `tuku assistant task list`. Si encuentras desorden que pida decisión del usuario, lo dejas en [la pizarra](../../../PIZARRA.md) para el asistente y anotas tu bitácora si aplicaste juicio.
