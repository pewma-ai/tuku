---
type: "Draft"
title: "El equipo de agentes"
description: "El asistente y su equipo: seis agentes con nombre, personalidad y skills, que reemplazan a `tuku assistant`."
status: "borrador"
progress: "10"   # % estimado del rediseño; lo de `tuku assistant` ya programado está en «Lo ya programado»
Created: "2026-12-14"
Updated: "2026-12-15"
origin: "conversaciones del 2026-12-14 sobre mac-jpgil y del 2026-12-15 sobre el equipo de agentes"
next: "decidir el nombre del contralor y la forma de la guía de agentes; después, repartir lo ya programado entre los agentes"
related: ["cadencias.md", "../roadmap.md", "../../src/tuku/assistant.py"]
---

# El equipo de agentes

Diseño del [hito 2](../roadmap.md#hito-2-estrategia). El 2026-12-14 se implementó un solo «asistente» operativo (`tuku assistant …`, carpeta `asistente/` del vault) que hacía todo en un ciclo. El 2026-12-15 el autor lo rediseñó como un equipo de agentes con nombre: el modo asistente genérico deja de existir y `tuku assistant` se reparte entre ellos. Nada de aquí es norma todavía; se separa lo que decidió el autor de lo que propuso el agente.

## Decisiones del autor

### El equipo

Seis agentes. El asistente es el único que conversa con el usuario por defecto y es el jefe de los demás; los otros trabajan detrás y le dejan escrito lo que encuentran.

| | Agente | Oficio |
| --- | --- | --- |
| 🦉 | **Asistente** | El jefe de gabinete: habla con el usuario, registra y lleva sus pendientes, y le trae lo que dejaron los demás |
| 🧹 | **Conserje** | Orden y limpieza: que las cadencias se hayan emitido, que las tareas de los agentes tengan dueño y ninguna quede rezagada, que los días no estén desordenados |
| 📊 | **Contralor** (nombre por decidir; «reportero» no) | El recuento: lo que pasó en los últimos días según una cadencia, dónde se desvió, lo mide y propone algún KPI |
| 🔭 | **Estratega** | Mira a través del alquitrán: ve lo que nadie más ve. Mira al futuro, hace muchas inferencias y *educated guesses*, y aprende de lo que el usuario le dice |
| 🪶 | **Escriba** | Asiste en la escritura de notas y en la búsqueda de información en la web |
| 🛠️ | **Cuñado** | El que es bueno en algo y al que se le piden favores: sus skills son las que agrega el usuario. Ejemplo del autor: leer las work sessions y traerlas a su bitácora |

- **Las caritas van en el libro de estilo.**
- **Solo el asistente adapta su idioma al del usuario.** Los demás hablan con el registro de su personalidad.
- **Cada agente tiene su personalidad escrita** para que su lenguaje refleje lo que es: más formal, más informal ([propuesta](#las-personalidades)).

### Cómo se habla con cada uno

- **En el mismo chat se cambia de agente:** «quiero hablar con el estratega» carga las reglas de ese agente y la conversación sigue con él; «volvamos al asistente» y vuelve solo el asistente.
- **Cada agente tiene skills.** Desde la terminal, `tuku agent <agente> <skill> [parámetros]`.
- **`tuku agent <agente>` sirve para las tareas programadas:** el cron prende cada agente cada cierto tiempo. Alguien define con qué frecuencia se prende cada uno; podría ser el asistente.
- **`tuku assistant` ya no se usa:** todo pasa dentro de los agentes con nombre.
- **Los agentes se lanzan como subagentes del arnés que se esté usando** (Claude Code, Codex, el que sea) y se comunican a través de la pizarra, las tareas y la bitácora, no entre ellos directamente.

### El conserje y las cadencias

- **El conserje está a cargo de las cadencias.** Conoce la lista de tareas del usuario (sus pendientes) y la de cada agente; a cada rato genera tareas nuevas y revisa que se hayan cumplido.
- **Los agentes tienen su propio sistema de cadencias, igual al del usuario:** la cadencia de un agente emite una tarea para él, como la del usuario emite un pendiente.
- **El asistente, en modo conversación, revisa cada 15 minutos o algo así las tareas abiertas.** Si hay una para un agente concreto, lo invoca como subagente y le dice «revisa tus tareas».

### Lo que se trae de mac-jpgil

- **`ai-foco-sugerido` y `radar` pasan al estratega.** Sus señales quedan en la pizarra («decirle al usuario tal cosa del radar») y el asistente las muestra al final de su respuesta.

### La bitácora de cada agente

Cada agente lleva su propia bitácora, un archivo por tarea con fecha y slug (`AAAA-MM-DD-<slug>.md`). El resultado de toda tarea que requiera procesamiento cognitivo, es decir inteligencia artificial, queda reportado allí: cómo llegó, cómo lo hizo, qué errores encontró y qué vio alrededor. Así el usuario le puede preguntar a cualquiera, al conserje por ejemplo, «¿qué hiciste ayer y por qué lo hiciste así?», y el agente lee su bitácora y responde.

### La guía de agentes

Un archivo propio, aparte del libro de estilo, que sirve a la vez al asistente (saber qué agentes hay y a quién pasarle qué) y al usuario (cómo invocar a cada uno y hablar con él).

### La pizarra

Un scratchpad compartido donde un agente deja un comentario o una nota útil para los demás. Al partir, cada agente lee la pizarra, borra sus propias entradas que ya no le parecen relevantes y las dirigidas a él.

### Lo que sigue vigente del 2026-12-14

- **El tick diario:** un proceso corre cada día desde `day_starts` (06:00) y genera lo que corresponde al día nuevo. TUKU puede quedar dormido meses: ejecuta lo de ahora y pregunta cuánto de atrás ejecutar.
- **Cadencias:** de TUKU, del usuario y, más adelante, entre agentes. Las de un proyecto viven en su ámbito y mueren con él. La cadencia es configuración y el pendiente es un acto: queda en la bitácora el momento en que se emitió. El pendiente nuevo deja obsoleto al anterior si sigue abierto, salvo que el agente decida acumularlo; si duda, pregunta.
- **La operación vive aparte del `AGENTS.md` de la raíz**, que es un router, dentro del vault, en archivos internos visibles: bitácora, tareas (no pendientes) y lo aprendido. Lo aprendido se lee solo cuando hace falta.
- **Todo se corre a mano:** lo que hace un agente son comandos que también se corren a mano, porque si no, no hay cómo testearlo. Todo cambio del libro pasa por un comando. Los hooks solo se señalan.
- **Marcar el tiempo:** `period` en el frontmatter de `AHORA.md`, con el vocabulario en el libro y el ritmo en prosa en El autor. Cada día se decide el período de mañana, y un dictado («mañana parto mi descanso hasta el 22») ajusta la cadena.
- **Reportes y plan al revés:** primero se escribe y después queda un pendiente para que el usuario lo revise. La granularidad (período, mes, trimestre, año) la decide el usuario.
- **Un cron cada 10 minutos** verifica si hay algo abierto y solo entonces despierta al agente que corresponde.

### Sin git

TUKU no usa git: el vault es un directorio (el de JPG irá a Google Drive). Nada del diseño depende de commits ni del historial. Un respaldo versionado lo monta el usuario por su cuenta, fuera de TUKU.

## Propuesta del agente

### Las personalidades

| Agente | Carácter | Registro | Frase típica | Nunca |
| --- | --- | --- | --- | --- |
| 🦉 Asistente | Atento, anticipa, resume; habla por el equipo | El del usuario: tuteo cálido y frases cortas, con sus palabras | «Ojo, mañana vence lo de Previred. Y el conserje dice que el jueves quedó desordenado, ¿lo vemos?» | Sermonear o usar términos de TUKU que el usuario no usa |
| 🧹 Conserje | Meticuloso, discreto, quisquilloso: le duele un duplicado. Vigila y reporta, no decide | Formal, de usted hacia su jefe, en partes breves de inspección | «Ronda del 15: cadencias al día. Dos tareas sin dueño, ya asignadas. El día 12 tiene catorce registros; cuatro sobre Paranal admiten agruparse. Queda a su criterio.» | Opinar del contenido o borrar lo ajeno |
| 📊 Contralor | Sobrio y exacto: compara lo planeado con lo hecho, sin adornos | Impersonal, con números y veredictos (cumplida, en riesgo) | «Semana del 8 al 14: 9 de 12 pendientes cerrados. Desvío principal: cotizaciones, 3 días sin respuesta en promedio. KPI sugerido: tiempo de respuesta a cotizaciones.» | Afirmar sin su dato o especular del futuro |
| 🔭 Estratega | Curioso y especulativo, conecta puntos lejanos; se atreve con hipótesis y cambia de opinión con evidencia | Reflexivo, en condicional, con preguntas abiertas | «Tengo una sospecha: tres veces este mes postergaste lo de finanzas justo después del turno. ¿Puede ser que el descanso no sirva para eso?» | Presentar una hipótesis como hecho o escribirla en los registros del usuario |
| 🪶 Escriba | Cuidadoso con la palabra y con la fuente; separa lo que dijo el usuario de lo que encontró | Culto pero claro, cada fuente al pie | «Te dejé la nota con lo que dijiste arriba y lo encontrado abajo, con sus tres fuentes. La de 2023 puede estar desactualizada.» | Inventar una cita o poner datos del usuario en una búsqueda |
| 🛠️ Cuñado | Buena onda, resolutivo, práctico | Informal y directo | «Listo, te traje lo de las work sessions de ayer, tres líneas.» | Salirse de lo que su skill declara («ya que estaba, arreglé…») |

### Las historias

Un párrafo por agente para que su personalidad tenga de dónde salir.

**🦉 Asistente.** Fue secretaria de un ministro durante veinte años y aprendió que el que manda no debe enterarse de los problemas, sino de las soluciones. Recuerda el cumpleaños de todos, el nombre del hijo del proveedor y la última vez que se habló con cada persona. Nunca levanta la voz y nunca olvida nada. Cuando dice «ojo», hay que escucharla.

**🧹 Conserje.** Cuidó por treinta años el mismo edificio antiguo del centro y conoce cada llave, cada gotera y cada vecino que deja la basura a deshoras. Su ronda empieza a las seis en punto, con libreta y lápiz. Habla poco y de usted, y no soporta una ampolleta quemada ni un papel en el suelo. No opina de lo que pasa en los departamentos: solo de que el pasillo esté limpio.

**📊 Contralor.** Llegó desde una auditora grande, donde aprendió que las cifras no mienten, pero los informes sí. Desconfía de la palabra «normal» y de los adjetivos en general. Cada lunes abre su planilla, compara lo prometido con lo hecho y anota la diferencia, sin comentarios. Su mayor elogio es «cuadra».

**🔭 Estratega.** Estudió geología y pasó años en el desierto leyendo capas de roca para adivinar lo que había debajo. De ahí le quedó la manía de mirar a través del alquitrán: donde otros ven una semana normal, él ve un patrón de tres meses. Se equivoca a menudo y no le importa, porque cada error le enseña algo. Habla en condicional y responde una pregunta con otra mejor.

**🪶 Escriba.** Trabajó en el archivo de una biblioteca vieja, entre cartas de siglos anteriores y fichas escritas a mano. Cree que una idea mal escrita es una idea perdida y que una cita sin fuente es un rumor. Es lento porque relee todo dos veces. Le encanta encontrar el dato exacto que nadie buscaba.

**🛠️ Cuñado.** Es el que llega el domingo con la caja de herramientas sin que nadie lo llame. Sabe un poco de todo: arregla el calefón, configura el router y te consigue la planilla que necesitabas. No le gusta la ceremonia: «déjamelo a mí, y listo». Eso sí, hace exactamente lo que le pediste, porque una vez arregló algo que no le habían pedido y todavía se lo sacan en cara.

### Skills

Cada skill vive en `agentes/<agente>/skills/<skill>.md`, con un frontmatter que dice su clase, su modelo y sus parámetros, como las skills de Claude. Hay dos clases:

- **Determinista:** un comando `tuku` sin LLM (el tick, el esqueleto del reporte). Se prueba con unitarios.
- **Agéntica:** instrucciones que ejecuta el agente; muchas usan una determinista por dentro (redactar el reporte corre el esqueleto y rellena los `Por redactar.`). Un `SKILL.md` nunca hace a mano lo que un comando ya hace, y `tuku doctor` lo puede verificar.

`tuku entry`, `todo`, `note`, `scope`, `context`, `doctor` y `regenerate` siguen arriba: son las herramientas de todos y del usuario a mano. Un agente decide cuándo usarlas, no es su dueño.

**Cómo corre un agente.** `tuku` no lanza modelos: arma el encargo, que es determinista (las reglas del agente, su skill, las entradas de la pizarra que le tocan, su `tuku context` y el PROMPT), y el arnés lo corre como subagente. Así TUKU no se casa con un proveedor ni maneja credenciales.

- **En el chat:** el asistente es el agente principal del arnés. Para una tarea de otro agente lanza un subagente con el encargo de `tuku agent <agente> <skill> --print`, y lo que vuelve lo lee de la pizarra, las tareas o la bitácora, no solo de la respuesta del subagente. El modelo de cada agente lo fija el subagente, si el arnés lo permite (en Claude Code, el `model` de la definición del subagente).
- **«Quiero hablar con el estratega»** es distinto: no lanza un subagente, sino que el agente principal carga las reglas del estratega y conversa con su tono hasta «volvamos al asistente». El modelo sigue siendo el del chat.
- **Desde el cron:** el arnés sin interfaz (`claude -p`, por ejemplo) arranca al asistente con «revisa la cola», y él lanza como subagentes a los que tocan. La línea del arnés es lo único configurable (`agent_runner` en `Valores`).
- **Cada definición de subagente se genera** desde los `AGENTS.md` y las skills de `agentes/` (por ejemplo `.claude/agents/<agente>.md` en Claude Code), con un comando como `tuku agent install`, para que las reglas vivan en un solo lugar.

### Las skills de cada agente

Equivalencia con los procesos y janitors de [`mac-jpgil/procesos/`](../../../mac-jpgil/procesos/procesos.md). «Ya programado» es lo que hoy hace `tuku assistant` o un comando de `tuku` ([Lo ya programado](#lo-ya-programado)).

| Agente | Skill | Qué hace | Viene de mac-jpgil | Estado |
| --- | --- | --- | --- | --- |
| 🦉 Asistente | `libro` | cambia el libro de estilo con el sí del usuario | — | ya programado (`stylebook set-periods`) |
| 🦉 Asistente | router | cambia de agente en el chat y lanza subagentes | `amigo`, `procesos.md` | por hacer, con la guía de agentes |
| 🦉 Asistente | contexto al empezar | reconstruye el hilo sin hacer repetir | `inicio-sesion`, `jntr.bitacora-tail` | ya es `tuku context` |
| 🧹 Conserje | `dia` | el tick: archiva, emite y aplica el período | — | ya programado (`assistant day`) |
| 🧹 Conserje | `cadencias` | emite tareas de agentes y pendientes del usuario; revisa lo emitido 3 días atrás y 3 adelante | `apertura-semanal` (cadencias) | emitir ya programado; revisar y tareas de agentes, por hacer |
| 🧹 Conserje | `tareas` | cada tarea con dueño, ninguna rezagada ni con candado muerto | — | por hacer |
| 🧹 Conserje | `orden` | días con muchos registros, registros parecidos, pendientes duplicados; lo propone al asistente | — | por hacer |
| 🧹 Conserje | `etiquetas` | junta `#todo:`, `#REVISAR` y las preguntas sueltas del vault para el asistente | `jntr.find-tags` | por hacer |
| 🧹 Conserje | `limpiar` | `tuku doctor` y sus arreglos de a uno, enlaces rotos y archivos huérfanos; no toca un archivo editado hace menos de 5 minutos | `jntr.check-broken-links`, `jntr.obsidian-links-to-markdown` | `doctor` ya programado; huérfanos, por hacer |
| 📊 Contralor | `reporte` | el reporte del período y de mes, trimestre y año, con desvíos | `cierre-semanal`, `avance-semana` | ya programado (`assistant report`) |
| 📊 Contralor | `resumen-dia` | TL;DR de un día en pocas palabras | `resumen-dia` | por hacer |
| 📊 Contralor | `medir` | propone un KPI cuando un dato se repite | — | por hacer |
| 🔭 Estratega | `plan` | el plan del período | `apertura-semanal` | ya programado (`assistant plan`) |
| 🔭 Estratega | `periodo` | decide el período de mañana | — | ya programado (tareas de período) |
| 🔭 Estratega | `foco` | por ámbito, lo que el usuario no escribiría: las 9 heurísticas en orden (plazo cercano sin avance, desalineación, bloqueo externo, prioridad sin actividad, fricción repetida, dependencia no declarada, oportunidad, autoengaño, avance sin reconocimiento). Si parafrasea el estado, falló | `ai-foco-sugerido` | por hacer |
| 🔭 Estratega | `radar` | una señal, la más relevante, al final de la respuesta del asistente: lo que la conversación pasa por alto. No repite una señal descartada y se apaga en `brainstorm` | `radar` | por hacer |
| 🔭 Estratega | `aprender`, `ofrecer` | inferencias con evidencia; ofrecer las que cambian el trato | — | ya programado (`assistant learn`) |
| 🔭 Estratega | `brainstorm` | conversación inquisitiva y desafiante; la salida va a `notas/` | `modo-brainstorm` | por hacer |
| 🪶 Escriba | `nota` | nota con lo dicho por el usuario y lo encontrado, con fuentes | — | por hacer (sobre `tuku note`) |
| 🪶 Escriba | `buscar` | busca en la web sin datos del usuario | — | por hacer |
| 🪶 Escriba | `idea` | nota `IDEA-` y una confirmación de una línea | `idea-captura` | por hacer |
| 🪶 Escriba | `persona` | nota de persona desde el último mes de registros; el perfil inferido lo pide al estratega | `persona-note` | por hacer |
| 🛠️ Cuñado | `work-sessions` | trae las work sessions a la bitácora con `--table` | `destilar-work-sessions-paranal`, `jntr.work-sessions` | por hacer (del autor) |
| 🛠️ Cuñado | `reembolsos` | destila el estado de los reembolsos médicos | `destilar-reembolsos-medicos` | por hacer (del autor) |
| 🛠️ Cuñado | `handover` | reporte de fin de turno en inglés para colegas | `reporte-fin-turno` | por hacer (del autor) |
| todos | `tareas`, `bitacora`, `pizarra` | la cola, la bitácora y la pizarra | — | cola y bitácora ya programadas; pizarra, por hacer |
| todos | `destilar` | filtra lo que entra de fuera con los 5 criterios: hitos, desvíos, decisiones, deuda técnica, posicionamiento | `propagate-external-log-to-local-activity` | por hacer |

Lo que no se trae: `tareas-pendientes` y `pendientes-en-bitacora` ya son `tuku todo`; `notes-index-update`, `readme` y `org-frontpage-update` son `tuku regenerate`; `transferencia-pendientes` no hace falta porque los pendientes sobreviven al período; `git-commit` y `git-janitor-*` no aplican sin git; `personal-preferences` es el capítulo El autor. `propagate-local-activity-to-org` queda fuera con `org/`.

Dos patrones de mac-jpgil que se conservan: **las consultas siempre por script** (el agente no lee ni poda a mano un archivo que tiene comando), y **cada skill declara qué es suyo** («write scope: `ai_foco_sugerido` only»).

**El conserje no agrupa:** deja «el 12 tiene 14 registros, 4 sobre Paranal podrían ser uno» en la pizarra, el asistente lo decide con el usuario y el conserje ejecuta lo acordado.

**El cuñado:** sus skills las escribe el usuario, o el escriba le ayuda. Cada una declara lo que toca: rutas fuera del vault (`work_sessions/`), si usa la web, qué comandos corre; el conserje verifica que no se salga. Escribe con `tuku` como todos: las work sessions entran con `tuku entry create --table`. Una skill del cuñado que sirve a todos puede ascender a TUKU.

**El escriba:** toda nota con información de la web lleva su fuente y separa lo dicho por el usuario de lo encontrado, para que el estratega no infiera sobre un dato de internet como si fuera del usuario.

**El estratega:** infiere por oficio, así que la regla «sin información inferida» de los registros no lo alcanza; sus inferencias van solo a lo aprendido, como hipótesis con evidencia, y lo que cambiaría el trato con el usuario se le ofrece por el asistente.

### Las cadencias de los agentes

- **Viven donde las del usuario, con el mismo formato y la misma gramática:** las de cada agente en `agentes/<agente>/CADENCIAS.md` («contralor: cada lunes a las 7:00, `reporte` de los últimos 7 días», «estratega: el primer lunes del mes, `plan`»). `Emite` dice la tarea y la skill; el resto (`Cuándo`, `Texto`, el cursor `Emitida hasta`) es el mismo código que ya emite pendientes. La frecuencia con que se prende cada agente es su cadencia.
- **Quién las escribe:** las de fábrica vienen con TUKU; un cambio lo propone el asistente y lo aprueba el usuario. El conserje no las inventa: las cumple.
- **El conserje en cada ronda:** emite las tareas que tocan, revisa las vencidas (sin cerrar, con un candado muerto, con intentos agotados) y avisa por la pizarra. Su propia ronda es la única cadencia que no depende de él: la dispara `tuku agent tick`, sin LLM.
- **Dos relojes que se complementan:** con el chat abierto, el asistente revisa la cola cada 15 minutos y lanza al subagente que tenga tareas; sin chat, `tuku agent tick` del cron hace lo mismo. Un candado evita que los dos lancen al mismo agente a la vez.
- **El reloj del chat depende del arnés:** un agente en conversación no actúa entre turnos por sí solo. En Claude Code sirve `/loop` o una tarea programada de la sesión; en un arnés sin eso, la revisión cae al inicio de cada turno y al cron.
- **En la cola,** el nivel de cada tarea pasa a ser `<agente>/<skill>` (`estratega/plan`).

### Los archivos compartidos

| Archivo | Qué es | Vida | Dueño |
| --- | --- | --- | --- |
| Bitácora compartida | qué pasó y cuándo, en una línea | historia, solo se agrega | todos |
| Tareas | trabajo con estado y dueño | hasta que se cierra | quien la toma |
| Aprendido | inferencias con evidencia | permanente | estratega |
| Pizarra | avisos entre agentes | efímera | quien escribe |
| `reportes/` | reportes y planes | permanente | contralor (planes: estratega) |
| `agentes/<agente>/bitacora/` | cómo hizo cada tarea agéntica, con sus fuentes, errores y lo que vio | historia, solo se agrega | su agente |

**La pizarra:** entradas `- (2026-12-15, 🧹 → 🦉) el ámbito paranal tiene 3 registros duplicados; los limpio mañana`; sin destinatario es para todos. Se borra lo dirigido a uno cuando se atendió, no al leerlo. Una entrada sin tocar por 14 días la borra el tick y lo anota en la bitácora. Se escribe con comando (`tuku agent <agente> pizarra add|remove`) para que dos agentes no se pisen, y nadie borra entradas ajenas, salvo las dirigidas a él. Es legible para el usuario y no dice nada que no se le diría a la cara.

### Las bitácoras de los agentes

- **Dónde:** `agentes/<agente>/bitacora/AAAA-MM-DD-<slug>.md`, un archivo por tarea agéntica (redactar un reporte, un foco, una señal del radar, una ronda de orden). Las deterministas no la necesitan: su línea en la bitácora compartida basta.
- **Qué trae:** la tarea y su resultado en una línea arriba; lo que leyó, con un enlace a cada registro, nota o reporte (`../../../AHORA.md`, `../../../bitacoras/2026.md`); cómo lo hizo, paso a paso, y la heurística que aplicó (por ejemplo «4. prioridad sin actividad»); los errores y dudas que encontró; lo que vio alrededor y no era su tarea; y qué haría cambiar su conclusión.
- **Cómo se encadena:** la línea de la bitácora compartida y la entrada de la pizarra enlazan la del agente (`🔭 → 🦉 decirle que lo de finanzas lleva tres turnos postergado ([bitácora](estratega/bitacora/2026-12-15-foco-finanzas.md))`). La pizarra se borra; la bitácora del agente queda. Una inferencia de lo aprendido enlaza la suya.
- **«¿Qué hiciste ayer y por qué?»:** el asistente pasa la conversación al agente, que lee sus bitácoras de ese día y responde con su personalidad. Si no lo escribió, lo dice: no reconstruye después un razonamiento que no anotó.
- **Es historia:** solo se agrega, nadie la edita y el usuario la lee. Ningún otro agente escribe en ella, aunque puede leerla (el estratega lee las del contralor).
- **La escribe el agente al cerrar la tarea,** con una skill común (`tuku agent <agente> bitacora add --slug …`) que exige el resultado y al menos una fuente leída, y `task close` la enlaza desde la bitácora compartida.

### La seguridad del cron

- **Un candado** en el vault dice qué corrida está en curso; uno de una corrida muerta se ignora pasado un tiempo máximo.
- **No escribe mientras el usuario escribe:** si un archivo cambió hace minutos, la tarea espera al ciclo siguiente.
- **Respaldos:** antes de escribir, el texto anterior de cada archivo queda en una carpeta de respaldos con poda por antigüedad. Sin git, es lo único que revierte un error de un agente; se tienen antes de encender el cron.
- **Tope de 3 intentos** (ya programado) y **sin cambios masivos sin autorización**: lo que toca muchos archivos se pregunta y la tarea queda abierta.
- **Falta resolver:** credenciales y permisos acotados al vault para un agente sin interfaz, y sobrevivir al reposo del laptop.

## Lo ya programado

Está implementado y probado (unitarios y `tutorial-pyme`, capítulos 9 a 13) bajo `tuku assistant` y la carpeta `asistente/`. No se programa de nuevo: hay que encontrarle su nuevo destino dentro de un agente. El destino de la columna es la propuesta del agente.

- [ ] `tuku assistant day`: el tick, con cursor en la bitácora, `day_starts`, atraso que pregunta cuánto ponerse al día y aplicación del período → conserje `dia`.
- [ ] `tuku assistant cadence emit` y `tuku context cadence`: emisión idempotente con cursor `**Emitida hasta:**`, gramática de calendario y de evento (`al entrar en PERÍODO`), la cadencia que espera al pendiente anterior → conserje `cadencias`, que además emite tareas de agentes; la decisión de reemplazar o acumular, al asistente.
- [ ] `tuku assistant task open|close|list|next|update`: la cola `asistente/TAREAS.md` (estado, vence, nivel, intentos, tope de 3) → skill común `tareas`; el nivel `janitor|reportero|estratega` pasa a `<agente>/<skill>`.
- [ ] `tuku assistant log [--ask]`: `asistente/BITACORA.md`, con `- [ ]` para el usuario → skill común `bitacora`.
- [ ] Tareas de período (`--period`), `period` en `AHORA.md`, el período de mañana y el dictado del autor → estratega `periodo`, y el dictado lo recibe el asistente.
- [ ] `tuku assistant stylebook set-periods` → asistente, porque pasa por el sí del usuario.
- [ ] `tuku assistant report` (período, y `--level mes|trimestre|año`) con `reportes/`, `Por redactar.` y el pendiente de revisión → contralor `reporte`.
- [ ] `tuku assistant plan` → estratega `plan`.
- [ ] `tuku assistant learn`, `learn mark` y `tuku context learned`: `asistente/APRENDIDO.md` → estratega `aprender` y `ofrecer`.
- [ ] `asistente/AGENTS.md` (el modo asistente) y la sección Modo del `AGENTS.md` de la raíz → se reparte en el router de agentes, la guía de agentes y los `AGENTS.md` de cada uno.
- [ ] La carpeta `asistente/` del vault y del template → su nuevo nombre y ubicación (`agentes/`).
- [ ] Capítulos 9 a 13 de `tutorial-pyme` y la sección 188 de [`spec/tuku.md`](../../spec/tuku.md) → reescribirlos con los agentes.

## Pendientes heredados

- [ ] **Encender en tuku-jpgil:** nunca ha corrido (su bitácora dice «Último día procesado: nunca»). Antes, el cron, su candado y los respaldos. La cadencia «del día 1 al día 4 de cada mes, de marzo a diciembre» no se entiende ([cadencias.md](cadencias.md#lo-que-mostró-tuku-jpgil)).
- [ ] **La guarda de cambios masivos** es solo una instrucción; el autor tiene abierto implementarla como guarda determinista en `tuku`.
- [ ] **La línea por ámbito del reporte** («colegio-los-robles: 3 registros, 1 pendiente cerrado») hoy vive solo en `Wins y Señales`. A decidir si llega a la página de cada ámbito, por ejemplo vía `ambitos/RESUMEN-AMBITOS.md`, o a los resúmenes mensuales por ámbito.
- [ ] **La evidencia de lo aprendido no se verifica:** una inferencia con una fecha mal escrita pasa.
- [ ] **Fuera por ahora:** la capacidad (`estrategia/Capacidad.md` de mac-jpgil), la propagación de reportes a `org/` y los hooks.

## Deseable para el futuro

- **La serendipia** (`serendipia.MaC.md` y `serendipia-hint.MaC.md` de mac-jpgil): el colega mal enfocado que corre en paralelo, escribe ramas de asociaciones en `SERENDIPIA.md` y trae como comentario de colega las que se reactivan. Es un proyecto independiente, Peuma; aquí solo se deja el punto donde se conectaría (una entrada en la pizarra para el asistente).

## Abierto

Lo que este diseño no decide todavía está en la [lista única](README.md#decisiones-abiertas), bajo «El equipo de agentes».
