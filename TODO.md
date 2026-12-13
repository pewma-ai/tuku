# TODO de TUKU

Lo que hay que hacer y no bloquea a nadie. Desde el 2026-12-13 TUKU se construye desde el uso ([tuku-jpgil.md](devel/borradores/tuku-jpgil.md)): un ítem sale de aquí cuando el uso lo pide y se hace, o cuando deja de importar. Lo que el diseño todavía no decide está en la [lista única](devel/borradores/README.md#decisiones-abiertas). El TODO anterior, con su historia, está en `../tuku-pre-jpg/TODO.md`.

## Instalación y entorno

- **Mac, Windows y Linux.** `uv tool install` y [`tuku init`](src/tuku/init.py) dejan el vault escrito en los tres, pero no configuran al agente que lo va a leer. Claude Code hardcodea `CLAUDE.md` y necesita un hook `SessionStart` que inyecte el `AGENTS.md` del vault, Codex lee `AGENTS.md` de forma nativa y Gemini usa `GEMINI.md`. Falta elegir la forma (`tuku init --agente claude`, un comando propio, o instrucciones documentadas) con su equivalente "A mano" (principio 1).

## Tutoriales

- **Tutoriales realistas desde el [corpus](corpus/README.md)**, además del simple de hoy. Cada uno lleva la idea de un epic: qué se promete, a quién y desde qué estado del vault.
- **Podar el arnés.** [`tests/tutorial/scripts/`](tests/tutorial/scripts/README.md) todavía trae el corredor de escenarios Gherkin (`gherkin.py`, y el modo de `tui.py` que recibe un id como `004-03`), que se quedó sin escenarios. Se poda o se reusa cuando se rehagan los tests de tutorial.

## CLI

- **Postergar un pendiente.** `tuku todo` solo tiene `open`, `close` y `lint`. Propuesta: `tuku todo update "Llamar a Fabina" --horizon "próxima semana"`, que también corrige `Vence` (`--due`); hoy `entry update` cambia el texto y deja la fecha.
- **Defecto: el horizonte se selecciona por texto.** [`regenerate.py`](src/tuku/regenerate.py) busca los pendientes del primer escalón por el literal `esta semana` (`todo_core.ESTA_SEMANA`), y `todo open` lo usa por defecto. Quien renombre el primer horizonte deja la ventana vacía sin aviso. Debe seleccionar por posición.
- **`tuku regenerate libro` con un LLM.** Hoy reemplaza `LIBRO-DE-ESTILO.md` del vault por el del template y pisa lo que el vault ya decidió (probado sobre una copia de `tuku-pyme`). Debe fusionar con un modelo: parte del libro que ya existe, incorpora lo del template que le falta (capítulos, tipos del capítulo Formato OKF) y conserva lo propio del vault, en lugar de sobrescribirlo. Mientras no exista, no correrlo en `tuku-pyme`, y `tuku doctor` no debería pedirle al vault los tipos del libro del template. Pide el modelo con el mismo mecanismo que use el resto de los comandos agénticos, y su equivalente "A mano" (principio 1): el diff que el autor revisa antes de aceptar.
- **`tuku doctor` arregla con un LLM.** Doctor señala los problemas y su salida es el input de un modelo que los arregla. Ese modelo parte sin contexto: lee solo el libro de estilo del vault y la salida de doctor. Así, cada hallazgo debe bastarse solo (archivo, línea, qué está mal, cómo queda bien), y el libro debe alcanzar para entenderlo.
- **Lo que el libro ya no explica lo dice `tuku`.** El libro de `tuku-pyme` quedó en lo mínimo: qué es cada cosa y qué comando la escribe. El resto vive en el `-h` de cada comando y lo verifica `tuku doctor`: el formato exacto de la línea y de la tabla (`| Horizonte | Vence | Creado | Ámbito | Detalle |`, `Creado` nunca futuro), el orden de los días y de los registros, que abrir y cerrar el mismo día deja solo el cierre, los plazos de cada horizonte y cuándo un pendiente está atrasado, las dos vistas derivadas, las secciones de la página del ámbito y el primer registro de `tuku init`.
- **`tuku context cadence`:** las cadencias de todos los `CADENCIAS.md` del árbol en un solo texto, cada una con su archivo de origen ([cadencias.md](devel/borradores/cadencias.md)).
- **`doctor` y los `.user.md`:** revisar el frontmatter (`editable`, `modified_time`, `rules`), avisar si `modified_time` es `null` y el archivo difiere del template, y avisar si `autor.user.md` sigue con `PEDIR AL AUTOR!`.
- **Transclusiones fuera de `reglas/`:** falta un test del caso `ambitos/personal/CAPACIDAD.md` en `doctor style` y `context style`.

## Pendientes y `AHORA.md`

- **Pendientes que no son una ventana de días.** «Cuando esté en Santiago» es una condición, «el fin de semana» es una fecha y «próximo turno en el cerro» depende del ritmo del autor. Propuesta: `tuku` entiende solo fechas; el agente traduce el ritmo a un `--due` con lo que dice `CAPACIDAD.md`, y una condición es un horizonte propio que no vence nunca.
- **`Creado` y las postergaciones:** si `esta semana` son 7 días desde `Creado` o hasta el domingo, y si postergar reinicia la cuenta (quizá la columna deba llamarse `Desde`).
- **El comienzo de la semana:** lunes fijo o configurable.
- **Sacar el foco de `AHORA.md`.** El foco es el plan del ciclo siguiente y va con el reporte (hito 2, [roadmap](devel/roadmap.md)). Hoy está en el template, en `ahora.py` y `regenerate.py`, en el libro de estilo y en el capítulo 9 del tutorial. En el hito 1, `AHORA.md` arriba no lleva nada el primer día y solo la ventana de pendientes, declarada derivada, cuando los hay.
- **Un comando que liste lo que el agente revisa al iniciar.** Los nombres que se repiten en 2 registros dentro de 7 días, con su ámbito actual, y lo registrado desde la última sesión (con un cursor, como el `updated` del [roadmap](devel/roadmap.md)). Contar es mecánico: con un modelo barato (agy) el agente no vio la repetición de «stock» que un modelo caro sí vio. El agente solo propone sobre esa lista.
- **`tuku` lee `TUKU_NOW`.** Hoy solo lo respeta el shim de los tests (`tests/tutorial/scripts/agente.py`); el CLI instalado usa el reloj. En un vault de simulación el hoy simulado se pasa con `--at` a mano. Que `cli.main` lo lea evitaría eso.
- **`tuku init` escribe el primer registro** del vault en `AHORA.md`, en `personal`: «Instalé Tuku», con la hora del reloj ([libro de `tuku-pyme`](../tuku-pyme/LIBRO-DE-ESTILO.md)).
- **`tuku init` y lo que empieza con `_`.** `init --force` borra todo el destino y sin `--force` se niega si hay algo, así que no puede rehacer un vault de simulación que conserva `_notas_devel/` ([regla en DEVEL](DEVEL.md)). Propuesta: ignorar las entradas con `_`.
- **Umbral de repetición para sugerir un ámbito.** Configurable en `reglas/config.tuku.md`, por defecto 2 menciones en registros distintos dentro de una ventana de 7 días, también configurable. Faltan los nombres de los campos.
- **El texto del ámbito `personal` dice «todo lo que no es trabajo».** Para Andrea, que mezcla casa y negocio, es falso. Propuesta: «lo que todavía no tiene frente propio», y una alarma que salte por un nombre propio ajeno o por un nombre que se repite.
- **`AHORA.md` canónico con copias derivadas.** El glosario dice las dos cosas. Decidir si la ventana vive en una región marcada o en un archivo aparte.

## Agente

- **Menciones sin enlace.** Si el agente olvida enlazar una nota que `tuku context note` le ofreció, nada lo avisa. Falta decidir si `tuku doctor` lo pregunta sin fallar.
- **`updated` de las notas editadas a mano.** Solo lo mueven los comandos que reescriben la nota, así que una nota editada en Obsidian sale tarde en `tuku context note`.
- **La skill en `reglas/skills/`** depende de que `AGENTS.md` la nombre. Si algún arnés no la carga, se vuelve a un `AGENTS.md` plano.

## Reglas del vault

- **El mínimo viable es Deepseek v4.1 Flash.** Es el suelo contra el que se valida el `AGENTS.md` del vault. Una regla que solo obedece un modelo caro se aprovecha de que el modelo adivina, así que ante un fallo con el mínimo la primera hipótesis es que la regla está mal escrita.
