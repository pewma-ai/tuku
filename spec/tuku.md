# spec · tuku

> [!warning] Referencia débil desde el 2026-12-13
> TUKU se construye desde el uso, y esta spec se reescribe en retrospectiva a partir de lo que funcione. Mientras tanto recuerda lo que se pensó: `tuku … -h` y el libro de estilo mandan sobre ella.

> La única spec del repositorio: la superficie del comando `tuku` y lo que garantiza. Es un mapa de alto nivel. El detalle de cada opción vive en `tuku … -h`, que dice qué archivos toca y cómo.

## Quién manda

1. **El [libro de estilo](../template/vanilla/LIBRO-DE-ESTILO.md) manda sobre todo.** Dice qué se escribe y cómo, y cualquier cosa debe ser compatible con él: un comando `tuku`, una persona o un agente. Si un comando lo contradice, el defecto está en el comando.
2. **Este archivo manda sobre el código de los comandos.** Si discrepan, el defecto está en el código, salvo que este archivo contradiga al libro.
3. **`tuku … -h` es el detalle**, y los unit tests son el comportamiento verificado. [`test_superficie.py`](../tests/unitarios/test_superficie.py) compara el mapa de abajo con el árbol de argparse.

Esta spec cambia cuando el uso la contradice: el experimento manda sobre ella, no al revés.

## Qué hace el comando y qué no

`tuku` es la capa determinista. Es dueño de la **forma**: dónde va cada cosa, en qué orden y qué invariantes no se rompen. El **juicio** es de quien invoca: qué se registra, con qué palabras y a qué ámbito pertenece. Un autor disciplinado hace lo mismo a mano con un editor: el comando le ahorra el esfuerzo y no habilita nada imposible sin él (principio 1).

- **Ningún comando infiere un campo que quien invoca no dio**, salvo los valores por defecto que declara el libro: hoy, ahora, y el primer horizonte.
- **Ante la duda informa y no escribe.** Un comando que no puede determinar algo no lo adivina ni escribe a medias.
- **Todo mutador es idempotente.** Repetirlo completa lo que falta y no duplica nada. Por eso el comando que repara un defecto es el comando original.
- **Verificar no repara.** `doctor` nombra el defecto y la corrección y no modifica archivos; `fix` aplica lo determinista y devuelve como decisiones lo que requiere juicio.
- **Lo que deriva solo no cuenta como edición.** Las vistas de `AHORA.md`, las páginas de ámbito, `RESUMEN-AMBITOS.md`, el índice, las bitácoras y el traspaso de días fuera de la ventana conservan la fecha de modificación del archivo (`os.utime`, igual en macOS, Linux y Windows); la fecha de creación y la de cambio del inodo no se pueden fijar. La fecha cambia solo cuando el autor, o un comando que él invoca por su contenido (`entry create`, `todo open`), edita.
- **Fuera de un vault no opera.** Sin ninguno de los archivos requeridos, rechaza con código 1 y no lee ni escribe. `tuku init` rechaza además el home del usuario y todo directorio que lo contenga, aun con `--force`.
- **Escribe con el vault abierto en otro editor.** Cada archivo se reemplaza de una vez y solo si no cambió desde que se leyó; si cambió, reintenta y, si sigue chocando, dice qué quedó escrito y que repetir el comando completa el resto.

## Gramática

`tuku SUSTANTIVO VERBO [POSICIONAL] [--opción]`, y cada pieza significa lo mismo en todos los comandos.

- **Sustantivos:** `entry`, `todo`, `scope` y `note` son las cosas del vault. `process` y `context` llevan un `TEMA`. `init`, `doctor`, `regenerate` y `fix` actúan sobre el vault entero.
- **Verbos:** `create` nace, `open` y `close` abren y cierran lo que tiene ciclo de vida, `update` cambia atributos, `move` cambia de dónde cuelga, `rename` cambia la identidad y con ella cada link, `archive` saca de circulación sin borrar.
- **Opciones:** un parámetro tiene un solo significado en todo el CLI, y un comando nuevo usa el que ya existe antes de inventar otro. `--at` es cuándo ocurrió, `--scope` y `--parent` dicen dónde va, `--body` es el contenido, `--match` ubica un registro, `--since` dice desde cuándo leer, `--no-X` omite un efecto colateral. Solo `-h` y `-v` tienen forma corta.
- **`TEMA`** es el nombre de la cosa y significa lo mismo en `doctor`, `fix`, `regenerate` y `context`. Uno desconocido es un error de uso.

