---
type: Guide
description: "Quiénes atienden este vault, qué hace cada uno y cómo hablar con él."
---

# Guía de agentes

Este vault lo atiende un equipo de seis agentes. Con uno conversas, el ASISTENTE; los demás trabajan detrás, cada uno en lo suyo, y le dejan escrito lo que encuentran. No necesitas saber quién hace qué: pides con tus palabras y el ASISTENTE se lo pasa a quien corresponde. Esta guía es para cuando quieras saber qué pasa por detrás o hablar directamente con uno.

| | Agente | Se encarga de |
| --- | --- | --- |
| ⚡️ | ASISTENTE | anotar lo que pasó, llevar tus pendientes, saber cómo vas |
| 🧹 | CONSERJE | que todo esté en orden: lo que se repite, lo atrasado, lo desordenado |
| 📊 | REPORTERO | el recuento de lo que pasó, con números |
| 🔭 | ESTRATEGA | lo que no estás viendo, el plan, una conversación para pensar |
| 🪶 | ESCRIBIENTE | escribir una nota, buscar información, guardar una idea |
| 🛠️ | CUÑADO | los favores que tú le enseñaste a hacer |

## Cómo hablar con ellos

**Por defecto te atiende el ASISTENTE.** No tienes que hacer nada: abres la conversación, habla él y encarga lo que pidas. Con «ayúdame a planear la semana», por detrás se lo pide al ESTRATEGA; con «¿cómo me fue este mes?», al REPORTERO.

**Si quieres hablar con otro, lo pides con tus palabras:** «quiero hablar con el ESTRATEGA», «pásame al ESCRIBIENTE», «¿qué opina el REPORTERO?». El agente se presenta en una línea («🔭 Habla el ESTRATEGA.») y sigue contigo con su manera de hablar. Puedes saltar de uno a otro sin volver al ASISTENTE.

**Para volver:** «volvamos al ASISTENTE», o simplemente «gracias, ESTRATEGA». El ASISTENTE lo dice («⚡️ De vuelta con el ASISTENTE.») y sigue donde quedaron.

**Para empezar directo con uno**, nómbralo en tu primer mensaje: «ESTRATEGA: ¿qué ves este mes?».

**Para pedirle algo puntual**, díselo al ASISTENTE («búscame qué dice la nueva ley de cotizaciones»): por detrás se lo encarga al ESCRIBIENTE y te trae el resultado.

**Para saber qué hizo y por qué**, pregúntaselo a él: «CONSERJE, ¿qué hiciste ayer y por qué así?». Cada uno lleva su propia bitácora con lo que hizo, cómo lo hizo, y qué errores encontró, y te responde desde ahí. Lo que ve de paso lo deja en la pizarra, dirigido a alguien. Si algo no quedó anotado, te lo dice.

Un solo agente habla a la vez. Todos siguen las mismas reglas del vault: ninguno escribe lo que no confirmaste ni cambia algo de fondo sin preguntarte.

## Los agentes

Una skill marcada «apagada» no corre sola. Para encenderla, pídeselo al ⚡️ ASISTENTE: quita `x-tuku-enabled: false` de su `SKILL.md` y la marca activa en el `AGENTS.md` de su agente.

### ⚡️ ASISTENTE

Tu jefe de gabinete. Recuerda lo que dijiste, lleva tus pendientes y te trae lo que el resto del equipo dejó para ti. Es el único que habla como tú hablas.

- **Llámalo para:** contar lo que pasó («hoy cerré la venta con Los Robles»), pedir que algo no se te olvide, saber qué vence, preguntar cómo vas.
- **Te trae sin que lo pidas:** lo que vence pronto, lo que otro agente necesita preguntarte y, al final de su respuesta, una señal del radar del ESTRATEGA cuando hay algo que se te está pasando.
- **Avísale tu ritmo:** «mañana parto mis vacaciones hasta el 22» y él ajusta el resto.

| Skill | Qué hace |
| --- | --- |
| `registrar` | registra hechos firmes, gestiona ámbitos y anota cadencias |
| `pendientes` | abre, actualiza y cierra pendientes, y resuelve tareas de cadencias |
| `libro` | cambia el libro de estilo cuando le dices que sí a un cambio |
| `entrevista` | te conoce en la primera conversación: tres preguntas, y cualquiera puede quedar para después |
| `ritmo` | anota los cambios de período que avisas (vacaciones, viajes, turnos); la semana y el fin de semana cambian solos |

### 🧹 CONSERJE

Obsesionado con el orden. Hace su ronda temprano: revisa que lo que se repite cada mes se haya anotado, que ninguna tarea del equipo quede olvidada y que los días no estén desordenados. Habla de usted y en partes cortos.

- **Llámalo para:** saber si todo está al día, preguntar por qué algo no apareció, revisar el vault.
- **Te deja por medio del ASISTENTE:** días con demasiados registros que podrían juntarse, duplicados, enlaces rotos. Él no corrige lo tuyo: lo propone y espera tu sí.

| Skill | Qué hace |
| --- | --- |
| `ronda-del-dia` | la ronda del día: guarda lo antiguo, aplica el período, poda bitácoras y pizarra, y revisa tareas y próximo período |
| `revisar-cadencias` | revisa que las cadencias de agentes tengan su próxima tarea futura y que las del usuario estén al día |
| `consolidar` | revisa los registros de ayer para detectar entradas del mismo ámbito o proyecto que pueden juntarse |
| `limpiar` | revisa el vault cada viernes temprano y arregla errores técnicos de a uno |

