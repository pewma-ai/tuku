---
type: "Design"
title: "El vault como grafo"
description: "El vault como grafo que ayuda a encontrar información: nodos gratis, aristas en el texto y tuku context como su consulta."
status: "en diseño"
progress: "55"   # % estimado: nodos, índices OKF y aristas de ámbito y Ver además en uso; faltan las inversas, recorrer el grafo desde tuku context y la identidad estable del día
Created: "2026-11-18"
Updated: "2026-12-29"
---

# El vault como grafo

> Es el objetivo final de Tuku: que el vault sea un grafo que ayuda a encontrar información, y que `tuku context` sea la forma de recorrerlo.

## La idea

Tuku es el pasado, presente y futuro de los ámbitos de la vida del autor. El vault debe seguir vigente en veinte años, y `tuku` garantiza las reglas.

- **Los nodos son los archivos Markdown y sus secciones.** El grafo ya está en el texto.
- **El enlace es la arista, y la línea que enlaza es información.** «Decidí postergar la mudanza hasta marzo», con un enlace a `ambitos/casa.md`, lleva la relación, el motivo y la fecha (por la sección del día). Markdown estándar, sin tipos de arista ni sintaxis propia.
- **Los nodos salen gratis de las reglas de escritura:** escribir bajo el encabezado de un día hace del día un nodo. Diseñar Tuku es decidir qué reglas producen los nodos útiles.
- **El frontmatter sirve para descubrir y el cuerpo para relacionar** ([OKF](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)). Una sección que necesita frontmatter propio es un archivo.

## El grafo hoy

| Nodo | Cómo se descubre |
| --- | --- |
| Ámbito | `index.md` y `tuku context scope` |
| Nota | `notas/index.md`: una línea por nota con su ámbito y su `description` |
| Día: un encabezado de `AHORA.md` | `tuku context entry` |
| Pendiente: una fila de `PENDIENTES.md` | `tuku context todo` y los recuadros de `AHORA.md` |
| Cadencia: un capítulo de `CADENCIAS.md` | `tuku context cadence` |

| Arista | Cómo está | Inversa |
| --- | --- | --- |
| registro → ámbito | primer enlace de la línea | en la página del ámbito |
| registro → nota | enlace en el cuerpo | no existe |
| nota → nota y ámbito | `## Ver además` y `scope` | no existe |
| ámbito → padre | `parent` | el padre lista a sus hijos |
| pendiente → ámbito | columna `Ámbito` | el recuadro del ámbito |
| registro → pendiente | marca `**Pendiente:**` al abrir y al cerrar | no hay enlace al día en que se prometió |

## Lo que falta

- **La dirección inversa** es el hueco principal. Desde una nota o una persona no se llega a los registros que la nombran; solo el ámbito la tiene, y solo por el primer enlace de cada línea.
- **Recorrer desde `tuku context`.** Lee una vecindad fija, lo reciente alrededor de hoy. Tiene que poder partir de un nodo y devolver sus aristas de salida y de entrada, con la línea que las lleva. `tuku context note` está vacío y es el lugar natural para empezar.
- **Identidad del día.** `## Martes 15 de diciembre` cambia de archivo al archivarse. `tuku` rehace los enlaces, pero el encabezado no es un ancla estable.
- **Una sola ventana.** Los pendientes miran `window_days` (7) hacia adelante, `tuku context` lee `context_since_days` (2) hacia atrás, `AHORA.md` guarda `archive_weeks` (2) y la página del ámbito, `scope_days` (30).

Las preguntas sin decidir están en la [lista de TODO](../TODO.md#grafo).

## Historial del documento

- **2026-10-15 (autor).** Enlaces Markdown en lugar de wikilinks.
- **2026-11-18.** Nace la idea: los nodos son archivos y secciones, el enlace es la arista y la línea que enlaza es información.
- **2026-12-15 (autor).** El vault como grafo es la meta de Tuku, con `tuku context` como pieza central.
- **2026-12-29.** El borrador se condensa en este documento y sus preguntas abiertas pasan a `TODO.md`.
