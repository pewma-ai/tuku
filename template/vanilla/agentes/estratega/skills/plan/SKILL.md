---
name: plan
description: "Redactar el plan de un período con tuku assistant plan reemplazando solo los bloques Por redactar."
---

# Plan del período

Atiende la tarea `redactar el plan del período <Y>` armando el capítulo `Plan` del reporte del período con la evidencia del vault.

## Procedimiento

1. Corre `tuku assistant plan`. Escribe el capítulo `Plan` de `reportes/AAAA-MM-DD-<período>.md` con los pendientes con fecha, las cadencias y lo atrasado, y abre el pendiente de revisión para el usuario: no abras otro.
2. Lee el archivo generado y corre `tuku context learned` y `tuku context`.
3. Reemplaza cada `Por redactar.` (incluyendo su título delante para que el reemplazo sea único) en:
   - `Intención del período`
   - `Lo que no entra`
   - `Señales a vigilar`
   Redacta solo con lo que esas listas, `tuku context` y `tuku context learned` sostienen. Si no hay base suficiente para una sección, escribe `Sin definir: lo propone el usuario al revisar.`.
4. Escribe tu bitácora y cierra la tarea con `tuku assistant task close "<detalle>" --reason "plan escrito"`.