## Salida y códigos

Un solo mensaje en prosa, para persona y para agente. Sin `--json`: los códigos de salida son el canal para máquinas.

| Código | Significa | Qué hacer |
| --- | --- | --- |
| 0 | Éxito | Seguir |
| 1 | Rechazo: el comando entendió y se negó por el estado del vault | Corregir el estado, o pasar la opción que la salida indica |
| 2 | Error de uso: la invocación está mal formada | Corregir la invocación |
| 3 | Entorno: la instalación de TUKU no está donde debería | No reintentar; se arregla la instalación |

El 2 está reservado a argparse y ningún comando lo devuelve por otra causa. Un código nuevo entra en esta tabla antes que en el código, y vive en `tuku/cli/` como constante con nombre.

**Toda salida de error nombra el defecto y la corrección.** Un aviso no es un error: el comando procede, sale con 0 y escribe en `stderr` una línea `tuku <comando>: warning: …`.

## Cómo se lee el mapa

Un bloque por sustantivo, con la firma en lo alto: los comandos y sus argumentos principales, sin cada opción. `# pendiente` marca un comando especificado y sin implementar. El diagrama dice qué archivos lee y escribe cada sustantivo: la línea continua escribe y la punteada lee.

```mermaid
%%{init: {'flowchart': {'useMaxWidth': true}, 'theme': 'neutral', 'themeVariables': {'fontSize': '12px'}}}%%
flowchart LR
    subgraph CMD["Comandos"]
        direction TB
        INIT["init"]
        ENTRY["entry"]
        TODO["todo"]
        SCOPE["scope"]
        NOTE["note"]
        PROC["process"]
        CTX["context"]
        MANT["doctor · fix · regenerate"]
    end
    subgraph VAULT["Vault"]
        direction TB
        AH["AHORA.md y bitacoras/"]
        PE["PENDIENTES.md"]
        AM["ambitos/"]
        NO["notas/"]
        LI["LIBRO-DE-ESTILO.md"]
        DER["Lo derivado"]
    end

    INIT -->|"siembra el vault"| LI
    ENTRY -->|"escribe registros"| AH
    TODO -->|"abre y cierra"| PE
    TODO -->|"deja constancia"| AH
    SCOPE -->|"crea y reorganiza"| AM
    NOTE -->|"escribe"| NO
    PROC -.->|"lista procesos/"| VAULT
    CTX -.->|"lee, sin escribir"| VAULT
    MANT -.->|"doctor revisa"| VAULT
    MANT -->|"regenerate rehace"| DER

    classDef escribe fill:#dcfce7,color:#166534,stroke:#86efac
    classDef lee fill:#fce7f3,color:#831843,stroke:#f9a8d4
    classDef archivo fill:#f1f5f9,color:#334155,stroke:#cbd5e1
    classDef derivado fill:#fef3c7,color:#92400e,stroke:#fcd34d
    class INIT,ENTRY,TODO,SCOPE,NOTE escribe
    class CTX,PROC lee
    class MANT escribe
    class AH,PE,AM,NO,LI archivo
    class DER derivado
```

## Sembrar

```text
tuku init DIR [--variant] [--force]
```

Copia el template al directorio sin tocar la red y siembra `AHORA.md` con el foco, sin días. Rechaza un destino con contenido salvo `--force`.

## entry

```text
tuku entry create (--body | --table [ARCHIVO]) [--scope] [--at] [--period]
tuku entry update [CUÁNDO] --match TEXTO --body
tuku entry move [CUÁNDO] --match TEXTO --scope
tuku entry merge [CUÁNDO] --match TEXTO… --body
```

