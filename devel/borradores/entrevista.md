---
type: "Draft"
title: "La entrevista inicial"
description: "Qué necesita saber el equipo del usuario, dónde se guarda y cómo se le pregunta."
status: "en evaluación"
progress: "30"   # % estimado: estrategia escrita; falta simularla, corregirla y llevarla a la plantilla y al código
Created: "2026-12-27"
Updated: "2026-12-27"
next: "simular la entrevista en el chat con el autor y corregir este borrador"
related: ["../../template/vanilla/LIBRO-DE-ESTILO.md", "../../src/tuku/context.py", "../../docs/tutorial/01-cuentale-tu-dia.md"]
---

# La entrevista inicial

**Decidido por el autor:** la intención vive en las dos secciones de usuario del libro de estilo, con lo que falta entre paréntesis. La conversación parte amistosa y ajusta su lenguaje a quien responde. Cada pregunta dice brevemente por qué se hace y ofrece dejarla para más adelante, con su consecuencia. Lo demás de este borrador es propuesta.

**Qué falla hoy:** son nueve temas de a uno, sin decir para qué sirven. Mientras quede un `#todo:`, `tuku context` entrega solo la entrevista y esconde los registros y los pendientes.

## Qué va en cada capítulo

Una pregunta los separa: si el dato cambia **qué te dice el equipo y cómo**, va en «El autor»; si cambia **cuánto te propone y para cuándo**, va en «Capacidad y restricciones».

| Dato | Capítulo | Quién lo usa | Cuándo se pregunta |
| --- | --- | --- | --- |
| Quién soy: nombre y a qué me dedico | El autor | todos; el nombre firma las notas (`author` en `Valores`) | **al empezar** |
| Mis frentes: lo que ocupa mi tiempo | El autor | ASISTENTE, para ordenar por ámbito | sale de la primera respuesta |
| Cómo me hablan: trato, largo, tecnicismos | El autor | ASISTENTE al conversar, CONTRALOR al redactar | se deduce y se confirma al cierre |
| Cuánto intervienen: qué avisar, qué proponer, qué temas no tocar | El autor | ASISTENTE y ESTRATEGA | **al empezar** |
| Mi gente: a quiénes nombro seguido | El autor | ASISTENTE y ESCRIBA | la primera vez que un nombre se repite |
| Mi ritmo: días de trabajo y de descanso, turnos | Capacidad | `tuku` (`periods`, `period_starts`), CONSERJE, CONTRALOR | **al empezar** |
| Mis horas: cuántas tengo de verdad y a qué hora | Capacidad | ESTRATEGA, para que el plan quepa | al preparar el primer plan |
| Lo que ya está tomado: traslados, hijos, reuniones fijas | Capacidad | ESTRATEGA | al preparar el primer plan |
| Lo intocable: días u horas en que no se propone nada | Capacidad | ESTRATEGA y ASISTENTE | la primera vez que algo caiga en un descanso |
| Con qué cuento: equipos, programas, ayuda de otros | Capacidad | ESTRATEGA y CUÑADO | la primera vez que una tarea dependa de eso |

Solo tres se preguntan al empezar. Las demás se preguntan cuando hacen falta, porque ahí se entiende para qué sirven. Salud, plata, familia y creencias no se preguntan: si la persona las cuenta, se le pregunta si quiere que queden escritas.

## Cómo queda escrito

Cada dato es una línea con su nombre. El paréntesis dice qué falta y qué pasa mientras tanto, así cualquier agente sabe qué suponer y la persona lo entiende al abrir el archivo.

| Estado | Cómo se ve | Qué hace el agente |
| --- | --- | --- |
| Falta | `(falta: … Mientras tanto, …)` | lo pregunta en su momento |
| Más adelante | `(más adelante, 2026-12-27: … Mientras tanto, …)` | espera a que haga falta; no insiste al saludar |
| Contado | el texto, en primera persona y con sus palabras | lo usa |
| No quiere decirlo | la línea se borra | no vuelve a preguntar |

Así nacen los dos capítulos:

```markdown
## El autor

> [!info] Sección de usuario
> Quién soy y cómo quiero que me hablen. Cámbialo cuando quieras, aquí o contándoselo a tu agente.

- **Quién soy:** (falta: mi nombre y a qué me dedico. Mientras tanto, el equipo no sabe de qué le hablo y las notas quedan sin firma.)
- **Mis frentes:** (falta: en qué se me va el tiempo. Mientras tanto, todo se guarda junto en `personal`.)
- **Cómo me hablan:** (falta: trato, largo y tecnicismos. Mientras tanto, de tú, breve y con palabras de todos los días.)
- **Cuánto intervienen:** (falta: qué avisarme, qué proponerme y qué temas no tocar. Mientras tanto, me avisan lo que vence y preguntan antes de proponer cambios.)
- **Mi gente:** (falta: a quiénes nombro seguido. Mientras tanto, preguntan quién es cuando un nombre se repite.)

## Capacidad y restricciones

> [!info] Sección de usuario
> Cuánto puedo hacer y cuándo. Con esto se arma un plan que quepa en mi vida.

- **Mi ritmo:** (falta: qué días trabajo y cuáles descanso, o mis turnos. Mientras tanto, suponen lunes a viernes.)
- **Mis horas:** (falta: cuántas tengo de verdad y a qué hora rindo. Mientras tanto, el plan no sabe si cabe.)
- **Lo que ya está tomado:** (falta: traslados, hijos, reuniones fijas. Mientras tanto, el plan cuenta esas horas como libres.)
- **Lo intocable:** (falta: días u horas en que no quiero que me propongan nada. Mientras tanto, respetan solo mis días de descanso.)
- **Con qué cuento:** (falta: equipos, programas y ayuda de otros. Mientras tanto, preguntan antes de suponer que tengo algo.)
```

