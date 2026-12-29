---
type: "Design"
title: "Evaluación de Hypothesis para mejorar los tests de Tuku"
description: "Piloto de tests basados en propiedades, lo que encontró y por qué no se adoptó."
status: "descartado"
Created: "2026-12-29"
Updated: "2026-12-29"
---

# Evaluación de Hypothesis para mejorar los tests de Tuku

**Estado: descartado** por decisión del autor. Quedan las correcciones que dejó, con tests de ejemplo.

El autor quería evaluar bibliotecas consolidadas, no experimentales, que mejoraran la calidad y redujeran los tests. Se partió por Hypothesis, que genera casos a partir de propiedades, en un worktree aparte para no ensuciar `devel`, y con las mejoras de importancia media o grande que aparecieran al revisar el código.

No se adoptó porque suma 333 líneas de tests y el criterio era reducirlas. En un control aparte, con 9 errores elegidos por otra sesión, los tests de antes y los de Hypothesis detectaron los mismos 7; los dos que nadie detectaba tienen ahora su test de ejemplo: el mismo detalle en dos ámbitos, y lo fechado antes que lo sin fecha. El piloto queda en la rama local `tuku-hypothesis`, y los commits de esta página son de esa rama.

## Antes y después

Antes es `418a649`; después es `d8ad5cd`, con el piloto y sin las mejoras.

| | Antes | Después |
| --- | --- | --- |
| Pruebas sin modelo | 462 | 482 (460 de ejemplos y 22 propiedades) |
| Líneas de `tests/unitarios` y `conftest.py` | 9204 | 9537 (+442 de propiedades, −115 de ejemplos) |
| Tiempo de la suite | 8,9 a 11,3 s | 9,6 a 12,4 s; medido a la par, las propiedades suman menos de 1 s |
| Cobertura `todo_core`, `link` | 97 %, 94 % | 97 %, 96 % |
| Cobertura `archivo`, `scope_tree` | 92 %, 95 % | 92 %, 95 % |

El perfil normal es reproducible (50 ejemplos fijos). El exhaustivo (`--hypothesis-profile=exhaustivo`, 3000 al azar, unos 64 s) no encontró nada más.

## Errores introducidos a mano (22)

| Módulo | Errores | Tests de antes | Propiedades |
| --- | --- | --- | --- |
| `todo_core` | 11 | 6 | 10 |
| `link` | 6 | 5 | 6 |
| `archivo` | 3 | 2 | 3 |
| `scope_tree` | 2 | 1 | 2 |
| **Total** | 22 | **14** | **21** |

La primera versión de las propiedades, escrita antes de ver los errores, detectó **14**, igual que los ejemplos y con otros fallos. Las 7 restantes salieron de completar aserciones y generadores después de ver qué escapaba. Nadie detecta el que cambia el orden entre dos pendientes empatados, que la documentación deja sin definir.

## Lo que se encontró alrededor

El autor pidió además al agente actuar sobre lo corregible o importante que viera alrededor. Así aparecieron fallos grandes y medianos, ya corregidos, y algunos pendientes pequeños, anotados en [`TODO.md`](../TODO.md#código). Casi todos salieron de leer el código, no de Hypothesis.

## Límites de la prueba

- Los errores los eligió quien escribió las propiedades; una mutación automática daría una medida más neutral.
- Con ejemplos reproducibles, una propiedad solo prueba lo que su generador produce: los paréntesis pasaron inadvertidos hasta agregarlos.
- Quedan fuera las funciones con disco, el CLI y los agentes.

## Historial del documento

- **2026-12-29 (autor).** Pide evaluar Hypothesis para mejorar la calidad y reducir los tests.
- **2026-12-29 (autor). Se descarta Hypothesis** y pasan a `devel` solo las correcciones (`d3bf886`).