Escribe y corrige registros de la bitácora, en orden de hora. `--match` ubica el último registro que calza, y `CUÁNDO` busca en una bitácora. `merge` combina varios registros en uno: cada `--match` calza con un solo registro, los registros son del mismo día y del mismo ámbito, y ninguno es un pendiente abierto (uno cerrado sí). La hora del registro nuevo es el rango `HH:MM-HH:MM` entre la más temprana y la más tardía de los combinados, y queda donde estaba el más temprano; el cuerpo lo escribe quien invoca. `create --table` escribe de una vez las filas de una tabla `| hora | ámbito | registro |` de un solo día (`--at` lleva solo el día): todo o nada, con la hora y el ámbito de cada fila opcionales, el ámbito reconocido por su nombre y, si no existe, un rechazo que manda preguntar al autor a cuál corresponde; la fila sin hora queda junto a la anterior, y dos lotes del mismo día se intercalan por hora. La hora de un registro puede ser vaga (`mañana`, `tarde`, `noche`, `madrugada`, `mediodía`): vale como hora y se ordena entre las demás. `--period` marca el día en la bitácora anual con su período, `### 2026-12-15 (semana laboral)`; debe ser uno de `periods` del libro, y sin `--period` el día de hoy toma el `period` de `AHORA.md`. Un día futuro se rechaza. **El histórico:** `AHORA.md` es del autor y se edita libremente; cada comando que escribe copia entero a `bitacoras/AAAA.md`, una bitácora por año con `## Mes`, `### AAAA-MM-DD` y debajo los registros como en `AHORA.md`, el día que cambió, y avisa lo que esa copia quita o reescribe respecto de lo que había. Un día sale de `AHORA.md` solo al salir de la ventana de `archive_weeks` semanas, y ya está en la bitácora. Un registro con `--at` anterior a la ventana va directo a su año. Las bitácoras son de `tuku`: quedan de solo lectura y con un sello de su texto (`x-tuku-checksum`), y `doctor archive` marca como error la que ya no coincide con él. Qué es un registro y cómo se escribe está en el capítulo Registro del libro.

## todo

```text
tuku todo open --body [--scope] [--at] [--due | --horizon]
tuku todo close TEXTO [--scope] [--at]
tuku todo update TEXTO [--due | --horizon] [--scope]
```

Abre y cierra pendientes: el registro en la bitácora y la fila en `PENDIENTES.md`, sincronizados. `todo update` posterga un pendiente y corrige su `Vence`. Capítulo Pendiente.

## scope

```text
tuku scope create NOMBRE [--parent] [--keyword…] [--since]
tuku scope update NOMBRE [--keyword…]
tuku scope move NOMBRE [--parent]
tuku scope rename NOMBRE NUEVO
tuku scope archive NOMBRE [--batch]
```

Crea y reorganiza el árbol de `ambitos/`. `move`, `rename` y `archive` recalculan los links de todo el vault, también los de las bitácoras. Capítulo Ámbito. La página de cada ámbito la rehace `tuku` en dos secciones: `## Esta semana`, con los días que `AHORA.md` aún tiene, y `## Actividad reciente`, con los registros del ámbito de los últimos `scope_days` días (30 por defecto) tomados de `bitacoras/`, sin repetir los días de `AHORA.md`. Lo anterior lo resume el agente, un resumen por mes cerrado, en secciones propias de la página que `tuku` no reescribe.

## note

```text
tuku note create TÍTULO (--body | --body-file) [--scope [--why]] [--alias…]
tuku note rename TÍTULO NUEVO
tuku note archive NOTA [--superseded-by] [--batch]
```

Escribe la nota en `notas/` y deja su constancia en la bitácora. `rename` y `archive` recalculan los links de todo el vault. Capítulo Nota.

## process

```text
tuku process
```

Una rutina con nombre. Sin nombre lista las que el autor escribe en `procesos/` y las que `tuku` traiga como comando, hoy ninguna. Solo lee.

## context

```text
tuku context [TEMA] [--since] [--day] [--late] [--chapter]
```

