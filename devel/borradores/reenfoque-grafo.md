---
type: "Draft"
title: "Reenfoque, el vault como grafo"
description: "El vault como grafo que ayuda a encontrar información: nodos gratis, aristas en el texto y tuku context como su consulta."
status: "en evaluación"
progress: "55"   # % estimado: nodos, índices OKF, aristas de ámbito y Ver además en uso en tuku-jpgil; faltan las aristas inversas, recorrer el grafo desde tuku context y la identidad estable del día
Created: "2026-11-18"
Updated: "2026-12-15"
origin: "conversación del 2026-11-16 al 2026-11-18; estado real de tuku-jpgil al 2026-12-15"
related: ["tuku-jpgil.md", "../../src/tuku/context.py", "../../src/tuku/index.py"]
---

# Reenfoque: el vault como grafo

> Es el objetivo final de TUKU: que el vault sea, matemáticamente, un grafo que ayuda a encontrar información, y que `tuku context` sea la forma de recorrerlo. Las ideas son de la conversación del 2026-11-16 al 18; el estado es el de tuku-jpgil al 2026-12-15.

## La idea

TUKU es el pasado, presente y futuro de los ámbitos de la vida del autor. El vault debe seguir vigente en veinte años, y el comando `tuku` garantiza las reglas.

