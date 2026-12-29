---
type: "Design"
title: "La evolución de la documentación y las especificaciones: del brief, la arquitectura y las specs a las reglas dentro del comando tuku"
description: "Cuánto se escribió para definir Tuku antes de usarlo, cómo se fue simplificando y dónde quedaron las reglas."
status: "implementado"
Created: "2026-08-01"
Updated: "2026-12-29"
---

# La evolución de la documentación y las especificaciones: del brief, la arquitectura y las specs a las reglas dentro del comando tuku

Hubo muchísimo trabajo en describir Tuku antes y mientras se construía. En su momento más grande, a fines de octubre, las especificaciones y los documentos de diseño sumaban unas 70.000 palabras, contando las versiones anteriores que se archivaban. Todo se fue cambiando y simplificando hasta que las reglas quedaron en el comando `tuku`.

```mermaid
timeline
    title Cambios de decisión
    Agosto : Brief, arquitectura, glosario y ADR : Specs como contrato : Reorganizaciones y primer archivo
    Septiembre : Brief, principios y specs separados : La spec es normativa pero provisional
    Octubre : Specs alineadas con el código : Flujo de la información en segunda versión
    Noviembre : Una sola spec, la del comando : El libro de estilo es la norma
    Diciembre : La spec es referencia débil : El diseño sale del uso : La spec del comando pasa a la documentación
```

## Nota honesta del autor

El autor quiso comenzar el desarrollo con _Spec-Driven Development_, con métodos como BMAD y otros. En la práctica no pudo dar las especificaciones de un software que es un concepto completamente nuevo y que va evolucionando con el uso.

Tuvo que orientarse más hacia el _vibe coding_, pero con retroalimentación de cómo iba funcionando. Lo que era spec pasó directamente al comando `tuku`.

## El porqué: brief, arquitectura y decisiones

**Estado: descartado** como base desde la que derivar el resto.

El primer conjunto tenía brief, arquitectura, stack técnico, despliegue, glosario y decisiones numeradas, con un orden de lectura y una regla: cada documento se justificaba por los anteriores, y lo que no pudiera derivarse de ellos revelaba una premisa faltante o un error.

Se reorganizó varias veces y se archivó como `docs/old`. Sobrevive en forma corta: un brief, unos principios y un glosario que describen el producto que existe, escritos en la voz del autor y sin salir de `docs/`.

## El qué: las especificaciones

**Estado: descartado.**

La spec era el contrato entre los datos y el programa: si el código discrepaba, el defecto estaba en el código. Hubo al menos tres generaciones: la primera por artefacto (entidades, entradas, tareas, cadencias, notas), la segunda por primitiva, partida desde un único documento de plan, y la tercera por capas, del vault al comando, con el flujo de la información en dos versiones.

Desde septiembre se declaró normativa pero provisional: dentro de un epic mandaba la spec, y entre epics mandaba el experimento. Mantener esa promesa costó mucho: cada cosa que el uso corregía había que corregirla en la spec, en el código, en las pruebas y en el tutorial. En noviembre se redujo a un solo documento, el del comando, y el libro de estilo pasó a ser la norma.

## Las reglas en el comando

**Estado: implementado.**

Terminó mandando lo que se ejecuta. El formato lo pone `tuku`, rechaza lo que no calza y `doctor` señala lo que hay que arreglar. La ayuda de cada comando es su equivalente manual, y el libro de estilo queda como guía por ejemplos para la persona.

El documento del comando describe lo que hace el programa, no lo que debería hacer, y vive en la documentación. Lo que pide juicio va en los `AGENTS.md` y las skills, contado en [cómo se escriben las reglas para el agente](reglas-para-agentes-agents-y-skills-en-la-plantilla.md).

## Lo que se aprendió

**Estado: vigente.**

Especificar en detalle un producto que todavía no se conoce fue trabajo que después hubo que rehacer o borrar. El diseño de los comandos, hecho a partir del uso, es lo que finalmente entrega las especificaciones. El método está en [cómo se construye Tuku](metodo-de-desarrollo-specs-epics-y-uso.md).

Otro aprendizaje importante del autor: lo que está en `docs/` va directamente al sitio web de la documentación de Tuku. Publicar así lo forzó a aplicar el principio de brevedad y pragmatismo.

## Fuentes

- `pre-tuku-jpg:devel/VAULT/old/`, `devel/VAULT/spec/`, `devel/VAULT/spec/old/` y `devel/VAULT/spec-anterior/`.
- [`docs/tuku.md`](../docs/tuku.md), [`docs/brief.md`](../docs/brief.md) y [`docs/principios.md`](../docs/principios.md).

## Historial del documento

- **2026-08.** Brief, arquitectura, specs y ADR desde el primer día; dos reorganizaciones antes de fin de mes.
- **2026-09.** Se separan brief, principios y spec según la pregunta que responde cada uno. La spec queda normativa y provisional.
- **2026-10.** Specs alineadas con el código y segunda versión del flujo.
- **2026-11.** La spec se reduce a la del comando y el libro de estilo es la norma.
- **2026-12, primera mitad (autor).** La spec pasa a referencia débil; el uso manda.
- **2026-12, segunda mitad (autor).** La spec del comando pasa a la documentación; los docs llevan solo lo esencial.
- **2026-12, segunda mitad (autor).** Registra que no pudo especificar un concepto nuevo: pasó a _vibe coding_ con retroalimentación del uso.
- **2026-12, segunda mitad (autor).** Registra que publicar `docs/` en el sitio lo obligó a ser breve y pragmático.