Lo que el agente necesita para decidir, sin abrir archivos. Solo lee. **Sin tema, si el libro de estilo tiene capítulos con `#todo:` bajo el título, no trae el contexto sino la entrevista de instalación**: un texto con el capítulo completo de cada `#todo:` (las instrucciones y las preguntas son del template, no del código) que le pide al agente entrevistar al usuario, una pregunta por vez y con sus métodos nativos, escribir cada capítulo con sus palabras, borrar el `#todo:`, correr `tuku doctor stylebook` y volver a leer `tuku context`. Así el `AGENTS.md` del vault no cambia: la entrevista llega por el comando. Sin esos `#todo:`, sin tema trae los capítulos `El autor` y `Capacidad y restricciones` del libro y la línea `Período en curso` si `AHORA.md` tiene `period`, los registros desde `context_since_days`, los ámbitos (bajo el título «Otros ámbitos» y sin los que ya aparecen en los registros, que dicen más que sus keywords) y al final la línea `INSTRUCCIÓN AL AGENTE: si la sesión sigue activa pasadas las HH:mm, vuelve a ejecutar tuku context antes de responder`, con la hora de ahora más una. `context style` devuelve el libro tal cual, entero o un capítulo. `context cadence` y `context learned` solo entran si se piden: las cadencias vivas con su origen, y las inferencias de `agentes/APRENDIDO.md` con su estado y su evidencia.

## assistant

```text
tuku agents day
tuku agents report [--level] [--for] [--from] [--to] [--period]
tuku agents plan [--period]
tuku agents learn --body TEXTO --evidence [--topic]
tuku agents learn list [--status]
tuku agents learn mark TEXTO --status
tuku agents log --body TEXTO [--ask]
tuku agents task open --body TEXTO [--due] [--level] [--period]
tuku agents task close TEXTO [--reason]
tuku agents task update TEXTO [--status] [--attempts] [--due]
tuku agents task list
tuku agents task next
tuku agents cadences
tuku agents link ARCHIVO DESTINO --to|--broken
tuku agents stylebook set-periods VALOR…
```

La operación del equipo de agentes: cada pieza es un comando que un agente corre solo y que también se corre a mano ([borrador](../devel/borradores/agentes.md)). La nombran los `AGENTS.md` de `agentes/`. Una tarea lleva en la columna `Agente` quién la hace: `asistente`, `conserje`, `contralor`, `estratega`, `escriba` o `cuñado`.

