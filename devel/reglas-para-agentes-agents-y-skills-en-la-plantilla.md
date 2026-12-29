---
type: "Design"
title: "Cómo se escriben las reglas para el agente: la evolución de los AGENTS.md y las skills de la plantilla vanilla"
description: "Dónde han vivido las reglas del agente, cuánto pesan y qué se aprendió sobre cómo redactarlas."
status: "vigente"
Created: "2026-08-23"
Updated: "2026-12-29"
---

# Cómo se escriben las reglas para el agente: la evolución de los AGENTS.md y las skills de la plantilla vanilla

Lo que el agente sabe hacer en un vault es texto. Ese texto creció, se podó, cambió de lugar y cambió de estilo, casi siempre porque un agente hizo algo mal en una prueba.

```mermaid
timeline
    title Cambios de decisión
    Agosto : Nace el libro de estilo
    Septiembre : El libro va en la plantilla : Un AGENTS.md con tabla de despacho : Reglas descubiertas en pruebas
    Octubre : El libro se parte en capítulos de Tuku y del autor : Todo en la raíz para no abrir otros archivos : La primera skill, fuera del AGENTS.md
    Noviembre : El libro es la norma
    Diciembre : El libro vuelve a ser uno solo y autocontenido : Sin skills ni carpeta de reglas : Un AGENTS.md por carpeta : Comandos y Límites : Equipo de agentes con skills : Estilo telegráfico : Raíz corta que enruta
```

## Con qué agentes se probaron

Las reglas no se escribieron para un solo agente. El autor usó Claude con distintos modelos, Antigravity con distintos modelos y Hermes con DeepSeek Flash 4. Importa porque una regla que solo entiende un modelo grande no sirve: el texto tiene que funcionar también en agentes y modelos baratos.

## Todo en la raíz, o repartido

**Estado: vigente** el reparto por carpetas y skills.

Las primeras reglas cabían en un `AGENTS.md` que decía qué hacer con cada dictado. Al medir con un agente apareció que cada archivo que abre antes de escribir cuesta una llamada al modelo, así que las reglas de ejecución, los campos y un ejemplo de cada comando subieron a la raíz. En 31 turnos el tiempo bajó de 971 a 534 segundos, y las llamadas de 184 a 88.

La poda posterior no sirvió: se fundieron secciones duplicadas y los mismos turnos tardaron más, entre 685 y 706 segundos, porque cada llamada produjo más del doble de salida. Un texto más corto no es por sí mismo más barato.

Con el equipo de agentes la raíz volvió a achicarse, de unas 1.600 palabras a mediados de diciembre a unas 800 a fin de mes, porque ahora enruta: cada rol tiene su `AGENTS.md` y sus skills, y lee solo lo suyo.

## El libro de estilo

**Estado: implementado.**

El libro de estilo dice cómo se escribe en el vault, con ejemplos, y lo leen tres: la persona, su agente y el programa. Partió como un documento de diseño y en septiembre pasó a la plantilla, para que cada vault tuviera el suyo y el autor mandara sobre él. Apareció pronto que el programa usaba una constante propia en vez de leerlo, así que un cambio del autor no tenía efecto: desde entonces lo que el libro declara, el programa lo obedece.

En octubre se probó separar: capítulos de Tuku por entidad y, aparte, lo del autor en una carpeta `reglas/` que el libro transcluía. Ordenaba la propiedad de cada texto, pero repartía en muchos archivos lo que se quería leer de una vez. En noviembre, al reducirse las especificaciones, el libro quedó como la norma.

En diciembre volvió a ser uno solo y autocontenido: arriba la persona (quién es, cómo le hablan y cuánto quiere que intervengan, más su capacidad y restricciones), en medio un ejemplo por cada cosa que se escribe y al final los valores que lee el programa. Dejó de cargar la burocracia del formato, que pone `tuku`: es una guía básica para la persona, y lo que no calza lo señala `doctor`.

Como el libro es de cada vault, actualizar Tuku no lo pisa. `doctor` avisa los capítulos que le faltan respecto de la plantilla y el agente los incorpora. Lo que quedó pendiente de la persona se marca en el mismo libro y es lo que dispara la entrevista inicial; las secciones que escribe son cortas, y `doctor` avisa cuando crecen demasiado.

## Las skills

**Estado: implementado.**

La primera skill sacó el trabajo del asistente fuera del `AGENTS.md`, que quedó solo para invocar y poner límites, y se afinó con conversaciones probadas. Desapareció cuando la plantilla se rehízo a partir del vault de juego, sin carpeta de reglas.

Volvieron con el equipo de agentes, una carpeta por skill, y pasaron a ser más de veinte. Cada una declara si viene de Tuku o la escribió la persona, para que actualizar no pise lo ajeno. Una skill del equipo junta los comandos, las reglas de juicio y las tareas que le tocan.

## Cómo redactarlas

**Estado: vigente.**

Lo que más resultado dio fue reemplazar prosa por comandos: el agente escribe solo con `tuku`, y el `AGENTS.md` dice qué comando hace cada acción. Lo que un comando puede hacer de forma determinista no se explica en las reglas.

El resto son criterios que se asentaron con el uso: describir el estado final y no el paso a paso, escribir en estilo telegráfico con verbos concretos y enlaces, declarar límites («siempre», «preguntar antes», «nunca») y suponer un agente inteligente. Ante un choque entre un tutorial o un documento y un `AGENTS.md`, manda el `AGENTS.md`.

Las reglas concretas casi siempre salen de un fallo observado. «Lo tentativo espera» nació de un agente que abrió un pendiente con un «quizás el jueves» y después editó el archivo a mano.

## Fuentes

- Historial de git de `template/vanilla/`: `git log --date=short -- 'template/**AGENTS.md' 'template/**SKILL.md'`.
- `pre-tuku-jpg:devel/iteraciones/2026-10-16.md` y `2026-10-17.md`, con las mediciones.

## Historial del documento

- **2026-08.** Primer libro de estilo.
- **2026-09.** Plantilla con `AGENTS.md`; las primeras reglas se prueban con agentes.
- **2026 (autor).** Las reglas se prueban con Claude, Antigravity y Hermes (DeepSeek Flash 4).
- **2026-10 (autor).** Lo determinista lo hace `tuku` y no se explica en el `AGENTS.md`.
- **2026-10.** El libro se separa en capítulos y carpeta `reglas/`.
- **2026-10.** Se recorta la raíz, se vuelve a llenar para ahorrar llamadas y una poda empeora el tiempo. Nace la primera skill.
- **2026-11.** El libro de estilo es la norma.
- **2026-12, primera mitad (autor).** Libro autocontenido y sin burocracia de formato. El agente escribe solo con `tuku`; fuera la carpeta de reglas. Equipo de agentes con skills.
- **2026-12, segunda mitad (autor).** Ante un choque mandan los `AGENTS.md`. Estilo telegráfico y raíz que enruta.
