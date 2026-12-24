# TUKU: glosario

> Vocabulario de TUKU, una línea por término. Sirve para orientarse, no para decidir: la definición completa de cada cosa vive en [`../spec/`](../spec/README.md), y el porqué en [`principios.md`](principios.md).

## Lo básico

| Término | Qué es |
|---|---|
| **Vault** | El repositorio completo del autor: bitácoras, pendientes, notas, ámbitos y sus reglas. Es todo el directorio, no un archivo. |
| **TUKU** | El software que mantiene ese vault: las reglas, los comandos y el agente. No es el vault. |
| **MaC** | *Management as Code*, la metodología de PEWMA.AI de la que TUKU es la variante personal. |
| **Estado cero** | El vault recién instalado, antes de la primera palabra: infraestructura vacía y un `AHORA.md` con un solo registro, «Instalé Tuku». |
| **Primitiva** | Cada uno de los tipos de cosa que el sistema guarda: bitácora, pendientes, notas, ámbitos y cadencias. La ventana de `AHORA.md` no es una: es una vista que se compone sobre ellas. |

## Los archivos

| Archivo o carpeta | Qué guarda |
|---|---|
| `AHORA.md` | Lo reciente, y la única bitácora que el autor edita a mano: arriba, los pendientes de los próximos días; debajo, los registros de cada día, del más nuevo al más viejo. Un día aparece solo cuando tiene registros. |
| `bitacoras/` | El histórico, una bitácora por año (`2026.md`) con `## Mes` y `### AAAA-MM-DD`. Es una copia de `AHORA.md` que escribe solo `tuku`: queda sellada y de solo lectura. |
| `PENDIENTES.md` | Todos los compromisos abiertos. Fuente de verdad, nunca derivado. |
| `ambitos/` | El árbol de frentes de actividad de la vida del autor. |
| `notas/` | El zettelkasten: notas libres y notas tipadas. |
| `tuku/` | Lo de TUKU dentro del vault: el equipo de agentes, el código (`src/`), su documentación y sus tests. |
| `tuku/agents/` | Lo del equipo de agentes: las tareas, la bitácora, la pizarra, lo aprendido y una carpeta por agente con su `AGENTS.md` y su bitácora. |
| `reportes/` | Los reportes del asistente, uno por período, mes, trimestre o año (`2026-10-10_2026-10-22_vacaciones.md`, `2026-T4.md`). |
| `ambitos/ARCHIVADOS/` | Las ramas de ámbitos cerradas, con sus enlaces todavía resolviendo. |
| `AGENTS.md` | Reglas que aplican a un directorio y a todo lo que cuelga de él. Uno por carpeta. |
| `CADENCIAS.md` | Las cadencias de un directorio. Existe donde se declaró la primera. |
| `RESUMEN-AMBITOS.md` | Derivado: el estado, el foco y los pendientes de cada ámbito, en `ambitos/`. |
| `index.md` y `log.md` | El índice del vault (OKF 0.3), que dice qué hay antes de abrir nada, y su registro de inicialización. |
| `LIBRO-DE-ESTILO.md` | El libro autocontenido del vault: quién es el autor, su capacidad y restricciones, cómo se ve cada cosa con ejemplos, y al final los `Valores` que usan `tuku` y el agente, en YAML. El formato lo pone `tuku`, y `tuku doctor` señala lo que no calza. Un capítulo con `#todo:` bajo el título espera la entrevista. No confundir con el vault, que es el repositorio entero. |
| **Valores** | El bloque YAML al final del libro: ámbito por defecto, días que lee `tuku context`, ventana y archivado de `AHORA.md`, horizontes, cuándo sugerir un ámbito, hora de inicio del día, períodos y reportes. Lo que falta toma el valor de fábrica. |

**MAYÚSCULAS es de TUKU, minúsculas es del autor.** Se distingue de un vistazo sin abrir nada.

## Lo que se escribe

