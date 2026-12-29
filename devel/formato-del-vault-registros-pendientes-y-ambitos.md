---
type: "Design"
title: "Formato del vault: cómo se escriben los registros, pendientes, ámbitos y notas"
description: "El formato de los archivos que comparten la persona, su agente y el programa."
status: "implementado"
Created: "2026-08-01"
Updated: "2026-12-29"
---

# Formato del vault: cómo se escriben los registros, pendientes, ámbitos y notas

El vault es Markdown que la persona lee y puede editar, y que `tuku` sabe interpretar. El formato se diseñó dos veces: un modelo completo de entidades, y desde el 2026-12-13 uno simple, fijado con ejemplos.

```mermaid
timeline
    title Cambios de decisión
    Agosto : Modelo de entidades con identificadores : Tareas en formato posicional
    Octubre : Enlaces Markdown en lugar de wikilinks
    Diciembre : Formato simple fijado con ejemplos : El agente escribe con tuku : Bitácoras por año : Combinar registros : Resumen mensual por ámbito : Hora de creación en pendientes : Estados de ámbito permanente y pausado
```

## El modelo de entidades

**Estado: descartado.**

Los primeros ADR describían un modelo con identificadores estables para cada objeto, jerarquía derivada de las carpetas sin declarar el padre, tipos de entidad libres, tareas en formato posicional con los campos del programa en un comentario HTML y una separación estricta entre archivos canónicos y vistas derivadas.

Lo reemplazó un formato que se lee sin conocer el modelo: líneas, tablas y enlaces corrientes. Sobrevivió la idea más importante, que cada cosa tiene una sola fuente y lo demás se deriva de ella.

## Registro

**Estado: implementado.**

Un registro es un hecho en una línea, con su ámbito y su hora, que puede ser vaga como «tarde». Los días recientes son del autor y se editan libremente, y `tuku` guarda un espejo por año.

El autor quiso además combinar registros, porque había tenido que juntar muchos a mano, y cargar un día completo de una vez desde una tabla.

## Pendientes

**Estado: implementado.**

Cerrar un pendiente conserva su texto tachado y agrega qué pasó, porque el autor siempre da la razón; una marca aparte de «hecho» desapareció.

Se descartó copiar el pendiente con fecha bajo su día, porque los días futuros ensuciaban lo reciente: basta una ventana de los próximos.

## Ámbitos y notas

**Estado: implementado.**

Un ámbito es un tema de la vida o el trabajo de la persona, con su página, y puede colgar de otro, lo que se declara en su front matter. Tiene foco, estado y palabras clave. Su página muestra la actividad reciente y, para lo anterior, un resumen por mes cerrado que no se reescribe.

La creación de una nota queda como un registro común, sin clasificación nueva. Los tipos de nota se dejaron para después.

## Lo que hace cumplir el formato

**Estado: implementado.**

La carga del formato la lleva `tuku`: el agente escribe con comandos, el libro de estilo es una guía por ejemplos y, si algo no calza, `tuku doctor` lo señala para que el agente lo arregle. La lección fue no cargar ese trabajo a la persona ni a la memoria del agente.

## Fuentes

- `pre-tuku-jpg:devel/VAULT/old/decisiones/` (ADR 0001 a 0014) y `pre-tuku-jpg:devel/VAULT/spec-anterior/`.
- Decisiones del autor en las sesiones de trabajo del 2026-12-13 al 2026-12-28.

## Historial del documento

- **2026-08-01.** Modelo de entidades en los ADR 0001 a 0014.
- **2026-10-15 (autor).** Enlaces Markdown en lugar de wikilinks.
- **2026-12-13 (autor). Se simplifica el formato** a partir del juego en `tuku-pyme`: registro, pendiente y ámbito se fijan con ejemplos.
- **2026-12-13 (autor).** El agente escribe solo con `tuku`, sin carpeta de reglas ni versión del vault.
- **2026-12-13 (autor).** No se copia el pendiente con fecha bajo su día.
- **2026-12-15 (autor).** Bitácoras por año, `entry merge`, hora vaga, lote desde tabla y página de ámbito progresiva.
- **2026-12-28 (autor).** Fecha y hora de creación en `PENDIENTES.md`, sin columna de cadencia; `permanente` y `pausado` como estados de ámbito.
