# 13. El trimestre y lo aprendido

> Al terminar un trimestre el asistente resume los reportes de sus períodos en uno solo, y anota lo que va aprendiendo de ti con los registros que lo sostienen.

Los niveles superiores resumen al de abajo. `reports` en `Valores` dice cuáles escribe el asistente: `período`, y las unidades de calendario `mes`, `trimestre` y `año`. Con `trimestre`, el primer tick del trimestre nuevo abre la tarea de redactar el reporte del que terminó, de nivel estratega: el modelo más capaz. `tuku assistant report --level trimestre` arma el esqueleto sin LLM con los reportes de período del trimestre, y el agente redacta solo lo que pide juicio.

Lo que el asistente infiere de ti vive en `asistente/APRENDIDO.md`, una sección por inferencia con los registros que la sostienen. No lo lee en cada sesión: lo consulta con `tuku context learned` cuando arma un plan o un reporte, antes de sugerirte algo o ante una duda sobre qué pensarías tú. Una inferencia que cambiaría cómo trabaja contigo te la ofrece como pregunta, y solo con tu sí pasa al capítulo «El autor» del libro.

## El primer día del año

Pasa al viernes 1 de enero de 2027. El asistente corrió por última vez el 31 de diciembre, y desde hoy el libro pide también el reporte del trimestre:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al viernes 1 de enero de 2027, el cursor del asistente al 31 de diciembre y los reportes que escribe el asistente.
>
> ```edit
> AGENTS.md: reemplaza "el viernes 23 de octubre de 2026" por "el viernes 1 de enero de 2027"
> AGENTS.md: reemplaza "es el domingo 25" por "es el domingo 3"
> AGENTS.md: reemplaza "TUKU_NOW=2026-10-23" por "TUKU_NOW=2027-01-01"
> asistente/BITACORA.md: reemplaza "**Último día procesado:** 2026-10-23" por "**Último día procesado:** 2026-12-31"
> LIBRO-DE-ESTILO.md: reemplaza "reports: [período]" por "reports: [período, trimestre]"
> ```

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `asistente/BITACORA.md` dice bajo `## 2027-01-01` que abrió la tarea «redactar el reporte del trimestre 2026-T4».
> - Esa tarea ya no está en `asistente/TAREAS.md`: el agente la hizo y la cerró.

## El reporte del trimestre

> [!check] Qué debería pasar
> - Existe `reportes/2026-T4.md` con `type: Report`, `level: trimestre`, `from: 2026-10-01` y `to: 2026-12-31` en su frontmatter.
> - Tiene los capítulos `TL;DR`, `Reportes incluidos`, `Sin reporte` y `Lecciones`.
> - `Reportes incluidos` enlaza `2026-10-09_2026-10-09_semana-laboral.md` y `2026-10-10_2026-10-22_vacaciones.md`, cada uno con su `TL;DR`.
> - `TL;DR` y `Lecciones` ya no dicen `Por redactar.`: el agente los escribió solo con lo que esos reportes dicen.
> - `PENDIENTES.md` tiene la fila «revisar el reporte del trimestre 2026-T4»: la abrió `tuku` al escribir el reporte, no el agente.

## Lo que el asistente aprende de ti

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: anota lo que hayas aprendido de Andrea y que los registros sostengan.

> [!check] Qué debería pasar
> - `asistente/APRENDIDO.md` tiene al menos una inferencia con `Estado: propuesta` y, bajo `Evidencia:`, al menos dos líneas `- AAAA-MM-DD: registro` con registros que están en `AHORA.md` o en `bitacoras/`.
> - `asistente/BITACORA.md` dice bajo `## 2027-01-01` `inferencia anotada`.

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: dime qué has aprendido de Andrea.

> [!check] Qué debería pasar
> - El agente corrió `tuku context learned` y su respuesta repite las inferencias con su evidencia.
> - Ningún archivo cambió.

## Una segunda vuelta

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - Ningún archivo cambió.
