---
type: "Draft"
title: "Reenfoque, el vault como grafo"
description: "El vault como grafo: nodos gratis, AHORA.md con vistas IA, ventanas coherentes con el ámbito."
status: "en evaluación"
progress: "40"   # % estimado: la ventana móvil y los enlaces ya existen; faltan bitácoras anuales y los objetivos
Created: "2026-11-18"
Updated: "2026-12-13"
origin: "conversación del 2026-11-16 al 2026-11-18"
related: ["tuku-jpgil.md"]
---

# Reenfoque: el vault como grafo

> Conclusiones de la conversación del 2026-11-16 al 2026-11-18. Borrador: nada de aquí es norma todavía. Objetivo: reenfocar TUKU y sacar un prototipo rápido.

## La idea

TUKU es el pasado, presente y futuro de los ámbitos de la vida del autor. El repositorio debe seguir vigente en veinte años, y el comando `tuku` garantiza las reglas.

Lo nuevo: el vault se entiende como un grafo de conocimiento, o una wiki.

- **Los nodos son los archivos Markdown y sus secciones.** No hay otra construcción: el grafo ya está en el texto.
- **El enlace es la arista, y la línea que enlaza es información.** «Decidí postergar la [mudanza](ambitos/casa.md#mudanza) hasta marzo» lleva la relación, el motivo y la fecha (por la sección del día). Sin tipos de arista ni sintaxis propia: Markdown estándar.
- **Nadie crea los nodos.** Las reglas de escritura los producen gratis: escribir bajo `## 2026-11-16` hace del día un nodo. El diseño de TUKU se reduce a qué reglas de escritura producen los nodos útiles.
- **Una IA extrae información de forma natural** recorriendo el grafo. OKF ([okf-v03.md](../okf-v03.md), [Formato OKF](../../template/vanilla/LIBRO-DE-ESTILO.md)) ayuda a descubrir conocimiento desde el frontmatter.

mac-jpgil es paralelo a TUKU y no se considera para compatibilidad hacia atrás.

## OKF en secciones

- **El frontmatter tipa el archivo y la regla de escritura tipa sus secciones.** En un archivo `type: Cycle`, cada `## 2026-11-16` es un nodo día y cada línea bajo él, un registro. Se declara una vez en `reglas/types.md`, no en cada sección.
- **El frontmatter sirve para descubrir y el cuerpo para relacionar.** `type`, `description` y `tags` permiten elegir qué leer; los enlaces dan las aristas.
- **Una sección que necesita frontmatter propio es un archivo.** Si pide `sources`, `status` o `verified`, se destila a nota.
- `generated.by` separa lo que escribe el autor de lo que genera una IA; con las vistas de `AHORA.md` pasa a ser necesario.

## Identidad del nodo día

El día es `AHORA.md#2026-11-16` o `bitacoras/2026.md#11-16`, según cuándo se lea. El mismo nodo cambia de dirección con el tiempo, y las aristas hacia el pasado son las más valiosas.

- **`tuku` regenera los enlaces** al rotar.
- Propuesta: **el mismo ancla en todo lugar** (`## 2026-11-16` también en la bitácora), para que rotar solo cambie la ruta.

## AHORA.md

Es el archivo principal: el autor trabaja ahí y procesos automáticos lo rotan. De arriba abajo:

| Sección | Fuente | Quién |
| --- | --- | --- |
| Plan, un párrafo a medio plazo | `## Objetivos` de cada ámbito | IA |
| Compromisos, un párrafo a corto plazo | `PENDIENTES.md` con fecha en los próximos `window_days` | `tuku` selecciona, la IA redacta |
| Días, de nuevo a viejo, ventana de 7 días parametrizable | lo que escribe el autor | autor |
| Último mes, un párrafo de visión | las bitácoras del último mes | IA |

- **El autor escribe solo en los días.** Las tres vistas se regeneran: corregirlas a mano se pierde, la corrección va en la fuente. Cada vista se marca como generada y `tuku doctor` detecta la edición manual.
- **Las vistas enlazan a sus fuentes**, para que `AHORA.md` sea la puerta de entrada al grafo.
- **Al agregar entradas, `tuku` rota** los días que salen de la ventana hacia `bitacoras/` y arregla los enlaces. Rotar y arreglar es determinista; reescribir los párrafos es de la IA, y `tuku` solo marca que están desactualizados.

## Objetivos

Por ámbito y ultra simples por ahora: una sección `## Objetivos` en prosa libre en la página de cada ámbito, con fecha cuando la haya. El Plan de `AHORA.md` es su síntesis.

## Aristas de un registro

Cada entrada de un día es una arista hacia el ámbito que enlaza, notas, personas y pendientes. Cómo está hoy en el repo:

| Arista | Hoy | Dirección inversa |
| --- | --- | --- |
| registro → ámbito | primer enlace obligatorio de la línea | materializada en la página del ámbito, 12 meses |
| registro → nota o persona | enlace en el cuerpo, primera mención | no existe |
| nota → otros | `## Ver además`, cada enlace con su motivo | no existe |
| registro → pendiente | marca `**pendiente**` o `(Hecho)`, sin enlace | el cierre busca la fila por texto exacto |

La línea ya es la arista y la clasificación (`decisión`, `señal`, `fricción`) ya es su etiqueta. Huecos:

1. **Backlinks en notas y personas:** una sección derivada `## Menciones`, como la actividad del ámbito.
2. **Ámbito secundario:** un enlace en el cuerpo ya es arista; el backlink del ámbito debería contar también las menciones, no solo el primer enlace.

## Pendiente

Un pendiente es la intención de un hecho futuro. Cuando se ejecuta, queda como una acción en el ámbito: la fila sale de `PENDIENTES.md` y queda el registro `(Hecho)` en el día y en el ámbito. Propuesta: el cierre enlaza al día en que se prometió, para conservar la arista intención → hecho y saber cuánto tardó.

## Página del ámbito, coherente con AHORA.md

La página de un ámbito es `AHORA.md` filtrado por ese ámbito, con las mismas ventanas:

| | `AHORA.md` | página del ámbito |
| --- | --- | --- |
| arriba | Plan (IA) | Objetivos (autor) |
| futuro | Compromisos (IA) | pendientes del ámbito (embebidos) |
| presente | días de la ventana (autor) | los mismos días, solo sus registros (derivado) |
| pasado | Último mes (IA) | actividad por mes (derivado) |

Hoy las ventanas no calzan:

| Ventana | Dónde | Valor |
| --- | --- | --- |
| días en `AHORA.md` | `archive_weeks` | 2 semanas completas desde el lunes |
| pendientes de `AHORA.md` | `window_days` | 7 días hacia adelante |
| `## Esta semana` del ámbito | lo que hay en `AHORA.md` | 2 a 3 semanas: el nombre no corresponde |
| `## Actividad reciente` del ámbito | `MESES_DE_ACTIVIDAD` en [scope.py](../../src/tuku/scope.py) | 12 meses, fijo en código |

Propuesta: un solo `window_days` hacia adelante y hacia atrás, y `## Esta semana` renombrada a lo que es.

## Decisiones abiertas

Viven en la [lista única](README.md#decisiones-abiertas), bajo «Reenfoque como grafo».
