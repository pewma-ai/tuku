---
name: reporte
description: "Redactar con juicio el reporte de un período terminado, siguiendo template_reporte.md."
x-tuku-origin: "tuku"
---

# Reporte

Redactas el reporte de un período terminado como lo haría el usuario: con juicio, estrictamente con lo que el vault sostiene y siguiendo [template_reporte.md](template_reporte.md), cuyos comentarios dicen qué va en cada parte. No hay comando que arme el archivo: lo escribes tú.

## Reporte de período (`redactar el reporte del período <X> terminado`)

1. **El rango.** Busca en `BITACORA.md` la línea `período: <X> desde AAAA-MM-DD` y la del período siguiente: el reporte cubre del primer día al último antes de ese cambio. Si no están, pregúntale las fechas al usuario en `PIZARRA.md` y termina.
2. **El archivo.** `reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md`, con la fecha en que el período empezó y la fecha en que terminó, y el período en minúsculas, sin acentos y con guiones (`fin-de-semana`), como lo nombra `tuku agents plan`. Si ya existe (lo deja `tuku agents plan`), su capítulo `Plan` es la base del Capítulo 1 del template: intenciones, restricciones y señales a vigilar; reescríbelo en la forma del template sin cambiar lo que dice. Si no existe, créalo copiando el template, con su frontmatter (`type: Report`, `date`, `from`, `to`, `period`, `description`).
3. **Lee lo que pasó.** `tuku context entry --since <from>` (ignora lo posterior a `to`), `tuku context todo` para los pendientes abiertos y cerrados, `tuku context scope` para los ámbitos, `tuku context learned` y `tuku context style` para el ritmo y las restricciones declaradas.
4. **Redacta** el reporte completo con las reglas del template:
   - **Veredicto por intención:** `cumplida`, `avanzó`, `en riesgo` o `sin avance`, con el callout que corresponde, la evidencia y la siguiente acción.
   - **Desglose por intención y ámbito:** solo pendientes aún abiertos y la actividad ejecutada, con los enlaces Markdown tal cual aparecen en los registros, sin fechas ni prefijo de ámbito.
   - **Emergentes:** lo relevante que el plan no mencionaba. Si el plan no declaró intenciones, dilo y usa solo Emergentes.
   - **Wins y Señales estratégicas:** los de peso real, con el porqué de cada uno; nada de tareas menores.
   - Un dato que el vault no trae no se inventa: se dice que no hubo o se omite el bloque.
   - Escribe en la voz del capítulo [El autor](../../../../../LIBRO-DE-ESTILO.md#el-autor) del libro (primera persona), nunca en segunda persona, conciso y sin adornos.
5. **Revisión.** Abre el pendiente para el usuario: `tuku todo open --body "revisar el reporte del período <X> (desde AAAA-MM-DD)"`.

Los reportes de mes, trimestre o año no tienen procedimiento todavía: si llega una tarea así, avisa al usuario en la pizarra y termina.

## Al cerrar

1. Escribe tu bitácora en `tuku/agents/reportero/bitacora/AAAA-MM-DD-reporte-<período>.md` con [template_bitacora.md](../../../template_bitacora.md).
2. Anota una línea con `tuku agents log --body "📊 reporte <X> redactado ([bitácora](reportero/bitacora/AAAA-MM-DD-reporte-<período>.md))"`.
3. Cierra la tarea: `tuku agents done reportero`.
