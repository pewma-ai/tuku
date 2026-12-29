---
type: "Design"
title: "Cómo conversa el agente con la persona: sus reglas, la captura y la entrevista inicial"
description: "Qué debe hacer el agente al conversar, dónde viven esas reglas y cómo conoce a la persona."
status: "implementado"
Created: "2026-08-01"
Updated: "2026-12-29"
---

# Cómo conversa el agente con la persona: sus reglas, la captura y la entrevista inicial

La persona habla y el agente escribe. Lo que el agente debe saber para hacerlo bien está en los `AGENTS.md` del vault y en dos capítulos del libro de estilo sobre la persona.

```mermaid
timeline
    title Cambios de decisión
    Septiembre : El agente solo propone : Reglas en una carpeta aparte : Un asistente único
    Diciembre : AGENTS.md en cada carpeta : El agente decide lo operativo : Un equipo de agentes : Nace la entrevista inicial : La entrevista queda por rediseñar
```

## Capturar la intención

**Estado: implementado.**

La idea es que de una frase como «el viernes hablo con la Carla» salga un pendiente con su fecha y su ámbito, sin que la persona abra un archivo. Las primeras especificaciones clasificaban cada entrada por lo que produce: hechos, decisiones, conversación, peticiones sin camino, edición a mano y respuestas a propuestas.

Lo que quedó es más corto: un hecho por registro, sin información inferida, un compromiso en prosa se propone como pendiente y espera el sí, y lo que la persona piensa en voz alta no se escribe. Antes del 2026-12-14 el agente se limitaba a proponer; desde entonces lo operativo lo decide el agente y pregunta cuando duda.

## Las reglas del agente

**Estado: implementado.**

Las reglas se probaron en varios lugares: un documento de agente en la especificación, un despacho desde la raíz heredado del sistema anterior, con sus disparadores y sus límites en tabla, y una carpeta `reglas/` que separaba lo de Tuku de lo de la persona. La carpeta salió el 2026-12-13.

Hoy hay un `AGENTS.md` en la raíz y otro en cada carpeta con reglas, redactados en estilo telegráfico, y el rol es el de un asistente que además de registrar lleva los pendientes, trae lo olvidado y dice cómo va. El asistente único derivó después en [un equipo de agentes](equipo-de-agentes.md).

## Lo que se aprende de la persona

**Estado: implementado.**

El libro de estilo parte con `El autor`: quién es, cómo habla y cuánto quiere que intervenga el agente. Después se sumaron su capacidad y restricciones, y un modelo de usuario que el agente recibe al partir. El principio es que lo aprendido vive en el vault, de modo que el agente se puede cambiar por otro.

## La entrevista inicial

**Estado: en diseño.**

Mientras falte conocer a la persona, el agente la entrevista, una pregunta por vez, explicando para qué sirve y permitiendo postergar. La entrevista propone los primeros ámbitos, crea la nota de primeros pasos y ofrece el trabajo automático más adelante.

El autor la considera mala y la dejó para el final. Hubo un diseño aparte, que salió de `devel/` el 2026-12-28; las simulaciones mostraron además que el plan de permisos suena a jerga para una dueña de pyme y que faltaba preguntar por los temas vetados.

## Fuentes

- `pre-tuku-jpg:devel/lecciones-macjpgil.md` y `pre-tuku-jpg:devel/VAULT/agentes.md`.
- `git show 1d03bcf^:devel/borradores/entrevista.md`.

## Historial del documento

- **2026-09-04.** Especificación del flujo de información, con las familias de entrada.
- **2026-09-06.** Lecciones del sistema anterior: despacho, disparadores y límites.
- **2026-12-13 (autor).** Asistente personal proactivo, sin carpeta `reglas/`.
- **2026-12-14 (autor).** Lo operativo lo decide el agente; lo aprendido vive en el vault.
- **2026-12-15 (autor).** Los capítulos con `#todo:` disparan la entrevista; nace `Capacidad y restricciones`.
- **2026-12-27 (autor).** La entrevista se considera mala y queda para el final.
- **2026-12-28 (autor).** La instalación pasa directo a la entrevista. El diseño de la entrevista sale de `devel/`.
