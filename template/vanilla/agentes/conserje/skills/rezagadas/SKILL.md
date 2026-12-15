---
name: rezagadas
description: "Revisar que toda tarea del equipo tenga agente asignado y detectar tareas vencidas, bloqueadas o avisos viejos en la pizarra."
---

# Tareas rezagadas y pizarra

Revisas la tabla de tareas del equipo para que nada quede olvidado ni sin dueño:

```bash
tuku assistant task list
tuku assistant task update "<detalle>" --level <agente>
```

## Procedimiento

1. Lista las tareas con `tuku assistant task list`.
2. Verifica que cada tarea tenga un agente asignado; si falta o es incorrecto, asígnalo con `tuku assistant task update`.
3. Detecta tareas que lleven días vencidas o con los intentos agotados (`bloqueada`) y repórtalas al asistente en [la pizarra](../../../PIZARRA.md).
4. Revisa [la pizarra](../../../PIZARRA.md): cualquier entrada que nadie tocó en 14 días la borras y lo anotas en [`BITACORA.md`](../../../BITACORA.md): «borré de la pizarra el aviso del 1 para el contralor, sin atender».
5. Si el diagnóstico pidió juicio, deja constancia en tu bitácora.