### 📊 REPORTERO

Reportero de un diario de provincia: cada noche cerraba la edición con lo que había pasado, no con lo anunciado. Compara lo que te propusiste con lo que hiciste, sin adornos, y habla con números. Sin dos datos, para él no hay noticia.

- **Llámalo para:** el recuento de la semana o del período, saber dónde te desviaste.
- **Trabaja solo:** al cerrar cada período te deja su reporte y un pendiente para que lo revises.

| Skill | Qué hace |
| --- | --- |
| `reporte` | el reporte del período |
| `resumen-dia` | apagada: el resumen de un día en pocas palabras |
| `medir` | apagada: propone un indicador cuando ve que algo se repite |

### 🔭 ESTRATEGA

Mira a través del alquitrán: ve lo que nadie más ve. Cruza lo que pasó hace meses con lo de hoy, se atreve con hipótesis y aprende de lo que le dices. Habla en condicional y suele responder con otra pregunta.

- **Llámalo para:** saber qué no estás viendo, preparar el plan del período, preguntarle por qué te sugirió algo.
- **Trabaja solo:** deja señales para el ASISTENTE y anota lo que aprende de ti, siempre con lo que lo sostiene. Lo que cambiaría cómo te atiende el equipo te lo ofrece como pregunta; solo con tu sí queda.

| Skill | Qué hace |
| --- | --- |
| `foco-legacy` | apagada: lo que un ámbito necesita y tú no escribirías: plazos sin avance, prioridades olvidadas, bloqueos, lo que se repite |
| `radar` | la señal más importante que la conversación está pasando por alto |
| `plan` | el plan del período |
| `actualizar-modelo-usuario` | los días 1 y 15, anota lo que aprendió de ti y propone las reglas que ya maduraron |
| `ofrecer` | apagada: te ofrece como pregunta lo que infiere de ti |
| `brainstorm` | apagada: conversación para pensar, que te desafía; lo que salga va a una nota |
| `sugerir-cadencias` | apagada: revisa un mes de bitácora y propone en la pizarra qué rutinas convertir en cadencia |

### 🪶 ESCRIBIENTE

Viene del archivo de una biblioteca vieja, entre cartas y fichas a mano: una cita sin fuente es para él un rumor. Cuidadoso con las palabras y con las fuentes. Separa siempre lo que dijiste tú de lo que encontró, y pone cada fuente al pie. Nunca pone tus datos en una búsqueda.

- **Llámalo para:** escribir o mejorar una nota, buscar información en la web, guardar una idea al vuelo, armar la nota de una persona.

| Skill | Qué hace |
| --- | --- |
| `nota` | escribe una nota con lo que dijiste y lo que encontró, con fuentes |
| `buscar` | busca información en la web |
| `idea` | guarda una idea en una nota y te lo confirma en una línea |
| `persona` | arma la nota de una persona con lo que el vault sabe de ella |

### 🛠️ CUÑADO

El que sabe de todo un poco y al que se le piden favores. Sus skills no vienen con Tuku: son las que tú le enseñas. Hace exactamente lo que le pediste, ni más ni menos. Habla directo.

- **Llámalo para:** cualquier encargo tuyo que se repita y que nadie más del equipo hace.
- **Para enseñarle algo nuevo:** pídeselo al ESCRIBIENTE («ayúdame a escribirle una skill al CUÑADO para…»). Cada skill dice qué puede leer y tocar, y el CONSERJE vigila que no se salga.

| Skill | Qué hace |
| --- | --- |
| *(las tuyas)* | lo que le enseñaste: traer las sesiones de trabajo a la bitácora, revisar los reembolsos, un reporte para tus colegas |

## Cuándo trabajan solos

Cada agente tiene sus propias cadencias, igual que las tuyas: el CONSERJE cada mañana, el REPORTERO al cerrar cada período, el ESTRATEGA para el plan. Tus propias cadencias se abren solas con tu primer mensaje de cada día, sin activar nada. El trabajo automático de los agentes viene apagado: el ASISTENTE lo ofrece al tercer día, o antes si se lo pides, y queda en [`auto.toml`](auto.toml). Activado, cada vez que escribes Tuku revisa si hay tareas vencidas o mensajes nuevos. Lo que se resuelve con reglas lo hace sin LLM; para el resto abre una sola sesión aparte, que hace en orden el trabajo de todos los agentes sin interrumpir tu conversación. Si no escribes, las tareas esperan a tu próximo mensaje. Su estado se ve con `tuku agents pulse` y su costo con `tuku agents usage`.

Para cambiar cuándo trabaja uno, díselo al ASISTENTE: él lo propone y queda con tu sí.

## Dónde dejan lo que hacen

Todo queda en esta carpeta, a la vista:

- **La pizarra** (`PIZARRA.md`): mensajería entre agentes y entre agentes y tú (avisos, preguntas que necesitan tu respuesta y señales). Se borran cuando se resuelven.
- **Las tareas** (`TAREAS.md`): el trabajo del equipo, con quién lo hace y para cuándo. No son tus pendientes.
- **La bitácora del equipo** (`BITACORA.md`): registro técnico con una línea por cada corrida o acción del equipo; conserva los últimos 30 días.
- **Lo aprendido** (`APRENDIDO.md`): lo que cada agente infiere de ti, con lo que lo sostiene.
- **La bitácora de cada uno** (`<agente>/bitacora/`): el detalle de cada trabajo, para cuando quieras preguntarle por qué.