| Término | Qué es |
|---|---|
| **Registro** | Una línea de bitácora: `- [ámbito](ruta): (HH:MM) cuerpo`, un hecho con su ámbito, su hora si la tiene y una clasificación al inicio del cuerpo si corresponde. |
| **Hecho** | La unidad del registro. Una sola frase dictada puede contener varios y produce varios registros. |
| **Ontología cerrada** | Las marcas de TUKU que disparan consecuencias deterministas: `**Pendiente:**` y `**cadencia**`. El autor no las puede extender. |
| **Ontología abierta** | Las clasificaciones del libro de estilo (`**Señal:**`, `**Decisión:**`). Sirven para leer y filtrar, ningún comando actúa sobre ellas. Crece con el uso, agregándolas al libro. |
| **Clasificación** | El tipo abierto de un registro, en negrita y con dos puntos al inicio del cuerpo. Las válidas son las que muestra el libro de estilo. |
| **Señal** | Un hecho que importa más allá de hoy y pide una acción. El agente propone una al registrarla. |
| **Consecuencia** | Lo que se aplica *después* de escribir el registro, releyendo el texto: abrir un pendiente, enlazar, dar de alta una cadencia, proponer. |
| **Propuesta** | Lo que el sistema sugiere y no ejecuta. Espera aprobación del autor y, si se rechaza, no deja rastro. |

## Pendientes y tiempo

| Término | Qué es |
|---|---|
| **Pendiente** | Un compromiso abierto, con su texto en infinitivo. Nace en un registro `**Pendiente:** texto` con su fila en `PENDIENTES.md`, y se cierra con `**Pendiente:** ~~texto~~ explicación`. |
| **Horizonte** | El escalón de un pendiente, en la columna `Horizonte` de `PENDIENTES.md`: los de la escalera (`esta semana`, `próxima semana`, `fin de mes` por defecto) y `con fecha`, que pone el sistema cuando el pendiente tiene día. Un pendiente está bajo exactamente uno. |
| **Escalera de horizontes** | El recorrido de un pendiente al concretarse: esta semana, próxima semana o fin de mes, con fecha, cerrado. |
| **Atrasado** | Un pendiente cuya fecha o cuyo horizonte ya pasó. Se calcula desde su fila: en `PENDIENTES.md` no se mueve nada. |
| **Callout** | El bloque `> [!todo]` que agrupa pendientes: los de los próximos días arriba de `AHORA.md`, y los de cada ámbito en `ambitos/RESUMEN-AMBITOS.md`. |
| **Transclusión** | Mostrar un texto en otro archivo sin copiarlo, con `![[archivo#^ancla]]`. Se usa cuando el origen ya agrupa contiguo lo que el destino muestra. Es una de las tres extensiones de Obsidian que TUKU admite ([`../devel/VAULT/spec-anterior/markdown.md`](../../tuku-pre-jpg/devel/VAULT/spec-anterior/markdown.md)) y el único wikilink que escribe: se reconoce por el `!` inicial, y los demás enlaces son links Markdown. |
| **Propagación** | Escribir una copia derivada donde hace falta, cuando el origen no agrupa contiguo lo que el destino muestra. Un comando la produce y la regenera; si discrepa de la fuente, la que está mal es la copia. |
| **Ventana** | Los días que `AHORA.md` muestra: `archive_weeks` semanas completas desde el lunes hacia atrás y, hacia adelante, los `window_days` días de pendientes. Lo anterior sale de `AHORA.md` y ya está copiado en `bitacoras/AAAA.md`. |
| **Cadencia** | Una regla que emite un pendiente con fecha cada cierto tiempo. Vive en el `CADENCIAS.md` del ámbito al que pertenece. |
| **Hora vaga** | La hora de un registro que no tiene instante: `madrugada`, `mañana`, `mediodía`, `tarde` o `noche`. Vale como hora y se ordena entre las demás. |
| **Período** | El tipo de tiempo que vive el autor (`semana laboral`, `fin de semana`, `vacaciones`). Los declaran los `Valores`, y el asistente lo marca en `AHORA.md`. |
| **Capacidad y restricciones** | El capítulo del libro que dice qué puede hacer el autor y qué le limita (ritmo, horas por período, tiempo fijo, bloques intocables, recursos). Es lo que el agente consulta para planificar; se escribe con una entrevista. |

