---
name: reporte
description: "Redactar el reporte de un período terminado o de un nivel de calendario (mes, trimestre o año) con tuku agents report."
---

# Reporte

Redacta el reporte de un período terminado o el agregado de un mes, trimestre o año, estrictamente con los datos que el archivo y el vault sostienen. La estructura la fija el comando; [template_reporte.md](template_reporte.md) solo sirve de guía de tono y de callouts por veredicto (`[!success]` cumplida, `[!info]` avanzó, `[!warning]` en riesgo, `[!caution]` sin avance).

## Reporte de período (`redactar el reporte del período <X> terminado`)

1. Corre `tuku agents report` (si la bitácora del equipo no registra un período cerrado, el comando rechaza: pásale el rango de la tarea con `--from AAAA-MM-DD --to AAAA-MM-DD --period <X>`). Escribe `reportes/AAAA-MM-DD-<período>.md` con los capítulos armados y dice en cuáles queda `Por redactar.`; también abre el pendiente para que el usuario lo revise, así que no abras otro.
2. Lee el archivo entero y corre `tuku context learned`. Edita el archivo solo para reemplazar cada `Por redactar.`; incluye en el texto a reemplazar el título que lo precede, así es único. `Desglose por ámbito` y `Wins y Señales` los rehace el comando: no los toques.
3. Redacta con lo que el archivo sostiene y nada más:
   - **TL;DR:** tres frases con lo logrado, lo que se desvió y lo aprendido.
   - **Intenciones:** las del capítulo `Plan`, cada una con su veredicto (`cumplida`, `avanzó`, `en riesgo`, `sin avance`) y su siguiente acción; si el plan no las dice, escribe `El plan no declaró intenciones.`.
   - **Emergentes:** lo del desglose que el plan no mencionaba; si no hay, `Nada fuera del plan.`. Si el plan no declaró intenciones, escribe `Sin plan: no hay contra qué comparar.`.
   - Un dato que el archivo no trae no se inventa: se dice que no hubo o se omite.
   - Escribe en la voz del capítulo [El autor](../../../../LIBRO-DE-ESTILO.md#el-autor) del libro (primera persona), nunca en segunda persona.

## Reporte de calendario (`redactar el reporte del trimestre <X>`, `del año <X>` o `del mes <X>`)

Solo si `reports` en los [Valores](../../../../LIBRO-DE-ESTILO.md#valores) incluye ese nivel. Un nivel de calendario cerró y falta su reporte, que resume los reportes de abajo:

1. Corre `tuku agents report --level <trimestre|año|mes> --for <X>`, con el nivel y el nombre del detalle de la tarea (por ejemplo `--level trimestre --for 2026-T4`). Escribe `reportes/<X>.md` con `Reportes incluidos` y `Sin reporte`, y abre el pendiente de revisión: no abras otro.
2. Lee el archivo entero y corre `tuku context learned`. Reemplaza solo los `Por redactar.` de `TL;DR` y `Lecciones`, con el título que los precede. `Reportes incluidos` y `Sin reporte` los rehace el comando: no los toques.
3. Redacta con lo que los reportes incluidos sostienen:
   - **TL;DR:** tres frases con lo logrado, lo que se desvió y lo aprendido en el rango, sacadas de los TL;DR que el archivo trae.
   - **Lecciones:** lo que se repite en dos o más de esos reportes, con el enlace de cada uno; si nada se repite, `Sin lecciones: lo propone el usuario al revisar.`.
   - Un reporte de abajo sin redactar no se inventa: se dice que falta.
4. Si un patrón te sostiene una inferencia sobre el usuario, déjasela al ESTRATEGA en [la pizarra](../../../PIZARRA.md).

## Al cerrar

1. Escribe tu bitácora en `agents/contralor/bitacora/AAAA-MM-DD-reporte-<período>.md` con [template_bitacora.md](../../../template_bitacora.md).
2. Anota una línea con `tuku agents log --body "📊 reporte <X> redactado ([bitácora](contralor/bitacora/AAAA-MM-DD-reporte-<período>.md))"`.
3. Borra la fila de la tarea en [tareas](../../../TAREAS.md).
