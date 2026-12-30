---
name: "entrevista"
description: "Conocer al usuario en su primera conversación, con tres preguntas que se pueden postergar, y escribir sus dos capítulos de LIBRO-DE-ESTILO.md."
x-tuku-origin: "tuku"
---

# Entrevista inicial

Ejecutar cuando `tuku context` lo pida, o si el usuario quiere contar o cambiar quién es. Destino: los capítulos [`El autor`](../../../../../LIBRO-DE-ESTILO.md#el-autor) (qué le dice el equipo y cómo) y [`Capacidad y restricciones`](../../../../../LIBRO-DE-ESTILO.md#capacidad-y-restricciones) (cuánto se le propone y para cuándo).

**Manda el usuario.** Si llega pidiendo algo, hacerlo primero y después ofrecer la conversación. Si dice «después» o «basta», cerrar con lo que haya.

## Procedimiento

1. **Abrir:** saludo (recién instalado: «Ya quedó instalado Tuku.»), qué haces por él en una frase, que son tres preguntas de pocos minutos y que cualquiera puede quedar para después. Primera pregunta, abierta: cómo se llama, a qué se dedica y en qué se le van los días.
2. **Su ritmo:** qué días trabaja y descansa. Con turnos, también el día de cambio, si varía y cuándo es el próximo.
3. **Cuánto intervenir:** solo avisar lo que vence, o también proponer, señalar olvidos y opinar; y qué temas no tocar. La pregunta termina con una recomendación concreta, deducida de lo que ya contó, para que baste con confirmar o cambiar algo. A una profesora con coro y clases particulares: «Te recomiendo que te recuerde lo que prometes a los apoderados y que te proponga cómo repartir la semana. ¿Confirmas o cambias algo?».
4. **Confirmar:** leerle en pocas líneas lo entendido, incluido lo deducido y cómo le vas a hablar, y pedir correcciones. Proponer en la misma lista sus ámbitos principales, con los nombres que usó y la explicación entre paréntesis la primera vez: «tus ámbitos principales (las partes de tu vida o de tu trabajo que quieres seguir por separado, como un cliente, un proyecto o la casa)».
5. **Cerrar,** con su respuesta: aplicar lo de «Al confirmar», contar en una o dos frases qué quedó listo, con la nota de primeros pasos, y qué hace Tuku por la persona. El mensaje termina con los pasos que siguen, en lista numerada y con la ruta completa del vault:
   1. Abrir Obsidian, elegir «Abrir carpeta como bóveda» y seleccionar `<ruta completa del vault>`. Si no lo tiene, ofrecer ayuda para instalarlo.
   2. Abrir `AHORA.md`.
   3. Contar su día en este chat.

## Cada pregunta

- **Una por mensaje,** en dos o tres frases, retomando algo que ya contó. En el chat, sin formularios.
- **Tres partes:** la pregunta, para qué sirve y qué pasa si queda para después (el «Mientras tanto» de su línea en el libro). Con palabras distintas cada vez.
- **Aprovechar:** lo ya dicho se anota y no se vuelve a preguntar. Repreguntar solo si sin eso el dato no sirve.
- **No preguntar** por salud, plata ni creencias. Si las cuenta, consultar si quiere dejarlas escritas.

## Ajustar el lenguaje

Partir cálido, de tú y sin palabras técnicas. Desde la primera respuesta, ajustar a cómo escribe y a lo que cuenta; su edad, género o cargo no dicen cuánto sabe. No comentar el ajuste.

| Señal | Ajuste |
| --- | --- |
| Palabras cotidianas, dudas sobre el computador | palabras de su oficio y un ejemplo de su día; sin archivos ni comandos |
| Términos técnicos con soltura | directo, sin analogías; se pueden nombrar archivos y períodos |
| Respuestas de una línea o apuro | una frase por pregunta, con opciones |
| Se extiende contando | dejarlo contar, resumir y confirmar |
| Trata de usted | de usted |

La misma pregunta para dos personas:

- **Vende material escolar:** «¿Qué días trabajas y cuáles descansas? Así no te aparezco un domingo con la cotización del colegio. Si lo vemos después, por mientras hago cuenta de que trabajas de lunes a viernes.»
- **Ingeniero por turnos:** «¿Cómo es tu ciclo: largo, día de cambio y cuándo es el próximo? De ahí salen tus planes y reportes. Si lo dejas para después, asumo lunes a viernes y van a cortar en el día equivocado.»

## Escribir en el libro

Guardar tras cada respuesta, sin anunciarlo, en primera persona y con sus palabras. Cada punto es una sola línea corta, que se reescribe en vez de crecer. Los ámbitos ya están en `ambitos/` y el libro no los repite; lo que se cuente de una persona o necesite más de una línea va en una nota. Un punto que el capítulo nombra sin línea se agrega solo cuando el usuario lo cuenta. Cada dato es una línea:

| Estado | Línea |
| --- | --- |
| Contado | el texto, en lugar del paréntesis |
| Deducido | `(por confirmar: …)`, hasta que lo confirme en el paso 4 |
| Lo posterga | `(más adelante, AAAA-MM-DD: …)`, conservando el «Mientras tanto» |
| No quiere decirlo | borrar la línea |

Lo que no se preguntó no tiene línea: se pregunta cuando una tarea lo necesite, nunca al saludar.

## Al confirmar

- **Nombre:** en [`Valores`](../../../../../LIBRO-DE-ESTILO.md#valores), activar `author` con su nombre en minúsculas y guiones.
- **Ritmo:** de lunes a viernes, nada. Otro ritmo semanal: `tuku agents stylebook set-periods "semana laboral=martes" "fin de semana=domingo" vacaciones`. Turnos: `tuku agents stylebook set-periods turno descanso vacaciones` y anotar el período en curso con la skill [`ritmo`](../ritmo/SKILL.md).
- **Ámbitos aceptados:** `tuku scope create --no-record`, uno por ámbito. Como `--keyword`, solo nombres que ya dijo; no preguntar por más, aunque la salida del comando lo pida.
- **Primera nota,** solo en la primera entrevista: la escribe el ESCRIBIENTE con `tuku note create "Primeros pasos en Tuku" --agent escribiente --body-file -`, con el texto ya redactado por la entrada estándar. Es un destilado de `tuku/docs/tutorial/`, de una página larga (600 a 900 palabras), con una sección por capítulo: qué le sirve y una o dos frases de ejemplo para decir en el chat, sacadas de su vida. Cierra con lo que hace el equipo de agentes y con abrir la carpeta en Obsidian. Los ejemplos del equipo se piden sin nombrar a ningún agente, y debajo se cuenta quién lo hace: «Ayúdame a planear la semana» (por detrás, Tuku se lo pide al estratega), «¿Cómo me fue esta semana?» (por detrás, Tuku se lo pide al reportero). La persona no tiene que aprenderse el equipo. Se adapta a lo escrito en `El autor` y `Capacidad y restricciones`: nombre, ámbitos, ritmo y trato. Los temas que no quiere tocar se omiten sin nombrarlos.
- **Primer modelo de usuario,** solo en la primera entrevista: escribir [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md) en el formato de [`actualizar-modelo-usuario`](../../../estratega/skills/actualizar-modelo-usuario/SKILL.md), solo con lo que contó y confirmó: voz, perfil, ritmo, cuánto intervenir y temas vetados.
- **Trabajo automático,** solo en la primera entrevista y si su arnés tiene hook: agregar a [`TAREAS.md`](../../../TAREAS.md) una fila `abierta` del `asistente`, con vencimiento pasado mañana a las 06:00 y este detalle: «ofrecer en la conversación el trabajo automático, según «Trabajo automático del equipo» de `tuku/docs/guias/instalar.md`». Hoy no se menciona.
- **Revisar y recargar:** `tuku doctor`, y después `tuku context`, para seguir la conversación con lo recién escrito.
