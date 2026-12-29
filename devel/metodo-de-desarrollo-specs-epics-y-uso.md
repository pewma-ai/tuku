---
type: "Design"
title: "Cómo se construye Tuku: de las especificaciones y los epics a desarrollar desde el uso"
description: "Los métodos de desarrollo que se probaron, sus pruebas y sus documentos."
status: "vigente"
Created: "2026-08-01"
Updated: "2026-12-29"
---

# Cómo se construye Tuku: de las especificaciones y los epics a desarrollar desde el uso

Tuku cambió de método dos veces: partió por especificar antes de programar, pasó a epics guiados por experimentos y desde el 2026-12-13 se construye desde el uso.

```mermaid
timeline
    title Cambios de decisión
    Agosto : Especificar antes de programar
    Septiembre : Epics guiados por experimentos
    Diciembre : Desarrollar desde el uso : Roadmap por hitos : Un solo tutorial : Sin roadmap, una lista de pendientes : Sin Hypothesis
```

## El principal aprendizaje del autor

Sobreespecificar un producto que todavía no se conoce resultó inútil y consumió muchísimo tiempo.

Lo que sirvió fue migrar al formato de Tuku el método MaC propio, desarrollado también este año. La migración permitió corregir errores sobre la marcha y, a partir del uso real de un vault, ir hacia atrás hasta los comandos que aseguran el formato. El diseño de esos comandos es lo que finalmente entrega las especificaciones: llegan al final, desde el uso, y no antes.

El autor no sabe si esto aplica a todos los proyectos; en Tuku funcionó muy bien.

## Especificar antes de programar

**Estado: descartado.**

El repositorio nació con una carpeta `spec/`, decisiones de arquitectura numeradas (ADR) en `docs/decisiones/` y un brief: primero se escribía el diseño completo y después el programa. La especificación era normativa y el código la obedecía.

Duró mientras no hubo uso. El diseño acumulaba piezas que nadie había probado, y el 2026-09-04 se separó la especificación del plan de fases para que la experiencia pudiera corregirla. De todo eso, `spec/tuku.md` quedó como referencia débil: recuerda lo que se pensó.

## Epics guiados por experimentos

**Estado: descartado.**

El plan cortaba de dos formas: las fases por primitiva (registro, pendientes, ámbitos, cadencias, notas) y los epics por el estado inicial del vault. Cada epic se abría escribiendo a la vez sus escenarios de prueba y su capítulo del tutorial, que era la promesa a quien lo iba a usar. El principio era que el experimento manda sobre el libro y sobre la especificación.

El orden iba de lo determinista a lo agéntico, porque un tramo determinista corre gratis y uno con modelo cuesta y no repite resultado. El autor dejó los epics porque su arquitectura quedó demasiado rígida. La idea de escenarios y tutorial por adelantado se fue con ellos; la separación entre lo determinista y lo agéntico sigue.

## Desarrollar desde el uso

**Estado: vigente.**

El uso manda. El autor juega con un vault real o simulado, dicta las reglas sobre lo que ve y de ahí salen el libro de estilo, los `AGENTS.md` y el código. Viene de la experiencia con un proyecto anterior: con un ejemplo terminado, el agente infiere las reglas y las replica. Los vaults de simulación `tuku-pyme` y `tuku-faena` representan los perfiles del corpus, y `tuku-jpgil` es el vault real.

Al principio se reemplazaron los epics por un roadmap de tres hitos (personal, estrategia, organización). El 2026-12-28 el roadmap salió porque ya no aportaba, y quedó una sola lista, `TODO.md`, con las decisiones abiertas marcadas.

## Pruebas y tutoriales

**Estado: vigente.**

Las pruebas sin modelo cubren lo determinista y corren siempre. Los tutoriales con agente miden lo agéntico, son caros y se corren solo cuando el autor lo pide, con Sonnet en `low`. Ante un choque entre un tutorial y un `AGENTS.md`, manda el `AGENTS.md`.

El tutorial pasó por varias formas: capítulos por epic, dos tutoriales (simple y pyme) con un mismo corredor y, desde el 2026-12-27, uno solo para quien tiene un agente y Obsidian y no conoce Tuku. Se evaluó además Hypothesis para mejorar las pruebas, y [se descartó](evaluacion-de-hypothesis.md).

## Fuentes

- `pre-tuku-jpg:devel/epics.md` y `pre-tuku-jpg:devel/iteraciones/`.
- `git show 1d03bcf^:devel/roadmap.md`.

## Historial del documento

- **2026-08-01.** Repositorio con `spec/`, ADR y brief antes de tener programa.
- **2026-09-04.** Se separa la especificación normativa del plan de fases y nace el epic 1.
- **2026-09-07.** Epic 002 a mano y capa de pruebas unitarias.
- **2026-12-13 (autor). Se dejan los epics** porque su arquitectura quedó demasiado rígida. El uso manda.
- **2026-12-13 (autor).** El tutorial es el centro, y sus pruebas van separadas de las unitarias. Roadmap por hitos.
- **2026-12-13 (autor).** Sin retrocompatibilidad; las pruebas vuelven a medida que se trae cada función.
- **2026-12-14 (autor).** Principio: el agente es la prótesis cognitiva del autor, inteligente y reemplazable.
- **2026-12-15 (autor).** Los tutoriales con agente se corren solo a pedido.
- **2026-12-27 (autor).** Los dos tutoriales se funden en uno. Ante un choque mandan los `AGENTS.md`.
- **2026-12-28 (autor).** Fuera el roadmap; una sola lista, `TODO.md`.
- **2026-12-29 (autor).** No se adopta Hypothesis.
- **2026-12-29 (autor).** Registra su principal aprendizaje: las especificaciones salen del uso, a través de los comandos.
