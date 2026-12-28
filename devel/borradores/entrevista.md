---
type: "Draft"
title: "La entrevista inicial"
description: "Qué necesita saber el equipo del usuario, dónde se guarda y cómo se le pregunta."
status: "en implementación"
progress: "80"   # % estimado: simulada con una persona y llevada a la plantilla; falta probarla con otras y en un vault recién instalado
Created: "2026-12-27"
Updated: "2026-12-27"
next: "probarla con alguien que sabe poco de computadores y con alguien apurado"
related: ["../../template/vanilla/LIBRO-DE-ESTILO.md", "../../template/vanilla/tuku/agents/asistente/skills/entrevista/SKILL.md", "../../src/tuku/context.py", "../../docs/tutorial/01-cuentale-tu-dia.md"]
---

# La entrevista inicial

Está en el producto: los dos capítulos en el [libro de estilo](../../template/vanilla/LIBRO-DE-ESTILO.md#el-autor), la conversación en la skill [`entrevista`](../../template/vanilla/tuku/agents/asistente/skills/entrevista/SKILL.md) y el aviso en `tuku context`. Aquí queda el porqué y lo que falta probar.

**Decidido por el autor:** la intención vive en las dos secciones de usuario del libro, con lo que falta entre paréntesis. La conversación parte amistosa y ajusta su lenguaje a quien responde. Cada pregunta dice por qué se hace y ofrece dejarla para más adelante, con su consecuencia.

## Qué va en cada capítulo

Una pregunta los separa: si el dato cambia **qué te dice el equipo y cómo**, va en «El autor»; si cambia **cuánto te propone y para cuándo**, va en «Capacidad y restricciones».

| Dato | Capítulo | Quién lo usa | Cuándo se pregunta |
| --- | --- | --- | --- |
| Quién soy: nombre y a qué me dedico | El autor | todos; el nombre firma las notas (`author` en `Valores`) | **al empezar** |
| Mis frentes: lo que ocupa mi tiempo | El autor | ASISTENTE, para ordenar por ámbito | sale de la primera respuesta |
| Cómo me hablan: trato, largo, tecnicismos | El autor | ASISTENTE al conversar, REPORTERO al redactar | se deduce y se confirma al cierre |
| Cuánto intervienen: qué avisar, qué proponer, qué temas no tocar | El autor | ASISTENTE y ESTRATEGA | **al empezar** |
| Mi gente: a quiénes nombro seguido | El autor | ASISTENTE y ESCRIBIENTE | la primera vez que un nombre se repite |
| Mi ritmo: días de trabajo y de descanso, turnos y próximo cambio | Capacidad | `tuku` (`periods`, `period_starts`), CONSERJE, REPORTERO | **al empezar** |
| Mis horas: cuántas tengo de verdad y a qué hora | Capacidad | ESTRATEGA, para que el plan quepa | al preparar el primer plan |
| Lo que ya está tomado: traslados, hijos, reuniones fijas | Capacidad | ESTRATEGA | al preparar el primer plan |
| Lo intocable: días u horas en que no se propone nada | Capacidad | ESTRATEGA y ASISTENTE | la primera vez que algo caiga en un descanso |
| Con qué cuento: equipos, programas, ayuda de otros | Capacidad | ESTRATEGA y CUÑADO | la primera vez que una tarea dependa de eso |

Solo tres se preguntan al empezar. Las demás se preguntan cuando hacen falta, porque ahí se entiende para qué sirven. Salud, plata, familia y creencias no se preguntan: si la persona las cuenta, se le pregunta si quiere que queden escritas.

## Lo que mostró la simulación

El 27 de diciembre el autor conversó con Sonnet 5.5 en esfuerzo bajo, haciendo de sí mismo, y aprobó el resultado. Bastaron tres preguntas, nada se repitió y desde la segunda el tono fue directo.

- **Los turnos necesitan una fecha:** «cambio los martes» no dice en cuál período está hoy. La pregunta del ritmo ahora pide el próximo cambio.
- **El cierre pedía tres cosas a la vez:** corregir, elegir ámbitos y contar algo de hoy. Ahora confirma en un mensaje y termina en el siguiente.
- **Lo deducido necesita marca:** el agente escribió `(deducido, por confirmar: …)` por su cuenta. Quedó como `(por confirmar: …)`.
- **Familia:** la persona la cuenta con naturalidad y sirve, así que se anota sin preguntar.

## Por probar

- Alguien que sabe poco de computadores, alguien apurado que llega pidiendo otra cosa y alguien que posterga todo.
- La entrevista en un vault recién instalado, con los ámbitos, `author` y los períodos escritos por el agente.

Para simular: un vault nuevo, un agente sin contexto que siga la skill y el autor haciendo de la persona. Con «corte», el agente sale del papel y muestra los dos capítulos.