- `day` es el tick: sin LLM y sin git, procesa el día de hoy. Antes de `day_starts` (de los Valores del libro, 06:00 por defecto) el día no empieza y no escribe. Archiva, emite las cadencias, rehace las vistas, anota en `agentes/BITACORA.md` lo que abrió o dejó esperando y mueve el cursor `**Último día procesado:**`. Si el cursor está a dos o más días (TUKU durmió) no emite lo atrasado: procesa solo hoy, anota los días que no corrieron y abre la tarea `preguntar cuánto ponerse al día`. Correrlo otra vez el mismo día no cambia nada.
- `day` también aplica el período. Una tarea de período termina su detalle en `(período: VALOR)` y vence el día en que ese período empieza; el tick toma la última que vence hoy o antes, escribe `period: VALOR` en el frontmatter de `AHORA.md` (el archivado lo conserva), anota `período: VALOR desde AAAA-MM-DD` en la bitácora y la cierra. Al cambiar de período abre además los pendientes de las cadencias de evento (`Cuándo: al entrar en VALOR` o `al entrar en VALOR, el jueves del período`), con `--due` el día en que el período empieza o el primer día de la semana pedido desde ese día. Sin tarea de período para hoy, si `AHORA.md` ya tiene `period`, lo conserva y abre `decidir el período de hoy`, salvo que haya una tarea de período futura. El vocabulario es `periods` en los Valores del libro; `tuku doctor period` avisa si el `period` de `AHORA.md` no está en él.
- `report` escribe el esqueleto del reporte de un período, sin LLM y sin git, en `reportes/AAAA-MM-DD-<período>.md` (la fecha es el día en que el período empezó) con `type: Report`, `description`, `period`, `from` y `to`. Sin opciones reporta el último período cerrado de `agentes/BITACORA.md`, donde `day` anota `período: X desde FECHA`; con `--from` y `--to`, ese rango (`--to` es hoy si falta), y `--period` elige el período. Los capítulos son `TL;DR`, `Plan`, `Intenciones`, `Desglose por ámbito`, `Emergentes` y `Wins y Señales`. `Desglose por ámbito` se llena solo: por ámbito, los registros del rango con sus enlaces, las señales, los pendientes cerrados (los wins), los abiertos y los atrasados. `Wins y Señales` lleva una línea por ámbito con actividad. `TL;DR`, `Intenciones` y `Emergentes` quedan como `Por redactar.` para el agente. Es idempotente: solo rehace los dos capítulos derivados y deja lo redactado. Abre una vez el pendiente `revisar el reporte del período X (desde AAAA-MM-DD)` en el ámbito por defecto (los cierres van al revés: primero el reporte). Rechaza, con la corrección, si el vault no tiene `period` ni rango.
- `plan` escribe el capítulo `Plan` del período que empieza, en el mismo archivo que después recibe el reporte: los pendientes abiertos con fecha dentro del período, las cadencias que emiten en él y lo atrasado del anterior; la intención, lo que no entra y las señales a vigilar quedan como `Por redactar.`. Sin `--period` planea el que está en curso. Un capítulo `Plan` que ya existe no se toca. Abre una vez el pendiente `revisar el plan del período X (desde AAAA-MM-DD)`.
- `day` abre además, si `reports` de los Valores incluye `período`, las tareas `redactar el reporte del período X terminado` (si había período anterior) y `redactar el plan del período Y`, del contralor y del estratega, y vencen hoy, al aplicar un cambio de período, y las anota en la bitácora.
- `report --level mes|trimestre|año` escribe en cambio el reporte de una unidad de calendario, `reportes/2026-12.md`, `reportes/2026-T4.md` o `reportes/2026.md`, con `type: Report`, `description`, `level`, `from` y `to`. `--for 2026-12`, `2026-T4` o `2026` elige la unidad, y sin él es la última terminada; `--from`, `--to` y `--period` no van con un nivel, y `--for` no va sin él. Cada nivel resume al de abajo, el más cercano que `reports` de los Valores pide (período, mes o trimestre), y un reporte pertenece a la unidad donde empezó (su `from`). Los capítulos son `TL;DR`, `Reportes incluidos`, `Sin reporte` y `Lecciones`: `Reportes incluidos` trae, por cada reporte de abajo, su título enlazado con su ruta relativa, su `TL;DR` y sus `Wins y Señales` o `Lecciones` si ya están redactados; `Sin reporte` lista los períodos cerrados o las unidades terminadas que aún no tienen reporte; `TL;DR` y `Lecciones` quedan como `Por redactar.` para el estratega. Es idempotente: rehace solo los dos capítulos derivados. Abre una vez el pendiente `revisar el reporte del trimestre 2026-T4` (o del mes o del año), con el ámbito por defecto. Los valores de `reports` son `período`, `mes`, `trimestre` y `año`; cualquier otro se rechaza con la lista válida.
- `day` abre además, si `reports` incluye `mes`, `trimestre` o `año` y el tick cruza el fin de una de esas unidades (el cursor está en una unidad que ya terminó; es el primer tick del trimestre, del año o del mes nuevo, o el primero tras él si TUKU durmió), la tarea `redactar el reporte del trimestre 2026-T4` (o `del mes 2026-12`, `del año 2026`), del contralor y vence hoy, y la anota en la bitácora. Si TUKU durmió varias unidades, abre solo la de la última terminada y anota cuáles no corrieron. Sin cursor no abre nada.
- `learn` anota en `agentes/APRENDIDO.md` una inferencia sobre el autor y sus proyectos (`type: Learned`): una sección `##` con la regla en una línea (`--body`), `Estado: propuesta`, el `Tema:` si se da y la lista `Evidencia:` con una línea `- AAAA-MM-DD: registro` por cada `--evidence`. Una inferencia sin evidencia se rechaza, y la misma regla otra vez solo suma la evidencia nueva. Anota lo que hizo en la bitácora. `learn list [--status]` imprime una línea por inferencia, y `learn mark TEXTO --status ofrecida|aceptada|descartada` cambia su estado; `ofrecida` deja en la bitácora una línea `- [ ]` que el agente que conversa le pregunta al autor en su próxima sesión, y solo con su sí la inferencia pasa al capítulo `El autor` del libro. `tuku context learned` las trae con su estado y su evidencia, y `tuku doctor learned` revisa que el archivo tenga `type` y que cada inferencia tenga evidencia.
- `log` anota una línea en la bitácora bajo el día de hoy; con `--ask` es `- [ ]`, lo que el asistente necesita del autor, y sigue ahí hasta que él lo tacha.
- `task` lleva `agentes/TAREAS.md`, el trabajo del equipo (tareas, no pendientes). `open` es idempotente por detalle, y con `--period VALOR` crea una tarea de período (idempotente por período y día; una de otro período para ese día se reemplaza); `close` saca la fila y lo anota en la bitácora; `update` cambia el estado, los intentos o el vencimiento, y con 3 intentos la tarea queda `bloqueada` y va a la bitácora como `- [ ]`; `list` las muestra y `next` imprime la primera tarea abierta y vencida: sale con código 0 si hay una y con 1, sin error y por `stdout`, si no hay ninguna, para que un cron decida si lanza el modo agéntico.
- `stylebook` agrupa los cambios que el asistente hace en el libro de estilo, para poder enganchar hooks. `set-periods` escribe `periods` en los Valores del libro y comprueba que sigan siendo YAML válido.
- `cadence emit` abre como `tuku todo open --due` los pendientes de las cadencias de calendario que caen en la ventana, y deja el cursor en `**Emitida hasta:**` de cada una. Si existe `agentes/BITACORA.md` anota en ella lo que abre.

