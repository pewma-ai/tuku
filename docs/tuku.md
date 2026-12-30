# El comando `tuku`

Qué hace cada comando y qué garantiza. Los corre tu agente, así que puedes usar Tuku sin leer esta página: sirve si quieres operar el vault a mano, revisar lo que hizo el agente o cambiar el código.

El detalle de cada opción está en `tuku … -h`, que dice qué archivos toca y cómo. Si esta página y la ayuda no coinciden, vale la ayuda.

## Quién manda

1. **El [libro de estilo](https://tuku.pewma.ai/vault/libro-de-estilo/) manda sobre todo.** Dice qué se escribe y cómo, y cualquier cosa debe ser compatible con él: un comando `tuku`, una persona o un agente. Si un comando lo contradice, el defecto está en el comando.
2. **`tuku … -h` es el detalle**, y los unit tests son el comportamiento verificado. [`test_superficie.py`](https://github.com/pewma-ai/tuku/blob/main/tests/unitarios/test_superficie.py) compara esta página con los comandos que existen.

## Qué hace el comando y qué no

`tuku` es la capa determinista. Es dueño de la **forma**: dónde va cada cosa, en qué orden y qué invariantes no se rompen. El **juicio** es de quien invoca: qué se registra, con qué palabras y a qué ámbito pertenece. Un autor disciplinado hace lo mismo a mano con un editor: el comando le ahorra el esfuerzo y no habilita nada imposible sin él ([principio 1](principios.md)).

- **Ningún comando infiere un campo que quien invoca no dio**, salvo los valores por defecto que declara el libro: hoy, ahora, y el primer horizonte.
- **Ante la duda informa y no escribe.** Un comando que no puede determinar algo no lo adivina ni escribe a medias.
- **Todo mutador es idempotente.** Repetirlo completa lo que falta y no duplica nada. Por eso el comando que repara un defecto es el comando original.
- **Verificar no repara.** `doctor` nombra el defecto y la corrección y no modifica archivos; `fix` aplica lo determinista y devuelve como decisiones lo que requiere juicio.
- **Lo que deriva solo no cuenta como edición.** Las vistas de `AHORA.md`, las páginas de ámbito, `RESUMEN-AMBITOS.md`, el índice, las bitácoras y el traspaso de días fuera de la ventana conservan la fecha de modificación del archivo (`os.utime`, igual en macOS, Linux y Windows); la fecha de creación y la de cambio del inodo no se pueden fijar. La fecha cambia solo cuando el autor, o un comando que él invoca por su contenido (`entry create`, `todo open`), edita.
- **Lo que un comando crea dice quién lo creó.** `note create`, `scope create` y `agents plan` escriben en el frontmatter del archivo nuevo `generated: { by, at }` y, con `--agent AGENTE`, `by: "agent:AGENTE"` y `x-tuku-authors`. Sin `--agent`, `by` es `tuku`; `agents plan` usa `estratega`. En un archivo que ya existe, `generated` se conserva tal cual.
- **El reloj se puede fijar.** `TUKU_NOW` (`AAAA-MM-DD` o `AAAA-MM-DD HH:MM`) reemplaza el ahora, para las pruebas.
- **Fuera de un vault no opera.** Sin ninguno de los archivos requeridos, rechaza con código 1 y no lee ni escribe.
- **Escribe con el vault abierto en otro editor.** Cada archivo se reemplaza de una vez y solo si no cambió desde que se leyó; si cambió, reintenta y, si sigue chocando, dice qué quedó escrito y que repetir el comando completa el resto.

## Gramática

`tuku SUSTANTIVO VERBO [POSICIONAL] [--opción]`, y cada pieza significa lo mismo en todos los comandos.

- **Sustantivos:** `entry`, `todo`, `cadence`, `scope` y `note` son las cosas del vault, y `agents` es la operación del equipo de agentes. `update`, `process`, `context`, `doctor`, `regenerate` y `fix` actúan sobre el vault entero; los cuatro últimos aceptan un `TEMA`.
- **Verbos:** `create` nace, `open` y `close` abren y cierran lo que tiene ciclo de vida, `update` cambia atributos, `merge` combina, `move` cambia de dónde cuelga, `rename` cambia la identidad y con ella cada link, `archive` saca de circulación sin borrar, `delete` borra sin dejar constancia.
- **Opciones:** un parámetro tiene un solo significado en todo el CLI, y un comando nuevo usa el que ya existe antes de inventar otro. `--at` es cuándo ocurrió, `--scope` y `--parent` dicen dónde va, `--body` es el contenido, `--match` ubica un registro, `--since` dice desde cuándo leer, `--no-X` omite un efecto colateral. Solo `-h` y `-v` tienen forma corta. `tuku --version` dice la versión del programa que lleva el vault.
- **`TEMA`** es el nombre de la cosa y significa lo mismo en `doctor`, `fix`, `regenerate` y `context`. Uno desconocido es un error de uso.

## Salida y códigos

Un solo mensaje en prosa, para persona y para agente. Los códigos de salida son el canal para máquinas.

| Código | Significa | Qué hacer |
| --- | --- | --- |
| 0 | Éxito | Seguir |
| 1 | Rechazo: el comando entendió y se negó por el estado del vault | Corregir el estado, o pasar la opción que la salida indica |
| 2 | Error de uso: la invocación está mal formada | Corregir la invocación |
| 3 | Entorno: la instalación de Tuku no está donde debería | No reintentar; se arregla la instalación |

El 2 está reservado a argparse y ningún comando lo devuelve por otra causa. Un código nuevo entra en esta tabla antes que en el código, y vive en `tuku/cli/` como constante con nombre.

**Toda salida de error nombra el defecto y la corrección.** Un aviso no es un error: el comando procede, sale con 0 y escribe en `stderr` una línea `tuku <comando>: warning: …`.

## Cómo se lee el mapa

Un bloque por sustantivo, con la firma en lo alto: los comandos y sus argumentos principales, sin cada opción. `# pendiente` marca un comando especificado y sin implementar. El diagrama dice qué archivos lee y escribe cada sustantivo: la línea continua escribe y la punteada lee.

```mermaid
%%{init: {'flowchart': {'useMaxWidth': true}, 'theme': 'neutral', 'themeVariables': {'fontSize': '12px'}}}%%
flowchart LR
    subgraph CMD["Comandos"]
        direction TB
        ENTRY["entry"]
        TODO["todo"]
        CAD["cadence"]
        SCOPE["scope"]
        NOTE["note"]
        PROC["process"]
        CTX["context"]
        AGENTS["agents"]
        MANT["doctor · fix · regenerate"]
        UPD["update"]
    end
    subgraph VAULT["Vault"]
        direction TB
        AH["AHORA.md y reportes/bitacoras/"]
        PE["PENDIENTES.md"]
        AM["ambitos/"]
        NO["notas/"]
        AG["tuku/agents/ y reportes/"]
        LI["LIBRO-DE-ESTILO.md"]
        DER["Lo derivado"]
        COD["tuku/src/ y docs"]
    end

    ENTRY -->|"escribe registros"| AH
    TODO -->|"abre (fila) y cierra (fila)"| PE
    TODO -->|"close deja constancia"| AH
    CAD -->|"escribe la regla"| AM
    CAD -->|"abre su fila"| PE
    SCOPE -->|"crea y reorganiza"| AM
    NOTE -->|"escribe"| NO
    AGENTS -->|"tareas, bitácora y plan"| AG
    AGENTS -->|"cadencias y plan abren filas"| PE
    PROC -.->|"lista procesos/"| VAULT
    CTX -.->|"lee, sin escribir"| VAULT
    MANT -.->|"doctor revisa"| VAULT
    MANT -->|"regenerate rehace"| DER
    MANT -.->|"doctor lee las reglas"| LI
    UPD -->|"actualiza el programa"| COD

    classDef escribe fill:#FBF3EC,color:#2C3E50,stroke:#D35400
    classDef lee fill:#F8F5F0,color:#2C3E50,stroke:#596A7B
    classDef archivo fill:#FDFDFD,color:#2C3E50,stroke:#E3DBD0
    classDef derivado fill:#FBF5E6,color:#2C3E50,stroke:#8A6100
    class ENTRY,TODO,CAD,SCOPE,NOTE,AGENTS,UPD escribe
    class CTX,PROC lee
    class MANT escribe
    class AH,PE,AM,NO,AG,LI,COD archivo
    class DER derivado
```

## Instalar

```text
python -m tuku.install DIR
```

Un vault nuevo se crea instalando, no con un comando de `tuku`. Desde el paquete de una versión, `uv run --project PAQUETE/tuku python -m tuku.install DIR` guarda el original en `~/.tuku/originales/<versión>/`, copia el vault a `DIR` sin tocar la red, escribe el primer registro, «Instalé Tuku», en `AHORA.md` y en `log.md`, y deja el lanzador en `~/.tuku/bin/`. `DIR` puede tener otros archivos, que pasan a ser del vault: el instalador no pisa ninguno y rechaza la carpeta si tendría que hacerlo. `DIR` no puede ser el home del usuario ni una carpeta que lo contenga.

Un vault se actualiza desde el paquete nuevo, con `uv run --project PAQUETE python -m tuku.update VAULT`: compara original, vault y versión nueva, y con `--apply` escribe lo que no choca, con respaldo en `~/.tuku/respaldos/`. La [guía de actualizar](guias/actualizar.md) dice cómo se fusiona el resto.

El lanzador `tuku` sube desde la carpeta actual, o desde `--vault`, hasta la primera con `tuku/src/`, y ejecuta ese código con `uv`. El entorno de Python y las cachés de cada vault quedan en `~/.tuku/entornos/<nombre>-<huella>/`.

## entry

```text
tuku entry create (--body | --table [ARCHIVO]) [--scope] [--at] [--period]
tuku entry update [CUÁNDO] --match TEXTO --body
tuku entry move [CUÁNDO] --match TEXTO --scope
tuku entry merge [CUÁNDO] --match TEXTO… --body
```

Escribe y corrige registros de la bitácora, en orden de hora. `--match` ubica el último registro que calza, y `CUÁNDO` busca en una bitácora. `merge` combina varios registros en uno: cada `--match` calza con un solo registro, los registros son del mismo día y del mismo ámbito, y ninguno es un pendiente abierto (uno cerrado sí). La hora del registro nuevo es el rango `HH:MM-HH:MM` entre la más temprana y la más tardía de los combinados, y queda donde estaba el más temprano; el cuerpo lo escribe quien invoca. `create --table` escribe de una vez las filas de una tabla `| hora | ámbito | registro |` de un solo día (`--at` lleva solo el día): todo o nada, con la hora y el ámbito de cada fila opcionales, el ámbito reconocido por su nombre y, si no existe, un rechazo que manda preguntar al autor a cuál corresponde; la fila sin hora queda junto a la anterior, y dos lotes del mismo día se intercalan por hora. La hora de un registro puede ser vaga (`mañana`, `tarde`, `noche`, `madrugada`, `mediodía`): vale como hora y se ordena entre las demás. `--period` marca el día en la bitácora anual con su período, `### 2026-12-15 (semana laboral)`; debe ser uno de `periods` del libro, y sin `--period` el día de hoy toma el `period` de `AHORA.md`. Un día futuro se rechaza. **El histórico:** `AHORA.md` es del autor y se edita libremente; cada comando que escribe copia entero a `reportes/bitacoras/AAAA.md`, una bitácora por año con `## Mes`, `### AAAA-MM-DD` y debajo los registros como en `AHORA.md`, el día que cambió, y avisa lo que esa copia quita o reescribe respecto de lo que había. Un día sale de `AHORA.md` solo al salir de la ventana de `archive_weeks` semanas, y ya está en la bitácora. Un registro con `--at` anterior a la ventana va directo a su año. Las bitácoras son de `tuku`: quedan de solo lectura y con un sello de su texto (`x-tuku-checksum`), y `doctor archive` marca como error la que ya no coincide con él. **Carpetas de `reportes/`:** cada reporte vive en `reportes/<tipo>/`; el primer comando que escribe mueve ahí las bitácoras de `bitacoras/` y los reportes sueltos de período y de fin de turno (`_mom`), con sus links, y `doctor archive` avisa de lo que sigue fuera de lugar. Qué es un registro y cómo se escribe está en el capítulo Registro del libro.

## todo

```text
tuku todo open --body [--scope] [--at] [--due | --horizon]
tuku todo close TEXTO [--scope] [--at]
tuku todo update TEXTO [--due | --horizon] [--scope]
tuku todo delete TEXTO
```

Abre, actualiza, cierra y borra pendientes. `todo open` escribe solo la fila en `PENDIENTES.md` (no escribe registro en la bitácora; cuándo se abrió queda en la columna `Creado`) y regenera las vistas. `todo close` escribe el registro de cierre `**Pendiente:** ~~cuerpo~~ explicación` en la bitácora y borra la fila. `todo update` posterga un pendiente y corrige su `Vence`. `todo delete` borra la fila de `PENDIENTES.md` y regenera las vistas sin escribir registro en `AHORA.md`. Capítulo Pendiente.

## cadence

```text
tuku cadence create NOMBRE --when CUÁNDO --body TEXTO --scope ÁMBITO [--until]
```

Escribe una cadencia nueva en el `CADENCIAS.md` de su ámbito y abre su pendiente si la próxima vez cae en la ventana. `--when` admite las formas del capítulo Cadencias, con la hora al final si la tiene (`cada lunes a las 12:00`): queda en el vencimiento del pendiente, sin aviso sonoro. Las demás veces se abren solas con el primer mensaje de cada día (`tuku agents pulse --hook`). Corregir o quitar una se hace en el archivo, y `tuku doctor cadence` lo revisa.

## scope

```text
tuku scope create NOMBRE [--parent] [--keyword…] [--since] [--agent] [--no-record] [--batch]
tuku scope update NOMBRE [--keyword…] [--focus FRASE]
tuku scope move NOMBRE [--parent]
tuku scope rename NOMBRE NUEVO
tuku scope archive NOMBRE [--batch]
```

Crea y reorganiza el árbol de `ambitos/`. `update` suma `keywords`, lo que delata al ámbito cuando se lo menciona, y `--focus` fija su foco propio en `x-tuku-focus` (que se ve en el resumen de ámbitos y en el callout `Estoy en <período>. El foco de mis prioridades:` de `AHORA.md` cuando el ámbito figura en `x-tuku-priorities`, sin modificar `x-tuku-priorities`). `move`, `rename` y `archive` recalculan los links de todo el vault, también los de las bitácoras. Capítulo Ámbito. La página de cada ámbito la rehace `tuku` en dos secciones: `## Últimas 20 actividades`, con hasta 20 registros más recientes de `AHORA.md` y de `reportes/bitacoras/`, y `## Actividad reciente`, con los registros restantes de los últimos `scope_days` días (30 por defecto) tomados de `reportes/bitacoras/`, sin repetir los ya mostrados. Lo anterior lo resume el agente, un resumen por mes cerrado, en secciones propias de la página que `tuku` no reescribe.

## note

```text
tuku note create TÍTULO (--body | --body-file) [--scope [--why]] [--alias…] [--agent] [--no-record]
tuku note rename TÍTULO NUEVO
tuku note archive NOTA [--superseded-by] [--batch]
```

Escribe la nota en `notas/` y deja su constancia en la bitácora. `rename` y `archive` recalculan los links de todo el vault. Capítulo Nota.

## process

```text
tuku process
```

Las rutinas con nombre: lista las que el autor escribe en `procesos/`, que el agente ejecuta leyendo su archivo. Solo lee.

## update

```text
tuku update [--apply] [--from ORIGEN]
```

Actualiza el Tuku del vault. Baja a `~/.tuku/descarga/` la rama que dice `update_channel` en los `Valores` del libro (`main`, la publicada y el valor por defecto, o `devel`), o usa la carpeta o el `.tar.gz` de `--from`; la variable `TUKU_ORIGEN` también reemplaza al canal, y es el código **nuevo** el que compara: sin `--apply` no escribe en el vault. La salida nombra la [guía de actualizar](guias/actualizar.md) de la versión nueva, que el agente sigue. `--apply` usa la misma descarga que se comparó, respalda en `~/.tuku/respaldos/` y deja sin tocar lo que hay que fusionar. Si Tuku renombró un agente, mueve lo que el autor tiene en su carpeta y corrige sus tareas, sus marcas en la pizarra y los enlaces. Crea las `bitacora/` de los agentes nuevos y borra las carpetas que quedan vacías, incluida la de un agente retirado sin nada del autor. Al terminar limpia: borra la descarga, los respaldos del vault anteriores a los cinco últimos y los entornos de vaults que ya no existen. Los originales de `~/.tuku/originales/` se conservan.

## context

```text
tuku context [TEMA] [--since] [--day] [--late] [--chapter]
```

Lo que el agente necesita para decidir, sin abrir archivos. Solo lee.

- **Primera conversación:** sin tema, mientras `Quién soy`, `Mi ritmo` o `Cuánto intervienen` sigan como `(falta: …)` en el libro de estilo, el contexto parte con un aviso que lleva al ASISTENTE a la skill `entrevista`. Lo postergado se escribe `(más adelante, …)` y no se vuelve a avisar.
- **Sin tema:** los capítulos `El autor` y `Capacidad y restricciones` del libro y el período en curso; el modelo de usuario (`tuku/agents/MODELO-DE-USUARIO.md`), si ya está escrito; lo que `AHORA.md` lleva arriba (entre otras cosas, la ventana de pendientes) y los registros desde `context_since_days`; y todos los ámbitos con sus `keywords`. Va compacto: los pendientes y los registros se agrupan por día y ámbito, los registros sin la hora, y no hay negritas, cursivas ni backticks (`tuku context entry` y `tuku context todo` traen el detalle). Pasada una hora sin leerlo, si ahora diría otra cosa, `tuku agents pulse` pide volver a correrlo; con `hook = false`, la salida termina pidiendo volver a correrlo.
- **Con tema:** `user`, `entry`, `scope`, `todo` y `style` (el libro entero, o un capítulo con `--chapter`) traen solo eso. `cadence` (las cadencias de `ambitos/` con su origen) y `learned` (las inferencias de `tuku/agents/APRENDIDO.md`) solo entran si se piden. `note` todavía no trae nada.

## agents

```text
tuku agents day
tuku agents due [--agent AGENTE]
tuku agents take AGENTE
tuku agents release AGENTE [--delay MIN]
tuku agents pulse [--hook ARNÉS] [--check] [--resume]
tuku agents usage [--days N] [--sessions]
tuku agents work
tuku agents next
tuku agents done [AGENTE] [--match TEXTO]
tuku agents message --from AGENTE --to AGENTE|usuario --body TEXTO [--later]
tuku agents gate SKILL
tuku agents period PERÍODO [--from] [--until] [--then]
tuku agents plan [--period] [--agent]
tuku agents log --body TEXTO
tuku agents cadences
tuku agents link ARCHIVO DESTINO --to|--broken
tuku agents stylebook set-periods VALOR…
```

La operación del equipo de agentes: cada pieza es un comando que un agente corre solo y que también se corre a mano. La nombran los `AGENTS.md` de `tuku/agents/`. Una tarea lleva en la columna `Agente` quién la hace: `asistente`, `conserje`, `reportero`, `estratega`, `escribiente` o `cuñado`.

- `day` es el tick: sin LLM y sin git, procesa el día de hoy. Antes de `day_starts` (de los Valores del libro, 06:00 por defecto) el día no empieza y no escribe. Aplica el período, poda lo viejo de `tuku/agents/BITACORA.md`, las bitácoras de cada agente (salvo las que aún se enlazan) y `tuku/agents/PIZARRA.md`, mueve el cursor `**Último día procesado:**`, archiva y rehace las vistas, y diagnostica `tuku/agents/TAREAS.md`. Las cadencias las emite `cadences`, aparte.
- `period` anota un cambio: la tarea que inicia PERÍODO en `--from` (hoy por defecto) y, con `--until` (su último día), la de vuelta, con `--then` o el que toque. Reemplaza las de esos días y aplica lo que ya venció.
- El ritmo semanal: `period_starts` de los Valores dice qué día empieza cada período (de fábrica, `semana laboral` el lunes y `fin de semana` el sábado). Manda mientras el período en curso sea uno de esos; una tarea de período manda sobre él.
- El período: una tarea de período termina su detalle en `(período: VALOR)` y vence el día en que ese período empieza. `day` toma la última que vence hoy o antes, escribe `period: VALOR` en el frontmatter de `AHORA.md`, lo anota en la bitácora y saca la tarea de la tabla. Sin tarea ni ritmo, el período se conserva. Al entrar en uno abre los pendientes de las cadencias `al entrar en …`. El vocabulario es `periods` en los Valores del libro.
- `cadences` corre solo, sin LLM, una vez al día: con el primer mensaje del usuario (`pulse --hook`) o, en un arnés sin hook, con el primer `take`. Abre como `tuku todo open --due` los pendientes de las cadencias de calendario de `ambitos/` que caen en la ventana, y deja el cursor en `**Emitida hasta:**` de cada una. Las de `al entrar en …` las abre `day`; las que no calzan con la gramática salen en el mensaje para que el agente las evalúe. Si existen `tuku/agents/BITACORA.md` y `tuku/agents/TAREAS.md`, anota lo que abre o deja esperando y abre la tarea de decidir qué hacer con el pendiente anterior.
- `plan` escribe el capítulo `Plan` del período en `reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md` (desde y hasta), donde el reportero escribe después el reporte a mano, según `template_reporte.md`. Lista lo atrasado del período anterior y deja `Por redactar.` donde va juicio. Sin `--period` planea el que está en curso, un `Plan` que ya existe no se toca y abre una vez el pendiente de revisarlo.
- `due` lista las tareas abiertas cuyo `Vence` ya llegó (una fecha sin hora vence a `day_starts`); `take AGENTE` las marca `en curso` para que otro no las tome, y `release AGENTE` devuelve a `abierta` las que ese agente tenía `en curso` (con `--delay MIN` además mueve su `Vence` a `MIN` minutos después de ahora).
- `pulse` muestra el estado del trabajo automático de los agentes y cuándo corrió el hook por última vez, sin escribir nada; con `--hook ARNÉS` (`claude`, `antigravity` o `hermes`) abre una vez al día las cadencias del usuario y, si el trabajo automático está activado, revisa `TAREAS.md` y `PIZARRA.md` (agrega hora a mensajes nuevos y actualiza `x-tuku-reviewed`) y deja `work` en segundo plano si hay trabajo; `--check` abre una sesión mínima para verificar que el arnés corre el hook y puede ejecutar `tuku` y `--resume` quita la pausa tras un error. Si la conversación lleva más de una hora sin leer `tuku context` y el vault cambió, `--hook` pide correrlo, con cada mensaje hasta que se haga. Si un agente corre `--hook` a mano y el arnés no lo había hecho en los últimos 10 minutos, la salida le encarga arreglar el hook, salvo con `hook = false`. Se configura en `tuku/agents/auto.toml`.
- `work` hace en segundo plano las tareas vencidas y los mensajes nuevos de los agentes. Primero pasa cada tarea por su filtro, sin LLM, y cierra las que no tienen nada que resolver. Para el resto abre una sola sesión, que las hace de a una, en el orden CONSERJE, CUÑADO, REPORTERO, ESTRATEGA y ESCRIBIENTE. Con Claude Code la sesión parte solo con las herramientas que usa: la web entra con una skill que declara `web: true`, una tarea sin skill o un mensaje de la pizarra. Si el arnés le niega un permiso, `tuku` lo avisa al usuario en la pizarra. Registra sus corridas en `tuku/.runs/` por 7 días.
- `done` cierra una tarea: borra su fila y, si tiene una cadencia de calendario en `CADENCIAS_AGENTES.md`, agrega la próxima. En una conversación se nombra al agente (`tuku agents done conserje`); con varias en curso, `--match` elige.
- `message` deja en `tuku/agents/PIZARRA.md` un mensaje de un agente a otro o al usuario, con fecha y hora, y no lo repite. Un mensaje abre una sesión del trabajo automático; con `--later` espera la próxima tarea de ese agente, a lo más 3 días.
- `next` funciona solo dentro de esa sesión, donde `done` va sin argumentos: `next` entrega una tarea y la deja `en curso`. Si la sesión se cae, cuenta como intento solo la tarea que estaba en curso; al segundo queda `bloqueada`.
- `gate` es el filtro de `ronda-del-dia`, `revisar-cadencias`, `consolidar` y `radar`: hace la parte fija de la skill e imprime lo que pide juicio, o nada. Una skill declara el suyo en su `SKILL.md` con `x-tuku-gate: "comando"`, que puede ser cualquiera que siga esa regla. Si imprime lo mismo que la última vez que se hizo la tarea, tampoco se abre sesión; si falla, se abre. Con `x-tuku-enabled: false` la skill nunca la abre.
- `usage` suma los tokens y costo estimado que informó el arnés en `tuku/.runs/usage.jsonl` (por día o `--sessions` por sesión, últimos `--days` días).
- `log` anota una línea en `tuku/agents/BITACORA.md` bajo el día de hoy, y no la repite.
- `link` corrige un link roto de un archivo, también de `reportes/bitacoras/`, o lo marca como `(link roto)`.
- `stylebook` agrupa los cambios que el asistente hace en el libro de estilo, para poder enganchar hooks.
- `tuku/agents/TAREAS.md` (el trabajo del equipo: tareas, no pendientes) y `tuku/agents/APRENDIDO.md` (`type: Learned`, una sección `##` por regla con su `Evidencia:`) los escriben los agentes a mano.

## Mantención

```text
tuku doctor [TEMA] [ARCHIVO]
tuku fix [TEMA]
tuku regenerate [TEMA]
```

Se distinguen por lo que escriben. `doctor` no escribe nada y verifica el vault entero o un tema; en un vault que lleva su código, `doctor src` compara `tuku/src/` con el original de su versión (lo distinto es un aviso; que falte el original o que cambie el propio `doctor.py` es un error) y `doctor tests` corre `tuku/tests/`, que sin tema se corre solo si el código o las pruebas difieren del original; `doctor archive` revisa que cada bitácora anual diga en `from` y `to` el año de su nombre y que su sello coincida con su texto, y avisa de los días de `AHORA.md` anteriores a la ventana y de lo que dejaron los ciclos de un vault anterior; `doctor stylebook` avisa cuando `El autor` o `Capacidad y restricciones` pasan de 1500 caracteres sin contar su recuadro, los capítulos del libro del vault que llevan una línea `#todo:` justo bajo el título (`#todo: personalizar este capítulo` en el template, `#todo: el usuario debe revisar este capítulo` en un capítulo copiado del template; los resuelve el autor o la entrevista de instalación y borra la línea) y los capítulos y los valores del libro del template que le faltan (como `periods`), con su texto, y el agente del vault los incorpora; `doctor period` avisa si el `period` del frontmatter de `AHORA.md` no está en `periods` de los Valores; `doctor learned` revisa que `tuku/agents/APRENDIDO.md` tenga `type` y que cada inferencia tenga evidencia y un estado válido. `fix TEMA` repara solo lo determinista y devuelve lo demás como decisiones. `fix` sin tema es el ciclo para un cron: aplica todos los `fix`, corre `doctor` y deja la salida del doctor con lo que pide un agente; sano y sin cambios son una línea y código 0, y con hallazgos sale por `stdout` con código 1. El cron y el agente que recibe los hallazgos son del autor: `tuku` solo pone el comando y los códigos. `regenerate` rehace solo lo derivado: las vistas de pendientes (con el resumen por ámbito), la actividad de los ámbitos y los `index.md` (temas `todo`, `scope` e `index`).

## La ayuda de cada comando

Todo sustantivo y verbo lleva en `tuku … -h` un párrafo que dice qué archivos del vault lee o escribe y cómo, con precisión suficiente para hacerlo con un editor. Es el equivalente manual que pide el principio 1. Un test exige que ningún comando invocable quede sin esa descripción.