## El árbol de ámbitos

| Término | Qué es |
|---|---|
| **Ámbito** | Un frente de actividad con identidad propia. Es un directorio **con** página propia. |
| **Categoría** | Un agrupador sin identidad propia. Es un directorio **sin** página propia, y ningún registro apunta a él. |
| **Actividad** | La hoja donde ocurren las cosas. Es un archivo `.md` en minúsculas. |
| **Regla más cercana** | Ante dos reglas aplicables gana la del directorio más profundo, la que está más cerca del hecho. |
| **Archivar** | Cerrar una rama del árbol. Es caro, porque hay que resolver pendientes, cadencias y enlaces viejos, así que el sistema propone y nunca lo hace solo. |

## Notas

| Término | Qué es |
|---|---|
| **Nota libre** | Zettelkasten puro: una idea que vale mientras conserve sentido, sin pertenecer a un momento. |
| **Nota tipada** | Una nota sobre algo recurrente que declara `subtype` en su frontmatter y por eso tiene plantilla y procedimiento. |
| **Destilar** | Barrer el histórico en contexto aislado para escribir una nota tipada a partir de lo ya registrado. |

## Quién ejecuta

| Término | Qué es |
|---|---|
| **`tuku`** | El comando, y la capa determinista del sistema. Es dueño de la forma (dónde va cada cosa, con qué estructura, en qué orden), nunca del juicio. Nada automático toca el vault fuera de una invocación suya. |
| **Comando** | Cada operación determinista de `tuku`, nombrada `tuku <noun> <verb>`, salvo las que actúan sobre el vault entero (`doctor`, `fix`, `regenerate`). Su código vive en el vault, en `tuku/src/`. |
| **Lanzador** | El `tuku` del PATH, en `~/.tuku/bin/`: sube desde la carpeta actual hasta el primer vault y ejecuta el código de ese vault. |
| **Original** | La copia intacta de la versión instalada, en `~/.tuku/originales/`. Contra ella se sabe qué cambió el autor. |
| **Canal** | De dónde se descarga TUKU. `unstable` es el estado actual de la rama `devel`. |
| **Equivalente manual** | Cómo se hace con un editor lo que hace un comando. Lo dice la ayuda del comando, que nombra los archivos que toca y cómo. Un comando cuya ayuda no alcanza para eso es una dependencia disfrazada. |
| **Agente** | El LLM que conversa con el autor: registra lo que pasó, lleva los pendientes, trae lo olvidado y dice cómo va. Propone lo que requiere decisión y no ratifica. |
| **Asistente** | El agente que conversa con el usuario y jefe del equipo de agentes (conserje, contralor, estratega, escriba y cuñado). Sin conversación, atiende las tareas del equipo y deja constancia en `tuku/agents/BITACORA.md`. |
| **Lote** | Los registros de un solo día escritos de una vez con `tuku entry create --table`, una fila por registro (`| hora | ámbito | registro |`), todo o nada. |
| **Entrevista** | Lo que `tuku context` entrega mientras un capítulo del libro tenga `#todo:`: el texto de preguntas que el agente le hace al autor para escribirlo con sus palabras. |
| **Conjunto canónico** | Lo que el autor escribió y nunca se regenera: `AHORA.md`, `PENDIENTES.md`, `ambitos/` y `notas/`. `bitacoras/` es su copia histórica y la escribe solo `tuku`. |
| **Derivado** | Todo lo demás: se puede borrar y regenerar desde el conjunto canónico sin perder nada. |
| **Idempotencia** | Correr una operación dos veces da el mismo resultado. Sin eso, ninguna operación de comando es válida. |