## Mantención

```text
tuku doctor [TEMA] [ARCHIVO]
tuku fix [TEMA]
tuku regenerate [TEMA]
```

Se distinguen por lo que escriben. `doctor` no escribe nada y verifica el vault entero o un tema; `doctor archive` revisa que cada bitácora anual diga en `from` y `to` el año de su nombre y que su sello coincida con su texto, y avisa de los días de `AHORA.md` anteriores a la ventana y de lo que dejaron los ciclos de un vault anterior; `doctor stylebook` avisa los capítulos del libro del vault que llevan una línea `#todo:` justo bajo el título (`#todo: personalizar este capítulo` en el template, `#todo: el usuario debe revisar este capítulo` en un capítulo copiado del template; los resuelve el autor o la entrevista de instalación y borra la línea) y los capítulos y los valores del libro del template que le faltan (como `periods`), con su texto, y el agente del vault los incorpora; `doctor period` avisa si el `period` del frontmatter de `AHORA.md` no está en `periods` de los Valores; `doctor learned` revisa que `agentes/APRENDIDO.md` tenga `type` y que cada inferencia tenga evidencia y un estado válido. `fix TEMA` repara solo lo determinista y devuelve lo demás como decisiones. `fix` sin tema es el ciclo para un cron: aplica todos los `fix`, corre `doctor` y deja la salida del doctor con lo que pide un agente; sano y sin cambios son una línea y código 0, y con hallazgos sale por `stdout` con código 1. El cron y el agente que recibe los hallazgos son del autor: `tuku` solo pone el comando y los códigos. `regenerate` rehace solo lo derivado: las vistas de pendientes (con el resumen por ámbito), la actividad de los ámbitos y los `index.md` (temas `todo`, `scope` e `index`).

## La ayuda es la spec del detalle

Todo sustantivo y verbo lleva en `tuku … -h` un párrafo que dice qué archivos del vault lee o escribe y cómo, con precisión suficiente para hacerlo con un editor. Es el equivalente manual que pide el principio 1. Un test exige que ningún comando invocable quede sin esa descripción.
