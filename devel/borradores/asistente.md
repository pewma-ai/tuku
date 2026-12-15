---
type: "Draft"
title: "El asistente"
description: "Tick diario, cadencias, períodos y reportes: el hito 2 traído desde mac-jpgil."
status: "en implementación"
progress: "95"   # % estimado: fases 0 a 5 hechas; faltan la línea por ámbito de `tuku regenerate`, la capacidad y `org/`
Created: "2026-12-14"
Updated: "2026-12-15"
origin: "conversación del 2026-12-14 sobre mac-jpgil"
next: "empezar el asistente en tuku-jpgil (traer lo que le falta del template, encender el tick) y ajustar lo que el uso diga"
related: ["cadencias.md", "../roadmap.md", "../../src/tuku/cadence.py"]
---

# El asistente: tick diario, cadencias, períodos y reportes

> [!todo] Pendiente de este borrador
> Las fases 0 a 5 están implementadas y probadas con unitarios y con `tutorial-pyme` (capítulos 9 a 12), pero el asistente todavía no corre en el vault real: en tuku-jpgil `asistente/BITACORA.md` dice «Último día procesado: nunca» y `TAREAS.md` está vacía. Lo que sigue sin hacerse es esto, cada cosa con qué es, qué hay hoy y qué decidir.
>
> - [ ] **Empezar en tuku-jpgil.** El vault se instaló antes de las fases 3 a 5 y le falta `asistente/APRENDIDO.md` (su `asistente/AGENTS.md` lo enlaza y `tuku doctor` marca el enlace roto) y, en su `AGENTS.md` de la raíz, «Un dictado del autor» y «Lo que te dejó el asistente para preguntar». Tiene ya `periods: [turno, descanso]`, `period: descanso` en `AHORA.md` y 4 `CADENCIAS.md`. En una copia del vault, `tuku assistant cadence emit` del 2026-12-15 abrió 3 pendientes, dejó uno esperando al anterior y no entendió «del día 1 al día 4 de cada mes, de marzo a diciembre» ([cadencias.md](cadencias.md#lo-que-mostró-tuku-jpgil)). Faltan el cron, su candado y los respaldos de `asistente/respaldos/` ([propuesta](#idea-del-autor-tareas-del-asistente-y-un-cron-cada-10-minutos)); sin git en el vault, esos respaldos son lo único que protege al vault de un error del asistente, así que el agente propone tenerlos antes de encender el cron.
> - [ ] **La guarda de cambios masivos.** `asistente/AGENTS.md` del template dice desde el 2026-12-14: «Sin cambios masivos sin autorización explícita», y que si una tarea lo implica el asistente se detiene y lo pregunta con `tuku assistant log --ask`. Es solo una instrucción; el autor tiene abierto el pendiente de implementarla como guarda determinista en `tuku`.
>
> - [ ] **La línea por ámbito en `tuku regenerate`.** Es lo único que contradice una decisión del diseño. Desde el 2026-12-14 existe `ambitos/RESUMEN-AMBITOS.md`, con una sección por ámbito (estado, foco y pendientes) que cada página transcluye: la línea del período podría ir ahí y no en cada página.
>   - **Qué es:** al escribir el reporte de un período, el asistente deja una línea por ámbito con actividad, por ejemplo `colegio-los-robles: 3 registros, 1 pendiente cerrado`. El diseño dice que `tuku regenerate` la copia a la sección «Resumen reciente» de la página de ese ámbito. Así quien abre `ambitos/colegio-los-robles/colegio-los-robles.md` ve una línea por período sin abrir cada reporte. Reemplaza al `actividad/actividad.md` de mac-jpgil, donde el cierre semanal escribía a mano una línea por área.
>   - **Qué hay hoy:** la línea existe, pero solo dentro de «Wins y Señales» de `reportes/AAAA-MM-DD-<período>.md`. Nadie la copia a la página del ámbito, y «Resumen reciente» sigue diciendo «Nada por ahora».
>   - **Por qué no se hizo:** `tuku regenerate` tiene hoy tres temas: `todo` (los recuadros de `AHORA.md` y `ambitos/RESUMEN-AMBITOS.md`), `scope` (la actividad y los hijos de cada página de ámbito) e `index` (los `index.md`). Esto sería un cuarto, `report`. Se dijo que `regenerate` queda como está, y no está claro si eso significaba solo que no pase por `tuku assistant` o también que no se toque.
>   - **A decidir:** agregar el tema `report` a `tuku regenerate`, o dejar la línea solo en el reporte.
> - [ ] **Capacidad (`estrategia/Capacidad.md` de mac-jpgil).** Mide cuánto cabe en un período. Quedó fuera a propósito. Antes hay que resolver cómo se suman las magnitudes: qué queda de un día al restarle «casi todo el día» y «un rato», y cómo se combinan dos costos el mismo día (decisión abierta en el [README](README.md#decisiones-abiertas)).
> - [ ] **Propagación a `org/`.** Que un reporte llegue a otras carpetas del vault. Quedó fuera a propósito, y exige limpiar antes los wikilinks para poder compartir un reporte.
> - [ ] **Hooks.** Solo se señaló el punto de enganche (el docstring de `assistant.set_periods_in_vault`) y no se implementó nada. Sigue abierto qué es un hook: dónde se configura, qué lo dispara y qué puede correr.
> - [ ] **La evidencia de `learn` no se verifica.** `tuku assistant learn` exige evidencia pero no comprueba que el registro citado exista, porque los encabezados de día de `AHORA.md` no son anclas estables. Una inferencia con una fecha mal escrita pasa.

Conversación del 2026-12-14 sobre cómo traer desde mac-jpgil a TUKU dos capacidades: inyectar cadencias y generar el plan y el resultado de cada ciclo. Es el diseño del [hito 2](../roadmap.md#hito-2-estrategia). Nada de aquí es norma todavía; se separa lo que decidió el autor de lo que propuso el agente.

## Por qué no se copia mac-jpgil

En mac-jpgil el archivo de la semana (`actividad/2026-12-01 paranal.md`) lo contiene todo: el plan, las cajas de pendientes, los días y el TL;DR. La apertura (`procesos/apertura-semanal.MaC.md`) inyecta las cadencias leyendo las fechas de la semana contra `estrategia/Cadencias.md`, y el cierre (`procesos/cierre-semanal.MaC.md`) reconcilia las cajas, genera `actividad/Avance semana.md` (`procesos/avance-semana.MaC.md`) y escribe una línea por área en `actividad/actividad.md`.

En TUKU esas piezas ya están separadas: los días en `AHORA.md`, que se actualiza a diario, y en `bitacoras/`; los pendientes en `PENDIENTES.md`, que sobrevive al ciclo; y la ventana de `window_days` hace de recordatorio. Tres consecuencias:

- **No existe «escribir hacia atrás».** El problema de [cadencias.md](cadencias.md#dos-consecuencias-de-implementación) era modificar una semana ya abierta. Aquí una cadencia nueva emite desde hoy en adelante.
- **Los pendientes no se heredan.** Al cerrar un período solo se revisan los atrasados.
- **Las bitácoras de `archive.py` son semanas de lunes a domingo**, y los ciclos del autor no (turnos de martes a martes, descansos de miércoles a lunes). El reporte de un período lee un rango de fechas, nunca depende de los archivos de bitácora.

## Decisiones del autor

### El tick diario

- **Un proceso automático corre cada día a las 6:00** y genera lo que corresponde porque empezó un día nuevo, por ejemplo recalcular las cadencias. La hora es `day_starts: "06:00"` en `Valores`: el tick no procesa un día antes de esa hora, aunque el cron corra cada 10 minutos.
- **TUKU puede quedar dormido meses.** El tick siempre ejecuta lo que corresponde ahora y pregunta cuántos de atrás ejecutar.

### Cadencias

- **Tres tipos:** las de TUKU, las del usuario y, más adelante, las entre agentes.
- **Las cadencias de un proyecto mueren con él.** Viven en su ámbito, y cuando el proyecto termina dejan de existir.
- **La cadencia es configuración, el pendiente es un acto.** La cadencia la dejó el autor alguna vez y no es un acto deliberado suyo. Emitir su pendiente es un acto del asistente: queda en su bitácora el momento en que lo insertó, y el pendiente se ve en la lista del autor. Las cadencias de calendario las emite el tick en nombre del asistente; el agente interviene donde hay juicio: reemplazar o acumular, y las cadencias de evento.
- **El pendiente nuevo de una cadencia deja obsoleto al anterior si sigue abierto, salvo que el agente decida acumularlo.** Por ejemplo, el pendiente de comprar el pasaje de bus de esta semana reemplaza al de la semana pasada. En la bitácora del agente queda marcado que la ocurrencia anterior no se completó.
- **El agente decide si el pendiente anterior se reemplaza o se acumula**, y si tiene dudas le pregunta al usuario.
- **`tuku context cadence` las recopila todas:** las de todos los ámbitos y las de TUKU.

### La operación de TUKU vive aparte

- **Las instrucciones de la operación no van en el `AGENTS.md` de la raíz**, porque entorpecerían el uso diario. Van en otro `AGENTS.md`.
- **El `AGENTS.md` de la raíz es un router.** Cuando el cron lo activa, se le pide explícitamente el modo asistente, y lee `asistente/AGENTS.md`. Si no se le dice nada, es el modo conversación, de cara al usuario.
- **TUKU tiene archivos internos de su operación, dentro del vault:** una bitácora interna, el TUKU del TUKU. Es el equivalente a la bitácora del secretario del autor, si fuera humano, y el análogo de `AGENT-log.md` de mac-jpgil, donde el agente avisa lo importante que no logra resolver.
- **`APRENDIDO.md` se lee solo cuando se necesita, no en cada momento:** en temas estratégicos, o cuando el agente tiene una duda sobre qué puede pensar el usuario.
- **La operación vive en la carpeta `asistente/` del vault.** Es el mismo nombre con que el `AGENTS.md` del vault define el rol del agente («Eres el asistente personal del usuario»), y no se confunde con el comando ni con el repositorio `tuku`.
- **Su plan de trabajo son tareas, no pendientes:** la ejecución de las cadencias y de las tareas rutinarias.
- **Su bitácora dice qué ejecutó, cuándo, y si hubo una señal, una falla o algo que lo sorprendió.**
- **TUKU hace inferencias propias:** el modo de trabajar del autor, la forma de operar de un proyecto que lo sorprende. Van a `APRENDIDO.md` y se leen solo cuando hace falta.

### Todo se corre a mano

- **Lo que hace el asistente son comandos que también se pueden correr a mano.** De otra forma no hay cómo testearlo.
- **La lógica del asistente se esconde dentro de `tuku assistant XXX YYY`.**
- **Todo cambio del libro de estilo es `tuku assistant stylebook XXX YYY`**, por ejemplo el vocabulario de períodos.
- **Toda tarea de mantención nueva pasa por `tuku assistant`, aunque la dicte el usuario**, para poder configurarle hooks si hace falta. `tuku doctor`, `tuku scope` y `tuku regenerate` se quedan como están.
- **Los hooks solo se señalan:** el punto donde se engancharán, sin implementarlos.
- **Se implementó antes del traspaso a tuku-jpgil** (2026-12-14), aunque [tuku-jpgil.md](tuku-jpgil.md) diga que las reglas salen del uso; ahora es el uso el que lo ajusta.

### Sin git

- **TUKU no usa git por defecto.** Nada del diseño puede depender de commits, `git status` ni del historial de git.
- **El vault es solo un directorio, sin git** (2026-12-15). El de JPG irá a Google Drive para compartirlo. Un respaldo versionado (una copia de un solo sentido por rsync a un directorio con commit periódico) lo monta el usuario si lo quiere, fuera de TUKU.

### Marcar el tiempo

- **El frontmatter de `AHORA.md` dice el período en curso:** turno, descanso, semana laboral, fin de semana, vacaciones, viaje de trabajo.
- **Ese vocabulario lo controla el libro de estilo.**
- **El período en curso no se escribe con un registro ni sale de un YAML determinista.** Las cosas se complican: los turnos cambian, hay feriados entre medio. Arriba, en el capítulo El autor del libro, una sección dice aproximadamente cómo trabaja el autor.
- **A las 6:00 el asistente lee esa sección y decide qué período es hoy**, con `tuku assistant day`, y deja marcada la tarea del día siguiente con el período que será.
- **El autor puede avisar el cambio:** «mañana parto mi descanso hasta dentro de 8 días». El asistente marca las tareas y así sabe cuándo cambiar de modo.

### Reportes y plan

- **Los cierres van al revés:** primero se escribe el cierre y después queda un pendiente para que el usuario lo revise. Es lo que el autor hace hoy con mac-jpgil: pide el cierre de turno y lo edita a mano después.
- **El reporte de cada período junta el TL;DR, los Wins y las Señales de las bitácoras de mac-jpgil con el avance de semana.**
- **La granularidad la decide el usuario**, de forma sencilla. También qué niveles hay (mes, trimestre, año), quizá en el libro de estilo. Los reportes enlazan con revisiones trimestrales y anuales.
- **El plan siempre se genera automáticamente** y abre un pendiente para que se revise.
- **TUKU aprende del usuario y sugiere.** Por ejemplo, le pregunta a la dueña de la pyme si quiere hacer el plan de la semana el viernes en la tarde o el lunes muy temprano.

## Propuesta del agente

### El tick

- **`tuku assistant day` es un comando, no un cron.** El cron (launchd, Task Scheduler, cron) solo lo llama, así que se puede correr a mano (principio 1) y su instalación se suma a la de `tuku` en los tres sistemas ([TODO.md](../../TODO.md)).
- **Lleva cursor:** el último día procesado. Correrlo dos veces da un delta vacío. Cualquier comando que escribe puede correrlo primero, como hoy hace el archivado.
- **Dos capas.** La determinista (archivar, emitir cadencias, aplicar el período, rehacer las vistas, detectar que un período terminó) corre siempre y sin LLM. La agéntica (decidir el período de mañana, redactar el plan o el cierre) necesita lanzar un agente sin interfaz, con costo y credenciales; decidir el período la vuelve diaria.
- **Lo atrasado no se emite.** Si TUKU durmió tres meses, no abre noventa días de pagos ni redacta doce cierres: anota en su bitácora qué dejó de correr («12 cierres de semana, 3 de gastos comunes, el cierre del trimestre») y abre en su plan el pendiente de preguntar cuánto recuperar.

### Los comandos

Cada pieza del asistente es un comando que el cron llama y que también se corre a mano. La lógica del asistente se esconde bajo `tuku assistant <noun> <verbo>`: el `AGENTS.md` de la raíz y la ayuda de `tuku` que usa el autor no la muestran, y solo `asistente/AGENTS.md` la nombra. También pasa por ahí toda mantención nueva, aunque la dicte el autor, y todo cambio del libro (`tuku assistant stylebook …`), para colgarle hooks. Queda fuera `tuku context cadence`, que solo lee. `TUKU_NOW` fija el hoy, así que un test simula días, semanas o meses dormido sin esperar al reloj.

| Pieza | Comando | Qué hace |
| --- | --- | --- |
| El tick | `tuku assistant day` | Archiva, emite las cadencias, rehace las vistas y abre las tareas del día; sin LLM |
| Las cadencias | `tuku context cadence` | Todas las cadencias, de `asistente/` y de cada ámbito vivo, con su origen |
| Las tareas | `tuku assistant task open`, `tuku assistant task close`, `tuku assistant task list` | Las del asistente en `asistente/TAREAS.md` |
| El chequeo del cron | `tuku assistant task next` | Dice si hay una tarea abierta y vencida, y cuál; el código de salida le dice al cron si lanzar el modo agéntico |
| El período en curso | `tuku assistant day` | Aplica la tarea de período que vence hoy al frontmatter de `AHORA.md` |
| El vocabulario de períodos | `tuku assistant stylebook …` | Cambia `periods` en los `Valores` del libro |
| El esqueleto del reporte | `tuku assistant report` | Los registros y pendientes del período agrupados por ámbito |
| El modo agéntico | abrir el agente en el vault y pedirle «corre tus tareas» | Lee `asistente/AGENTS.md` y ejecuta lo que `tuku assistant task next` señala; el cron hace lo mismo sin interfaz |

Lo determinista se prueba con unitarios; el modo agéntico, con el arnés de los tutoriales, que ya corre un agente sobre un vault.

### El rincón de TUKU

Una carpeta visible y versionada dentro del vault, `asistente/`:

| Archivo | Qué es |
| --- | --- |
| `asistente/AGENTS.md` | Cómo opera en modo asistente: el tick, ponerse al día, decidir el período, los reportes. El `AGENTS.md` de la raíz lo enruta cuando la invocación pide el modo asistente |
| `asistente/CADENCIAS.md` | Las cadencias de TUKU: el plan del período, el cierre, el trimestre, el año. Archivar no es cadencia: lo hace todo comando que escribe |
| `asistente/TAREAS.md` | Su plan de trabajo, en tareas y no en pendientes (ver [abajo](#idea-del-autor-tareas-del-asistente-y-un-cron-cada-10-minutos)): «redactar el cierre de la semana 50», «preguntar cuánto ponerse al día» |
| `asistente/BITACORA.md` | Qué corrió, cuándo, qué falló o lo sorprendió. Lo que necesita al autor va con `- [ ]` hasta que el autor lo tacha, como `AGENT-log.md` |
| `asistente/APRENDIDO.md` | Las inferencias sobre el autor y sus proyectos, cada una con los registros que la sostienen. Se lee cuando hace falta, no en cada sesión |

- **Mismos formatos que el vault del autor**, para reusar los planners de `entry` y `todo`.
- **No empieza con `_`:** en los vaults de simulación `_` es del desarrollo y el agente del vault no lo lee.
- **Cuándo se lee `APRENDIDO.md`:** `asistente/AGENTS.md` nombra los momentos concretos (al armar un plan o un reporte, antes de sugerir algo, ante una duda sobre qué pensaría el autor), porque un modelo barato no infiere solo cuándo «hace falta». Puede ser un tema de `tuku context` que entra solo si se pide, como `cadence`.
- **De `APRENDIDO.md` al libro:** una inferencia que cambia el trato con el autor («revisa los planes el lunes temprano») se le ofrece como pregunta, y con su sí pasa al capítulo [El autor](../../template/vanilla/LIBRO-DE-ESTILO.md#el-autor).
- **Hay precedentes:** el memory stream con reflexión de [Generative Agents](https://arxiv.org/pdf/2304.03442), que cita la evidencia de cada reflexión; el [sleep-time compute](https://letta.com/blog/sleep-time-compute) de Letta, que consolida la memoria en el tiempo muerto, como el tick de las 6:00. El riesgo conocido es que una inferencia equivocada se acumule ([survey](https://arxiv.org/pdf/2603.07670)): por eso cada una lleva su dato.

### Cadencias

- **Dónde viven:** las de TUKU en `asistente/CADENCIAS.md`; las del usuario en `ambitos/<x>/CADENCIAS.md`, con el formato de [cadencias.md](cadencias.md) (`Cuándo`, `Emite`, `Texto`, `Procedimiento`, `Historia`). Archivar el ámbito en `ambitos/ARCHIVADOS/` apaga sus cadencias; un campo `Hasta:` opcional sirve para una cadencia temporal en un ámbito vivo.
- **`Emite` las distingue:** una del usuario emite un pendiente con `--due`; una de TUKU emite una acción interna de un vocabulario cerrado que `tuku doctor` verifica.
- **Emisión continua:** el tick convierte en pendiente cada ocurrencia que cae en el horizonte (al menos `window_days`). Un cursor visible en cada cadencia, `**Emitida hasta:** 2026-12-20`, evita reemitir lo que ya se cerró sin buscar en el historial, y se puede editar a mano.
- **Gramática de calendario:** día exacto mensual, lista de meses, anual, día de la semana y rangos que cruzan el fin de mes («31 al 4»). Cubre 12 de las 16 cadencias de `estrategia/Cadencias.md`.
- **Gramática de evento:** `al …`, por ejemplo «al entrar en descanso, el jueves del período» para el pasaje de bus.
- **Quién emite y dónde queda.** Al emitir, el registro va a `asistente/BITACORA.md` y no a `AHORA.md`: hoy `tuku todo open` escribe un `**Pendiente:**` en el día del autor, y la emisión de una cadencia necesita otro destino.
- **Ocurrencia obsoleta:** el pendiente anterior sale de `PENDIENTES.md`, y `asistente/BITACORA.md` anota «no se completó el pasaje del 2026-12-10». Ese dato alimenta `APRENDIDO.md` si se repite.
- **Reemplazar o acumular lo decide el agente.** El pasaje de un viaje que ya pasó se reemplaza; los gastos comunes de noviembre se acumulan, porque se siguen debiendo. Como es una decisión con criterio, el tick no borra nada: emite la ocurrencia nueva y, si la anterior sigue abierta, deja en `asistente/TAREAS.md` decidir qué hacer con ella. El `Procedimiento` y la `Historia` de la cadencia le dan al agente el contexto.
- **Las cadencias que requieren al agente** (reembolsos médicos) emiten un pendiente, y su `Procedimiento` dice qué hacer. `tuku` no corre scripts.

### Períodos

- **El frontmatter de `AHORA.md` dice `period: descanso`**, y `Valores` declara el vocabulario: `periods: [turno, descanso, vacaciones, viaje]` para el autor, `[semana laboral, fin de semana]` para Andrea.
- **El ritmo se describe en prosa**, arriba en [El autor](../../template/vanilla/LIBRO-DE-ESTILO.md#el-autor): «turnos de martes a martes en Paranal, descansos de miércoles a lunes; a veces se corren; los feriados cuentan». `Valores` solo declara el vocabulario.
- **Lo determinista aplica, lo agéntico decide.** A las 6:00, `tuku assistant day` busca la tarea de período que vence hoy («hoy: descanso»), la aplica al frontmatter de `AHORA.md` y anota el cambio en `asistente/BITACORA.md`. Después el modo agéntico lee El autor, lo reciente y lo dictado, decide el período de mañana y deja su tarea con vencimiento mañana. Cada día deja preparado el siguiente.
- **Un dictado ajusta la cadena.** «Mañana parto mi descanso hasta el 22» deja una tarea «descanso» para mañana y una «turno» para el 23; el 23 a las 6:00 el tick la aplica sin decidir nada.
- **La tarea de período lleva un campo de máquina** (`período: descanso`) además del texto, para que el tick no interprete prosa.
- **El modo agéntico pasa a ser diario**, con el modelo más barato (nivel janitor). Deja de ser opcional.
- **Si la cadena se corta** (laptop apagado, agente fallido), no hay tarea para hoy: el tick conserva el período de ayer y abre la tarea «decidir el período de hoy». Lo peor es un período atrasado un día, nunca vacío.
- **El pasado queda en `asistente/BITACORA.md`**, con cada cambio aplicado; de ahí el reporte saca dónde empezó y terminó cada período. **El futuro no necesita tabla:** las cadencias de evento emiten al entrar al período.
- **`period` no repone los ciclos.** El commit `524978d` (2026-11-02) quitó `cycle`, `from` y `to` porque `AHORA.md` era el archivo de un ciclo con fechas fijas y pasó a ser una ventana que avanza; [`archive.py`](../../src/tuku/archive.py) los borra con `without_cycle`. `period` es solo el tipo del período en curso y convive con la ventana.

### El reporte del período

Un archivo por período, `reportes/2026-12-01-turno.md`, que junta el TL;DR del cierre semanal y los capítulos del avance de semana:

1. **TL;DR:** Logros, Desviaciones y Aprendizajes.
2. **Plan:** intención del ciclo, qué no entra, restricciones y señales a vigilar. Es el borrador generado al abrir el período, ya revisado.
3. **Intenciones:** cada una con su veredicto y la siguiente acción (`success`, `info`, `warning`, `caution`).
4. **Desglose por intención y ámbito:** estado, pendientes que siguen abiertos y actividad, conservando los enlaces.
5. **Emergentes:** lo que no estaba en el plan.
6. **Wins y Señales**, y una línea por ámbito que `tuku regenerate` copia a la página de cada ámbito. Eso reemplaza `actividad/actividad.md`.

- **tuku, sin LLM**, junta los registros del rango agrupados por ámbito, y los pendientes abiertos, cerrados y atrasados del período: el esqueleto de los capítulos 4 y 5. Sería `tuku assistant report`.
- **El agente** clasifica por intención, escribe los veredictos, el TL;DR, los Wins y las Señales, y abre el pendiente «revisar el reporte del turno».
- **Los niveles superiores resumen al de abajo:** `reportes/2026-T4.md` se arma con los reportes del trimestre, y `reportes/2026.md` con los trimestrales.
- **El diagrama Mermaid** del avance de semana queda opcional.

Granularidad en `Valores`:

```yaml
periods: [turno, descanso, vacaciones, viaje]
reports: [período, trimestre, año]   # período: cada período del vocabulario; lo demás, unidades de calendario
day_starts: "06:00"
```

Andrea tendría `reports: [período, mes, año]`. `reports` mezcla a propósito los períodos con las unidades de calendario, y el libro lo dice. El momento del plan es una cadencia de TUKU: TUKU pregunta («¿el viernes en la tarde o el lunes temprano?») y la respuesta queda en el libro.

### Orden de construcción

Se implementa con subagentes, una fase por vez, con commit y push al cerrar cada fase y cada capítulo de tutorial. Los tests no configuran cron: corren `tuku assistant day` con `TUKU_NOW` e invocan al agente con el mensaje del modo asistente. Los tutoriales `tutorial` y `tutorial-pyme` ganan los capítulos que muestran cada fase.

0. **El router (hecho):** el `AGENTS.md` de la raíz del template abre con la sección Modo: conversación por defecto, y `asistente/AGENTS.md` solo si la invocación pide explícitamente el modo asistente. La conducta de cara al usuario se queda en la raíz, sin salto extra, para que un modelo barato no pierda el hilo.
1. **Cadencias de calendario, sin LLM:** formato, gramática con unitarios (el borde de mes, los meses, lo anual), emisión idempotente con cursor, `tuku context cadence`. Un capítulo de `tutorial-pyme` con Previred el día 10, y el traspaso de `estrategia/Cadencias.md` a tuku-jpgil como validación.
2. **El tick y el rincón de TUKU (hecho, 2026-12-14):** `tuku assistant day` con cursor y `day_starts`, `asistente/` con `TAREAS.md` y `BITACORA.md`, `tuku assistant task …`, la política de lo atrasado. Decisiones de implementación [abajo](#fase-2-decisiones-de-implementación); capítulo 10 de `tutorial-pyme`.
3. **Períodos (hecho, 2026-12-14):** el ritmo en El autor, las tareas de período, `period` en `AHORA.md`, el vocabulario en el libro, las cadencias de evento. Decisiones de implementación [abajo](#fase-3-decisiones-de-implementación); capítulo 11 de `tutorial-pyme`.
4. **Plan y reporte (hecho, 2026-12-14):** `tuku assistant report` y `tuku assistant plan`, las tareas del tick, el pendiente de revisión, la línea por ámbito (en el reporte; `tuku regenerate` queda sin tocar). Decisiones de implementación [abajo](#fase-4-decisiones-de-implementación); capítulo 12 de `tutorial-pyme`.
5. **Niveles superiores y aprendizaje (hecho, 2026-12-14):** `mes`, `trimestre` y `año`, `APRENDIDO.md` y `tuku assistant learn`. Decisiones de implementación [abajo](#fase-5-decisiones-de-implementación); capítulo 13 de `tutorial-pyme`.

### Fase 2: decisiones de implementación

Lo que el diseño dejaba abierto y la implementación fijó, en [`assistant_core.py`](../../src/tuku/assistant_core.py) (núcleo puro), [`assistant.py`](../../src/tuku/assistant.py) (casos de uso) y [`cli/assistant.py`](../../src/tuku/cli/assistant.py).

- **`TAREAS.md`:** tabla `| Estado | Vence | Nivel | Intentos | Detalle |`, `type: Tasks`. `Vence` es `AAAA-MM-DD` o con hora. `open` agrega al final (por defecto vence hoy, nivel janitor) y es idempotente por detalle. `close` borra la fila y deja `tarea cerrada: DETALLE. RAZÓN` en la bitácora; cerrar dos veces dice que ya estaba cerrada, y un detalle que no existe se rechaza con la lista de las abiertas. `next` imprime la primera `abierta` ya vencida, ordenada por `Vence` y luego por su lugar; sin ninguna, un rechazo con `error=False` (código 1, por `stdout`). `en curso` y `bloqueada` existen en el formato, pero ningún comando los fija todavía: queda para el candado y el tope de intentos.
- **`BITACORA.md`:** `type: Assistant Log`, el cursor `**Último día procesado:** AAAA-MM-DD` (o `nunca`) arriba, una sección `## AAAA-MM-DD` por día con el más nuevo primero, y líneas `- (HH:MM) texto` o `- [ ] (HH:MM) texto`. Una línea con el mismo texto bajo el mismo día no se repite: así el tick es idempotente aunque cambie la hora.
- **`tuku assistant log --body TEXTO [--ask]`:** no estaba en el diseño. Sin él el agente no tiene cómo escribir un `- [ ]` con un comando `tuku` y tendría que editar el archivo a mano.
- **El cursor del tick vive en la bitácora y no en git ni en otro archivo.** Se edita a mano; sin cursor (`nunca` o ausente) es la primera vez y nada está atrasado. Un cursor posterior a hoy no se retrocede.
- **Atraso:** con el cursor a 2 o más días de hoy, el tick procesa solo hoy y anota `TUKU no corrió N día(s)` con `- [ ]`, donde N son los días entre el cursor y hoy, ninguno de los dos incluido. Abre la tarea `preguntar cuánto ponerse al día` (janitor, vence hoy). No emite nada hacia atrás porque la emisión ya parte de hoy; no hace falta saltar ocurrencias.
- **Una cadencia que espera** (la ocurrencia anterior sigue abierta) se anota una sola vez en toda la bitácora, con `no se completó «texto» (vencía FECHA); la ocurrencia del FECHA de «cadencia» espera.`, y solo entonces abre la tarea `decidir qué hacer con el pendiente anterior de <cadencia>`. Si el agente la cierra y el pendiente sigue abierto, el día siguiente no la reabre. Efecto: cerrar la tarea sin resolver el pendiente deja la cadencia esperando para siempre; la resolución va con el agente.
- **`day_starts`** entra en `Valores` como texto `HH:MM` entre comillas (`config.inicio_del_dia`); un valor inválido se reporta en `tuku doctor` y rige el de fábrica, 06:00. Antes de esa hora el tick no escribe ni archiva. Un tick corrido a las 05:59 y otro a las 06:00 del mismo día dan el mismo resultado que uno solo a las 06:00.
- **`cadence emit` a mano** anota en la bitácora y abre la tarea de la cadencia que espera solo si esos archivos existen; no los crea. El tick sí los crea si faltan, desde `EMPTY_TASKS` y `EMPTY_LOG`, que un unitario compara con los de `template/`.
- **Sin git:** el tick no lee commits ni `git status`; su estado es el cursor.

### Fase 3: decisiones de implementación

En [`period.py`](../../src/tuku/period.py) (`period` de `AHORA.md` y campo de la tarea), [`assistant_core.py`](../../src/tuku/assistant_core.py) (`plan_period`, dentro de `plan_day`; `plan_task_open` y `plan_task_update`), [`cadence.py`](../../src/tuku/cadence.py) (`parse_event`, `plan_events`) y [`stylebook.py`](../../src/tuku/stylebook.py).

- **`periods` en `Valores`:** lista de textos sin repetir, y sin ellos no hay períodos (`config.periodos` devuelve `()`): `task open --period` rechaza y manda a `tuku assistant stylebook set-periods`. El libro del template declara `[semana laboral, fin de semana]`; el del vault de Andrea suma `vacaciones`. `doctor stylebook` avisa si falta la clave, y `tuku doctor period` si el `period` de `AHORA.md` no está en la lista.
- **Campo de la tarea:** el `Detalle` termina en `(período: descanso)`, visible y editable a mano; `Vence` es solo la fecha. Dos tareas con el mismo período y día son la misma aunque el texto difiera. Una tarea de otro período para ese día se reemplaza: manda la última, que es el dictado del autor.
- **El tick aplica la última tarea vencida (hoy o antes), no solo la de hoy:** si el tick no corrió, el período empieza en el día de la tarea y la bitácora lo dice (`período: vacaciones desde 2026-10-08 (antes: semana laboral)`). Las demás vencidas se cierran como reemplazadas. Una tarea cuyo período el libro ya no declara pasa a `bloqueada` y se pregunta al autor con `- [ ]`.
- **La cadena parte con la primera tarea de período.** Un vault sin `period` en `AHORA.md` no abre `decidir el período de hoy`: sin esa condición cada vault del template abriría una tarea diaria sin usar períodos. Es un desvío del diseño, que lo abría siempre.
- **`decidir el período de hoy` solo si no hay una tarea de período futura.** Otro desvío: con «vacaciones hasta el 22» solo hay tareas para mañana y el 23, y sin esta regla el tick abriría una tarea por cada día intermedio. La tarea futura dice hasta cuándo dura el período en curso. El modo agéntico deja la tarea de mañana solo si no hay ninguna futura; si el período no cambia, la deja igual y la cadena no se corta.
- **Cadencias de evento:** `al entrar en PERÍODO[, el DÍA del período]`, con el período de `periods` sin distinguir mayúsculas. Se emiten al aplicar un cambio de período (no si el período sigue igual), por `todo.plan_open` como las de calendario, con `--due` el día en que el período empieza o el primer día pedido desde ese día (el mismo, si coincide), y nunca en el pasado. Sin cursor: la entrada ocurre una vez porque la tarea que la provoca se consume, y el pendiente abierto de la entrada anterior hace esperar a la cadencia como en una de calendario. `cadence emit` a mano no las emite; sí avisa de las que no entiende.
- **`tuku assistant stylebook set-periods VALOR…`** reemplaza la línea `periods: […]` de `Valores` conservando su comentario (o la agrega al final del bloque), comprueba que el YAML siga válido y avisa del período en curso o de las tareas que dejaría fuera. Un `periods` en varias líneas se rechaza. El punto donde se engancharán los hooks es `assistant.set_periods_in_vault`: señalado en su docstring, sin implementar.
- **`tuku assistant task update TEXTO [--status] [--attempts] [--due]`:** `--attempts` es el total de intentos fallidos, no un incremento. Con 3 (`MAX_ATTEMPTS`) la tarea queda `bloqueada` aunque se pida otro estado, `task next` la omite y la bitácora lleva `- [ ]` para el autor (una vez). Repetir el cambio no hace nada.
- **`tuku context` sin tema** agrega `Período en curso: X.` al final de `# El autor`.
- **El `AGENTS.md` de la raíz** solo ganó una frase de enrutamiento (un aviso sobre el ritmo lo anota el asistente según `asistente/AGENTS.md#un-dictado-del-autor`) y no nombra comandos `tuku assistant`. `asistente/AGENTS.md` explica el período de mañana y el dictado.

- **Capítulo 11 con Haiku (2026-12-14):** CUMPLE sin ajustar las reglas de `asistente/AGENTS.md`. La primera corrida salió PARCIAL por un `check` mío que el juez no podía verificar (el archivo no estaba en el delta), y con el `check` reescrito la segunda salió CUMPLE. El agente dejó el período de mañana, entendió el dictado «mañana parto mis vacaciones hasta el 22» y escribió la cadencia de evento en el ámbito del colegio. En la corrida de 1 a 11 salieron CUMPLE 1, 3, 5, 8, 9 y 10, y PARCIAL 4, 6 y 7; el 2 salió ERROR, por conducta del modelo como en las corridas anteriores.

### Fase 4: decisiones de implementación

En [`report_core.py`](../../src/tuku/report_core.py) (núcleo puro), [`report.py`](../../src/tuku/report.py) (planners y casos de uso), [`assistant_core.py`](../../src/tuku/assistant_core.py) (`plan_day` abre las tareas) y [`cli/assistant.py`](../../src/tuku/cli/assistant.py).

- **`reports` en `Valores`:** lista de `período`, `mes`, `trimestre` y `año`; cualquier otro valor se rechaza con la lista válida (`config.problemas_de_valores`). Sin la clave rige `[período]`, y `doctor stylebook` la avisa si falta. Solo `período` hace algo en esta fase.
- **`tuku assistant plan` y no `report plan`:** argparse no admite `report` con opciones propias y un subverbo, y un verbo aparte es más corto. Es un desvío de la propuesta.
- **El rango sale de la bitácora:** `report_core.spans` lee las líneas `período: X desde FECHA (antes: Y)` y un período termina el día antes de que empiece el siguiente. Sin opciones se reporta el último cerrado; `--period` elige el último cerrado de ese nombre; con `--from` y `--to` manda el rango (`--to` es hoy si falta, y un `--to` solo se rechaza). El período de un rango lo dice la bitácora en el día de `--from`, o `AHORA.md`, o hay que pasar `--period`.
- **Un archivo por período, compartido por el plan y el reporte:** `reportes/AAAA-MM-DD-<período>.md`, con la fecha de inicio y el nombre sin tildes ni espacios. `plan` escribe el capítulo `Plan` y `report` suma el resto; los capítulos van siempre en el orden del libro. `Desglose por ámbito` y `Wins y Señales` se rehacen en cada corrida y los demás se conservan si ya existen, de modo que lo redactado queda. `Plan` no se reescribe una vez que existe: sus listas son del día en que empezó el período.
- **Marcador `Por redactar.`:** una línea visible, sin comentarios HTML. Dentro de `Plan` va bajo cada `###` que pide juicio, así un reemplazo con su título delante es único. `report` y `plan` dicen en qué capítulos quedan marcadores.
- **Qué entra en el desglose:** los registros del rango leídos con `context.registros_con_origen` (la misma lectura que `registros_desde`, con el archivo de cada línea para rehacer los links desde `reportes/`); las señales son los `**Señal:**`; los wins son los pendientes cerrados del rango; los abiertos y atrasados son las filas de `PENDIENTES.md` creadas hasta el último día del rango, y atrasada es la que ya había vencido ese día. Un pendiente que se cerró después del rango deja de aparecer como abierto cuando el desglose se rehace.
- **La línea por ámbito** va en `Wins y Señales` (conteos por ámbito con actividad), no en un capítulo propio. `tuku regenerate` no la copia todavía a la página de cada ámbito: **queda pendiente** y es lo que reemplaza `actividad/actividad.md`.
- **Los pendientes de revisión** (`revisar el reporte del período X (desde AAAA-MM-DD)` y `revisar el plan …`) los abre el comando por `todo.plan_open`, en el ámbito por defecto del libro, y anota en la bitácora `abrí el pendiente «…»`. No se reabren si hay uno abierto o si la bitácora dice que ya se abrió (así un pendiente cerrado no vuelve). El texto lleva la fecha de inicio para que dos períodos del mismo nombre no se confundan.
- **El tick abre las tareas** `redactar el reporte del período X terminado` (solo si había período anterior) y `redactar el plan del período Y` al aplicar un cambio de período, nivel reportero, vencen hoy, y las anota en la bitácora. Las dos dependen de que `reports` incluya `período`: es un desvío de la propuesta, que abría la del plan siempre. Quedó así para que un vault que pidió otro nivel no reciba tareas que no pidió.
- **`asistente/AGENTS.md`** dice cómo atender cada tarea: correr el comando, leer el archivo, reemplazar solo los `Por redactar.` con lo que el esqueleto sostiene y cerrar la tarea. `APRENDIDO.md` queda para la fase 5.

Fuera por ahora: la capacidad (`estrategia/Capacidad.md`), la propagación a `org/` y limpiar los wikilinks para compartir un reporte.

### Fase 5: decisiones de implementación

En [`level_core.py`](../../src/tuku/level_core.py) (calendario y esqueleto, puro), [`learned_core.py`](../../src/tuku/learned_core.py) (`APRENDIDO.md`, puro), [`report.py`](../../src/tuku/report.py) (`write_level_in_vault`), [`assistant_core.py`](../../src/tuku/assistant_core.py) (el tick) y [`cli/assistant.py`](../../src/tuku/cli/assistant.py).

- **Niveles:** `reports` admite `período`, `mes`, `trimestre` y `año` (ya lo validaba la fase 4, con la lista válida en el rechazo). `tuku assistant report --level mes|trimestre|año [--for 2026-12|2026-T4|2026]` escribe `reportes/2026-12.md`, `reportes/2026-T4.md` o `reportes/2026.md`; sin `--for`, la última unidad terminada. `--from`, `--to` y `--period` no van con un nivel, y `--for` no va sin él: se rechaza con la corrección.
- **Qué resume cada nivel:** el más cercano de abajo que `reports` pide (`lower_level`): con `[período, trimestre, año]`, el trimestre resume períodos y el año resume trimestres; con `[período, mes, año]`, el año resume meses. Un reporte pertenece a la unidad donde empezó (su `from`): un período que cruza el fin de trimestre cuenta en el que lo vio nacer.
- **Capítulos:** `TL;DR` y `Lecciones` (`Por redactar.`, se escriben una vez) y `Reportes incluidos` y `Sin reporte` (derivados, se rehacen siempre). `Reportes incluidos` trae, por reporte de abajo, su título enlazado con la ruta relativa, su `TL;DR` y su `Wins y Señales` (o `Lecciones` si el de abajo es mensual o trimestral) cuando ya están redactados; un `TL;DR` sin redactar se dice, no se copia el marcador. `Sin reporte` lista los períodos cerrados que la bitácora conoce y las unidades terminadas que no tienen archivo; un archivo que solo trae `Plan` no cuenta como reporte, y un período en curso no se espera. Frontmatter: `type: Report`, `description`, `level`, `from` y `to`.
- **El pendiente de revisión** es `revisar el reporte del trimestre 2026-T4` (o `del mes`, `del año`), abierto una vez por el mismo mecanismo de la fase 4 (no se reabre si está abierto o si la bitácora dice que ya se abrió).
- **El tick** abre `redactar el reporte del trimestre 2026-T4` (o `del mes 2026-12`, `del año 2026`), nivel estratega y vence hoy, cuando `reports` incluye el nivel y el cursor está en una unidad que ya terminó (`finished_between`): el primer tick del trimestre, año o mes nuevo, o el primero tras él si TUKU durmió. Sin cursor no abre nada. Con varias unidades terminadas abre solo la de la última y anota en la bitácora cuáles no corrieron, sin `- [ ]` porque la línea de «TUKU no corrió N día(s)» ya pregunta cuánto ponerse al día. Los tres niveles son estratega, el de `mes` también.
- **`APRENDIDO.md`:** una sección `##` por inferencia, con la regla de título, `Estado:` (`propuesta` al anotarla; `ofrecida`, `aceptada` o `descartada` con `learn mark`), `Tema:` opcional y `Evidencia:` con una línea `- AAAA-MM-DD: registro` por registro. `learn` rechaza una inferencia sin evidencia o con evidencia mal formada, y es idempotente por texto: la misma regla otra vez solo suma la evidencia nueva. `learn mark` acepta la regla entera o un fragmento que solo una inferencia contenga. Marcar `ofrecida` deja en la bitácora `- [ ] preguntar al autor si es así: «…»`, que el agente que conversa pregunta con sus palabras (el `AGENTS.md` de la raíz solo dice que las líneas `- [ ]` de la bitácora se preguntan); pasar la inferencia al capítulo El autor es del agente que conversa, con el sí del autor.
- **`tuku context learned`** (solo con el tema, como `cadence`) trae cada inferencia con su estado y su evidencia, y `tuku doctor learned` avisa un archivo sin `type`, una inferencia sin evidencia o con un estado desconocido. `asistente/AGENTS.md` nombra los momentos de lectura: al redactar un plan o un reporte, antes de sugerir algo, ante una duda sobre qué pensaría el autor y en los reportes de nivel superior.
- **Desvíos:** (1) la evidencia es el texto que dice el agente: `learn` no comprueba que el registro exista en `AHORA.md` ni lo enlaza (sin enlace automático, porque los encabezados de día de `AHORA.md` no son anclas estables). (2) El capítulo 13 reporta el trimestre `2026-T4` y no el `2026-T3`: el vault del capítulo 12 está en el 23 de octubre y el tiempo no retrocede, así que el primer fin de trimestre posible es el 31 de diciembre.
- **Verificación sin agente (2026-12-14):** por instrucción del autor los capítulos no se corrieron con agente. Se verificó con unitarios ([`test_report_levels.py`](../../tests/unitarios/test_report_levels.py), [`test_learned.py`](../../tests/unitarios/test_learned.py)) y a mano, con `TUKU_NOW`, en un vault de `playground/` partido del vault inicial de `tutorial-pyme`: `day` por los períodos, `report`, el tick del 31 de diciembre y del 1 de enero (abre las tareas del trimestre y del año, y no las repite), `report --level trimestre` (idempotente, conserva lo redactado, un solo pendiente de revisión), `report --level año` (lista los trimestres sin reporte), `learn` (con y sin evidencia, repetido), `learn mark ofrecida` (deja el `- [ ]`), `context learned` y `doctor` sano.
- **Pendiente, con el autor:** correr `test-tui.py tutorial-pyme 1-13` con Haiku. El capítulo 13 nunca corrió con agente y sus reglas en `asistente/AGENTS.md` (reporte de nivel superior, `Lo aprendido`) no están probadas con un modelo barato. El capítulo 8 (`tuku doctor` y «Hazlo enojar») salió ERROR en una corrida de 1-12 y no se reprodujo en cuatro corridas con Haiku sobre el commit `e583ac8` (una de 1-8 y tres del 8 solo, todas CUMPLE); ni el doctor, `period`, `asistente/` ni el `AGENTS.md` de la raíz intervienen en ese vault, así que la causa más probable es conducta del modelo al arreglar el hallazgo (editar `AHORA.md` a mano en vez de `tuku entry update`), sin confirmar: falta la traza del ERROR.

Fuera por ahora, sin cambios desde la fase 4: la línea por ámbito en `tuku regenerate` (hoy va solo en el reporte), la capacidad (`estrategia/Capacidad.md`) y la propagación a `org/`.

## Idea del autor: una jerarquía de agentes

Es una idea, no una decisión. En mac-jpgil los janitors (`procesos/scripts/jntr.*.py`) hacen limpiezas deterministas: índices de notas, enlaces rotos, portadas de `org/`, personas. En TUKU la operación podría repartirse en una jerarquía de agentes, cada uno con el modelo que su trabajo pide:

| Nivel | Qué hace | Modelo |
| --- | --- | --- |
| Janitor | `tuku doctor` y sus arreglos, ponerse al día tras el tick | el más barato |
| Reportero | el reporte de cada período (las semanas) | uno más caro |
| Estratega | la estrategia, los reportes trimestrales y anuales | el más capaz |

Encaja con los principios 3 (detrás del agente que conversa se organizan otros agentes y procesos) y 4 (cada nivel libera de carga al siguiente), y con la regla del arnés de los tutoriales: un `AGENTS.md` tiene que funcionar con el modelo mínimo que su nivel declara.

## Idea del autor: tareas del asistente y un cron cada 10 minutos

- **El asistente tiene una lista de cosas por hacer: tareas, no pendientes** (decidido).
- **Cada 10 minutos un cron determinista verifica si hay algún punto abierto.** Si lo hay, se activa el modo agéntico del asistente para ejecutar lo que corresponda.
- **El asistente se repara solo.** Si un script de Python falla, lo resuelve por su cuenta, y si hay un bug, un error o un problema de lógica, corrige él mismo la definición de su tarea.

### Propuesta del agente

- **Tareas, no pendientes.** Un pendiente es un compromiso del autor: lo dicta y lo cierra una persona. Una tarea es trabajo del asistente y pide campos que un pendiente no tiene: estado (abierta, en curso, bloqueada, hecha), intentos, próximo intento, nivel (janitor, reportero, estratega) y un enlace a su definición. Viven en `asistente/TAREAS.md`, una tabla con la forma de `PENDIENTES.md` para reusar el código.
- **Un solo cron, de dos tiempos.** Cada 10 minutos corre el tick (`tuku assistant day`), que es idempotente y solo trabaja la primera vez del día, así que el de las 6:00 no hace falta aparte. Después lee `TAREAS.md`, y solo si hay una tarea abierta y vencida lanza el modo agéntico con el modelo de su nivel. Sin tareas, no gasta tokens.
- **Un candado.** Un archivo en `asistente/` dice qué corrida está en curso y desde cuándo; el cron siguiente no lanza otra. Un candado de una corrida que murió se ignora pasado un tiempo máximo.
- **Escribe solo con comandos `tuku`**, nunca reescribiendo un archivo entero. `AGENT-log.md` de mac-jpgil registra, del 14 al 16 de agosto de 2026, ocho veces en que el cron de SERENDIPIA reescribió el archivo y borró ramas.
- **No escribe mientras el autor escribe.** Si un archivo del vault cambió en los últimos minutos (por su fecha de modificación), la tarea espera al ciclo siguiente.
- **Revertir sin git.** Cada comando ya calcula el texto nuevo por ruta antes de escribir (el `Change` de [`plan.py`](../../src/tuku/plan.py)). El asistente anota en `asistente/BITACORA.md` qué archivos tocó en cada corrida y guarda el texto anterior en `asistente/respaldos/`, con poda por antigüedad. Revertir es devolver ese texto, también a mano.
- **Qué puede corregir.** La definición de sus tareas en `asistente/` y los scripts del vault (como `pendientes.py` de reembolsos médicos). Cada corrección deja la versión anterior y el motivo en la `Historia` de la tarea, y una línea en `BITACORA.md`. No toca el código de `tuku`, que está instalado como paquete (un bug ahí se reporta), ni las reglas y el contenido del autor (principio 3).
- **Un tope.** Tras 3 intentos fallidos la tarea queda bloqueada y va a `BITACORA.md` como `- [ ]` para el autor. Sin tope, una corrección equivocada se repite cada 10 minutos.
- **Falta resolver:** correr un agente sin interfaz necesita credenciales y permisos acotados al vault, y en Mac sobrevivir al reposo del laptop. Es el problema de instalación del hito 1 con un agente adentro.

## Abierto

Lo que este diseño no decide todavía está en la [lista única](README.md#decisiones-abiertas), bajo «El asistente».