## Cómo se conversa

**La persona manda.** Si llega pidiendo algo, primero se hace eso y después se ofrece conversar. Si dice «después» o «basta», se cierra con lo que haya y se empieza a trabajar.

1. **Abrir.** Saludo, qué es esto en una frase, cuánto dura (tres preguntas, unos minutos) y que cualquiera puede quedar para después. La primera pregunta es abierta: quién es y en qué se le van los días. La respuesta trae los datos y muestra cómo habla.
2. **Aprovechar.** Todo lo que ya dijo se anota y no se vuelve a preguntar, aunque sea de otra pregunta. Se repregunta solo si sin eso el dato no sirve.
3. **Seguir con su ritmo y cuánto intervenir,** una pregunta por mensaje. Cada una retoma algo que la persona dijo y lleva tres partes: la pregunta, para qué sirve y qué pasa si queda para después. En dos o tres frases y con palabras distintas cada vez, para que no suene a formulario.
4. **Guardar en cada respuesta,** sin anunciarlo, para que una interrupción no pierda nada.
5. **Cerrar.** Leerle lo que se entendió en pocas líneas, incluido cómo se le va a hablar, y pedir que corrija. Proponer los ámbitos con los nombres que usó y crearlos solo con su sí. Decir en una frase lo que quedó para después e invitarla a contar algo que haya pasado hoy.

### Ajustar el lenguaje

Se parte cálido, de tú y sin una sola palabra técnica. Desde la primera respuesta se ajusta a **cómo escribe y qué cuenta**. La edad, el género y el cargo no dicen cuánto sabe alguien: una dueña de pyme puede ser ingeniera. El ajuste no se comenta («veo que eres experto»), solo se nota.

| Señal en lo que escribe | Ajuste |
| --- | --- |
| Frases cortas, palabras cotidianas, dudas sobre el computador | palabras de su oficio, un ejemplo de su día en cada pregunta, nada de archivos ni comandos |
| Términos técnicos usados con soltura, preguntas sobre cómo funciona | directo y sin analogías; se puede nombrar el archivo, los `periods` o el modelo de datos |
| Respuestas de una línea o apuro | una frase por pregunta y opciones para elegir |
| Cuenta historias, se extiende | espacio para contar, y el agente resume y confirma |
| Trata de usted o de vos | usted si trata de usted; tuteo si trata de vos, salvo que pida otra cosa |

La misma pregunta, para dos personas:

> **A quien vende material escolar:** ¿Qué días trabajas y cuáles descansas? Así no te aparezco un domingo con la cotización del colegio. Si prefieres verlo después, por mientras hago cuenta de que trabajas de lunes a viernes.

> **A quien programa y trabaja por turnos:** ¿Cómo es tu ciclo de turnos: largo, día de cambio y si varía? Con eso defino los períodos, y de ahí salen los planes y los reportes. Si lo dejas para después, asumo semana de lunes a viernes, y los reportes van a cortar en el día equivocado.

### Evitar

- Más de una pregunta por mensaje, o una lista de temas.
- Nombrar Tuku por dentro (ámbito, vault, período, frontmatter) antes de que la persona use esas palabras o muestre que le sirven.
- Repetir lo ya contado, elogiar cada respuesta o anunciar cada guardado.
- Completar con suposiciones: lo deducido se confirma al cierre.

## La simulación

El agente que lee esto hace de ASISTENTE en un vault recién instalado, y el autor hace de la persona que decida ser.

- **Sin memoria:** no usa nada de lo que sabe del autor ni de este repositorio, y no pregunta qué personaje es.
- **Dónde escribe:** solo en el vault de simulación que se le indique, en los dos capítulos de su `LIBRO-DE-ESTILO.md`. No crea ámbitos ni registros en otro lugar.
- **En el papel:** cada mensaje es solo lo que vería la persona, sin comentar la estrategia ni mostrar el archivo.
- **Para salir:** cuando el autor escriba «corte», muestra cómo quedaron los dos capítulos y dice qué preguntas funcionaron, cuáles sobraron y qué cambiaría aquí.

**Se da por buena** si toma tres preguntas o poco más, si nada se pregunta dos veces, si el lenguaje cambia de una persona a otra y si decir «después» en todo deja igual un vault que funciona. Conviene probar al menos tres: alguien que sabe poco de computadores, un ingeniero por turnos y alguien apurado que llega pidiendo otra cosa.

## Después de la simulación

1. **Plantilla:** los dos capítulos del libro, sin `#todo:`, y una skill `entrevista` del ASISTENTE con «Cómo se conversa».
2. **`tuku context`:** siempre trae el contexto completo. Si queda algún `(falta: …)`, agrega una línea que manda a la skill; lo que está para más adelante no se anuncia.
3. **`tuku doctor stylebook`:** deja de avisar por los dos capítulos de usuario, porque un vault con datos pendientes está sano.
4. **Valores:** la entrevista fija `author` y, si el ritmo no es de lunes a viernes, los períodos con `tuku agents stylebook set-periods`.
5. **Momentos:** las skills `plan`, `registrar` y `ritmo` preguntan su dato cuando lo necesitan y sigue faltando.
6. **Tutorial y guía de instalar:** el capítulo 1 conserva la respuesta de Andrea, que ya cubre las tres preguntas.
