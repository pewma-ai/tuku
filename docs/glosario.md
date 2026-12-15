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
| `AHORA.md` | Lo reciente: arriba, los pendientes de los próximos días; debajo, los registros de cada día, del más nuevo al más viejo. Un día aparece solo cuando tiene registros. |
| `bitacoras/` | Las semanas archivadas, de lunes a domingo, una bitácora por semana: inmutables y autocontenidas. |
| `PENDIENTES.md` | Todos los compromisos abiertos. Fuente de verdad, nunca derivado. |
| `ambitos/` | El árbol de frentes de actividad de la vida del autor. |
| `notas/` | El zettelkasten: notas libres y notas tipadas. |
| `planes/` | Un plan por semana, escrito antes de empezarla. |
| `reportes/` | Lo generado que el autor lee: resúmenes de la semana, cadencias, pendientes por actividad. |
| `archivado/` | Ramas cerradas, con sus enlaces todavía resolviendo. |
| `AGENTS.md` | Reglas que aplican a un directorio y a todo lo que cuelga de él. Uno por carpeta. |
| `CADENCIAS.md` | Las cadencias de un directorio. Existe donde se declaró la primera. |
| `CAPACIDAD.md` | Lo que cuesta sostener un ámbito. Opcional y deseable: solo donde hay algo que declarar. El bruto, si se declara, va en `ambitos/personal/`. |
| `LIBRO-DE-ESTILO.md` | El libro autocontenido del vault: quién es el autor, cómo se ve cada cosa con ejemplos, y al final los `Valores` que usan `tuku` y el agente, en YAML. El formato lo pone `tuku`, y `tuku doctor` señala lo que no calza. No confundir con el vault, que es el repositorio entero. |
| **Valores** | El bloque YAML al final del libro: ámbito por defecto, días que lee `tuku context`, ventana y archivado de `AHORA.md`, horizontes y cuándo sugerir un ámbito. Lo que falta toma el valor de fábrica. |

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
| **Ventana** | Los días que `AHORA.md` muestra: `archive_weeks` semanas completas desde el lunes hacia atrás y, hacia adelante, los `window_days` días de pendientes. Lo anterior sale de `AHORA.md`, pero ya está copiado en `bitacoras/AAAA.md`, la bitácora de su año. |
| **Cadencia** | Una regla que emite un pendiente con fecha cada cierto tiempo. Vive en el `CADENCIAS.md` del ámbito al que pertenece. |
| **Bruto** | Lo que rinde un día del autor antes de restar nada. Se declara una sola vez, en `ambitos/personal/CAPACIDAD.md`. |
| **Costo fijo** | Lo que un ámbito consume del tiempo antes de que se planifique nada: un turno, un traslado, un rol operativo. Se resta del bruto, y varios se acumulan. |
| **Capacidad** | Lo que queda del bruto después de restar los costos fijos. Es contra eso que se planifica, no contra el bruto. |
| **Vocabulario de magnitud** | Las cuatro etiquetas cerradas con que se declara cuánto consume un bruto o un costo fijo: `el día entero`, `casi todo el día`, `media jornada`, `un rato`. Nunca horas: pedir un número es la fricción que este vocabulario evita. |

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
| **Comando** | Cada operación determinista de `tuku`, nombrada `tuku <noun> <verb>`, salvo las que actúan sobre el vault entero (`init`, `doctor`, `fix`, `regenerate`). Su código vive fuera del vault, en el paquete que se instala con `uv` o `pipx`. |
| **Equivalente manual** | Cómo se hace con un editor lo que hace un comando. Lo dice la ayuda del comando, que nombra los archivos que toca y cómo. Un comando cuya ayuda no alcanza para eso es una dependencia disfrazada. |
| **Agente** | El LLM que conversa con el autor: registra lo que pasó, lleva los pendientes, trae lo olvidado y dice cómo va. Propone lo que requiere decisión y no ratifica. |
| **Conjunto canónico** | Lo que el autor escribió y nunca se regenera: `AHORA.md`, `bitacoras/`, `PENDIENTES.md`, `ambitos/`, `notas/`. |
| **Derivado** | Todo lo demás: se puede borrar y regenerar desde el conjunto canónico sin perder nada. |
| **Idempotencia** | Correr una operación dos veces da el mismo resultado. Sin eso, ninguna operación de comando es válida. |