- **Los nodos son los archivos Markdown y sus secciones.** No hay otra construcción: el grafo ya está en el texto.
- **El enlace es la arista, y la línea que enlaza es información.** «Decidí postergar la [mudanza](ambitos/casa.md#mudanza) hasta marzo» lleva la relación, el motivo y la fecha (por la sección del día). Sin tipos de arista ni sintaxis propia: Markdown estándar.
- **Nadie crea los nodos.** Las reglas de escritura los producen gratis: escribir bajo el encabezado de un día hace del día un nodo. El diseño de TUKU se reduce a qué reglas de escritura producen los nodos útiles.
- **Una IA extrae información recorriendo el grafo.** OKF ([okf-v03.md](../okf-v03.md)) ayuda a descubrir desde el frontmatter, sin abrir el cuerpo.

## OKF en secciones

- **El frontmatter tipa el archivo y la regla de escritura tipa sus secciones.** En `type: Logbook` (`AHORA.md`), cada encabezado de día es un nodo día y cada línea bajo él, un registro. Qué `type` usa cada archivo lo muestran los ejemplos del libro de estilo; `tuku doctor` verifica los `type` contra una tabla del capítulo «Formato OKF», pero el libro de hoy ya no trae ese capítulo, así que solo exige que `type` exista.
- **El frontmatter sirve para descubrir y el cuerpo para relacionar.** `type`, `description` y `keywords` permiten elegir qué leer; los enlaces dan las aristas.
- **Una sección que necesita frontmatter propio es un archivo.** Si pide `sources`, `status` o `verified`, se destila a nota.
- **Lo derivado se marca:** `type: Derived` con `origin` y `command` (hoy `ambitos/RESUMEN-AMBITOS.md`). Corregirlo a mano se pierde; la corrección va en la fuente.

## El grafo hoy, en tuku-jpgil

| Nodo | Cuántos | Cómo se descubre |
| --- | --- | --- |
| Ámbito: `ambitos/<camino>/<nombre>.md` | 3 raíz, 48 subámbitos, 8 archivados | `index.md` de la raíz y `tuku context scope` (árbol indentado con keywords) |
| Nota: `notas/<nombre>.md` | 265 y 25 archivadas | `notas/index.md`: una línea por nota con su ámbito y su `description` |
| Día: un encabezado de `AHORA.md` | la ventana de `archive_weeks` | `tuku context entry` |
| Pendiente: una fila de `PENDIENTES.md` | 63 | `tuku context todo` y los recuadros de `AHORA.md` y `RESUMEN-AMBITOS.md` |
| Cadencia: un capítulo de `CADENCIAS.md` | 17 | `tuku context cadence` |

Los dos `index.md` los rehace `tuku regenerate index` y son la puerta OKF: un agente lee una línea por nodo y decide qué abrir.

## Aristas

| Arista | Cómo está | Dirección inversa |
| --- | --- | --- |
| registro → ámbito | primer enlace obligatorio de la línea | materializada en la página del ámbito: `## Esta semana` (la ventana de `AHORA.md`) y `## Actividad reciente` (12 meses, fijo en código) |
| registro → nota | enlace en el cuerpo; `tuku note create` deja el registro «Escribí la nota …» | no existe |
| nota → nota y ámbito | `## Ver además`, cada enlace con su motivo (250 de 265 notas lo tienen); `scope` en el frontmatter | no existe |
| ámbito → padre e hijos | `parent` en el frontmatter; el recuadro de hijos lo escribe `tuku` | el padre lista a sus hijos |
| ámbito → resumen | transclusión `![[../RESUMEN-AMBITOS.md#^<nombre>]]` | `RESUMEN-AMBITOS.md` tiene una sección por ámbito |
| pendiente → ámbito | columna `Ámbito` de `PENDIENTES.md` | el recuadro del ámbito en `RESUMEN-AMBITOS.md` |
| registro → pendiente | `**Pendiente:** texto` al abrir; `**Pendiente:** ~~texto~~ cómo terminó` al cerrar, cada uno en su día | el cierre busca la fila por texto exacto; no enlaza al día en que se prometió |

La línea ya es la arista, y la marca (`**Señal:**`, `**Decisión:**`, `**Pendiente:**`) es su etiqueta. Los enlaces que todavía no tienen destino se escriben como texto con `( #todo link a nota)`, para que el grafo crezca sin enlaces rotos: en tuku-jpgil quedan 295.

**El hueco principal es la dirección inversa.** Desde una nota o una persona no se llega a los registros que la nombran. Solo el ámbito la tiene, y solo por el primer enlace de cada línea: una mención en el cuerpo no cuenta.

## tuku context: la consulta del grafo

`tuku context` es como un agente lee el vault sin abrir archivos. Sin tema entrega `El autor`, el período en curso, la cabecera de `AHORA.md` (los recuadros de período con su foco, de hoy, de atrasados y de 7 días), los días desde `context_since_days`, el árbol de ámbitos y los pendientes: en tuku-jpgil, unos 13 KB.

- **Las aristas salen compactas y tipadas:** `[ambito: tuku]`, `[nota: zettelkasten.md]`, `[ambito: ARCHIVADOS/antiguo]`. El agente sabe qué tipo de nodo es y cómo pedirlo, sin pagar la ruta relativa. Con eso `tuku context` bajó 30,5 % sus tokens.
- **Lee una vecindad fija:** lo reciente alrededor de hoy. No recorre: no hay cómo pedir «todo lo conectado con esta nota» ni «qué registros nombran a esta persona».
- **`tuku context note` está vacío:** responde que las notas no están en el libro, y el libro ya tiene el capítulo Nota. Es el lugar natural para recorrer desde una nota.

Para que el grafo ayude a encontrar información, `tuku context` tiene que poder partir de un nodo y devolver su vecindad: el nodo, sus aristas de salida y las de entrada, con el texto de la línea que las lleva. La inversa se calcula al leer, recorriendo el vault: no hace falta materializarla en cada archivo.

## AHORA.md

Es el archivo principal: el autor trabaja ahí. De arriba abajo, hoy:

| Sección | Fuente | Quién |
| --- | --- | --- |
| Estoy en `<período>`, con el foco de cada ámbito listado en `x-tuku-focus-scopes` | `period` del frontmatter y `x-tuku-focus` de cada ámbito | `tuku` |
| Pendientes de hoy, atrasados y de los próximos 7 días | `PENDIENTES.md` | `tuku` |
| Días, de nuevo a viejo, ventana de `archive_weeks` semanas | lo que se registra | el autor, con el agente |

La idea de noviembre ponía párrafos redactados por la IA (Plan a medio plazo, Compromisos, Último mes). Lo que entró fueron recuadros deterministas, y en el uso alcanzan para organizar el día. Al salir de la ventana, los días se archivan en `bitacoras/` y `tuku` arregla los enlaces; en tuku-jpgil todavía no hay bitácoras, porque las de mac-jpgil no se han migrado.

## Foco y objetivos

La idea era una sección `## Objetivos` en prosa libre en cada ámbito. Lo que se usa es `x-tuku-focus` en el frontmatter del ámbito (una línea: la meta o el foco actual) y `x-tuku-status` (`activo`, `en espera` o `pausado`). Los dos se ven en `RESUMEN-AMBITOS.md`, y el foco de los ámbitos que lista `x-tuku-focus-scopes` sube al recuadro del período de `AHORA.md`.

## Identidad del nodo día

El día se escribe `## Martes 15 de diciembre` en `AHORA.md`. Al archivarse cambia de archivo, y las aristas hacia el pasado son las más valiosas. `tuku` regenera los enlaces al archivar. La propuesta de un ancla única en todo lugar (`## 2026-12-15`) no se adoptó: el encabezado es legible pero no es un ancla estable, y por eso `tuku assistant learn` no puede verificar la evidencia que cita.

## Página del ámbito, coherente con AHORA.md

La página de un ámbito es `AHORA.md` filtrado por ese ámbito:

| | `AHORA.md` | página del ámbito |
| --- | --- | --- |
| arriba | período y foco | texto del autor, con `x-tuku-focus` y `x-tuku-status` en el frontmatter |
| futuro | recuadros de pendientes | su recuadro de `RESUMEN-AMBITOS.md`, transcluido |
| presente | días de la ventana | `## Esta semana`: los mismos días, solo sus registros |
| pasado | `bitacoras/` | `## Actividad reciente`, por mes |

Las ventanas siguen sin calzar:

| Ventana | Dónde | Valor en tuku-jpgil |
| --- | --- | --- |
| días en `AHORA.md` | `archive_weeks` | 2 semanas completas desde el lunes |
| pendientes de `AHORA.md` | `window_days` | 7 días hacia adelante |
| lo que lee `tuku context` | `context_since_days` | 2 días |
| `## Esta semana` del ámbito | lo que hay en `AHORA.md` | 2 a 3 semanas: el nombre no corresponde |
| `## Actividad reciente` del ámbito | `MESES_DE_ACTIVIDAD` en [scope.py](../../src/tuku/scope.py) | 12 meses, fijo en código |

Propuesta: un solo `window_days` hacia adelante y hacia atrás, y `## Esta semana` renombrada a lo que es.

## Decisiones abiertas

Viven en la [lista única](README.md#decisiones-abiertas), bajo «Reenfoque como grafo».
