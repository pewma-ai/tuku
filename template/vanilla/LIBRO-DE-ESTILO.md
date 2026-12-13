---
type: Style Guide
---

# Libro de estilo

> Cada capítulo se basta solo para su tarea: antes de escribir algo, se lee su capítulo y nada más, una vez por sesión. Si un capítulo depende de otro, lo dice en «Lee también». Un agente lo lee con `tuku context style --chapter NOMBRE`, y todo el libro con `tuku context style`.

## Propósito del vault

Aquí se registra lo que el autor cuenta, se ordena en archivos Markdown y eso permite recordar, priorizar y tomar decisiones. El autor dicta o escribe; los comandos `tuku` escriben los archivos y hacen cumplir lo determinista; el agente decide qué comando corre. Este libro es la norma de escritura: un comando, una persona o un agente deben ser compatibles con él, y lo que un comando ya verifica no se repite aquí.

## Autor

El vault se escribe en primera persona, en nombre del autor. Cuando su nombre aparece en un dictado, se refiere a él y no a un tercero. Lo que se anota sobre otra persona describe lo observado y no generaliza: «Patricia responde por la tarde», y no «hay que escribirle por la tarde».

![El autor](reglas/autor.user.md)

## Registro

Un registro es una línea de la bitácora (`AHORA.md`, o su bitácora semanal si la fecha es antigua): `- HH:MM - [ámbito](ruta) clasificación: cuerpo`. Debe cumplir:
1. **Un comando por registro.** Una frase del autor puede dar varios registros: un comando por cada uno, y nunca dos para un mismo hecho.
2. **El hecho, no la conversación.** Lo dirigido a quien escucha («recuérdame», «anota», «guárdame») queda fuera.
3. **Autocontenido.** Se va a leer en años, sin el resto del día. Las personas se nombran con su rol la primera vez y «el otro día» se convierte en una fecha.
4. **Precisión.** No se agrega información inferida: lo que el hecho sugiere se propone y espera el sí del autor.
5. **Fecha antigua.** Un registro de un día anterior a la ventana de `AHORA.md` va solo a la bitácora semanal de ese día, con la fecha explícita en `--at`; el comando la crea si no existe y el registro no se rechaza ni se escribe en `AHORA.md`.
6. **Una nota nombrada se enlaza.** `tuku context` ofrece las últimas notas de cada tipo enlazable con su título y sus `aliases`. La primera mención de una va como enlace en el `--body`, con el texto que dijo el autor: `llamé a [don Rodolfo](notas/rodolfo-cifuentes.md)`. Si el nombre calza con dos notas, se pregunta; si con ninguna, no se enlaza ni se inventan rutas. Lo ya escrito no se enlaza hacia atrás por iniciativa propia: eso lo pide el autor.
7. **Día y hora.** No vienen del dictado: se derivan de la jornada que describe. Sin dato, son hoy y ahora. Un día pasado va sin hora, al final de ese día: la hora de hoy sería inventada.
8. **Voz y tiempo.** Los hechos van en pasado y primera persona, y lo que sigue vigente, en presente. Registro neutro, sin voseo. Lo evaluativo no va en el cuerpo: lo dice la clasificación.
9. **Corregir es un comando.** `tuku entry update --match TEXTO --body …` cambia el cuerpo y `tuku entry move --match TEXTO --scope …` cambia el ámbito, siempre del último registro que calza. Para uno de una bitácora se antepone su día (`"2026-08-10"`). Un registro nunca se edita a mano.

> [!example] Ejemplos tuku
> ```bash
> tuku entry create --body "entregué 40 cuadernos" --scope colegio-los-robles  # sin --at: hoy y ahora. Sin --scope: el por defecto.
> tuku entry create --body "**señal**: la administradora responde tarde" --at "2026-08-11 09:12"
> tuku entry update --match "entregué 40" --body "entregué 48 cuadernos"
> tuku entry move --match "llamé a Rodolfo" --scope colegio-los-robles
> ```

### Clasificaciones

Las clasificaciones son la clase de cada registro. Es opcional: un registro sin clasificación está bien escrito. Si se usa una desconocida, se acepta y `tuku` pregunta para formalizarla después. `**pendiente**` y `(Hecho)` están reservadas: las escriben `tuku todo open` y `tuku todo close`, y `entry create` las rechaza.

### Clasificaciones del autor

Estas son las clasificaciones regularmente usadas por el autor, modificar esta tabla si es necesario.

![Clasificaciones](reglas/clasificaciones.user.md)

## Pendiente

Un pendiente es un compromiso abierto: un registro con `**pendiente**` y una fila en la tabla de `PENDIENTES.md`. `tuku todo open` lo abre y `tuku todo close` lo cierra. Debe cumplir:
1. **Un comando abre y otro cierra.** Escriben el registro y la fila, y dejan constancia en la bitácora: no se suma un `entry create` ni se edita `PENDIENTES.md` a mano.
2. **En infinitivo y sin mayúscula inicial.** «pagar la sesión con el psicólogo», y no «Pagar la sesión» ni «hay que pagar la sesión».
3. **El cierre repite el texto.** `todo close` encuentra la fila por su detalle, palabra por palabra y sin contar los links: de eso depende que cerrarlo funcione sin que nadie interprete nada. Sin `--scope` cierra en el ámbito de la fila, y un pendiente abierto y cerrado el mismo día deja solo el cierre.
4. **Dos fechas distintas.** `--at` es cuándo se prometió, queda como `Creado` y nunca es un día futuro. `--due` es cuándo vence, con la hora si el autor la dijo («el viernes a las nueve»). No se combina con `--horizon`; un `--due` que ya pasó se acepta, y el comando avisa.
5. **Postergar es deliberado.** Sin `--due`, nace en el primer horizonte; con `--horizon`, en el que se diga. Lo que se pospone semana tras semana no era un pendiente sino una nota.
6. **Atrasado se calcula.** Un pendiente está atrasado si su `Vence` ya pasó o si el plazo de su horizonte, contado desde `Creado`, ya pasó: `tuku context todo` lo informa. Nada se mueve por calendario; mover un pendiente es decisión del autor.
7. **Un pendiente que no es una ventana de días lleva fecha.** «Cuando esté en Santiago» no es un plazo, y «el próximo turno en el cerro» depende del ritmo del autor, que está en `ambitos/personal/CAPACIDAD.md`: el agente lo traduce a un `--due` con ese ritmo, o lo pregunta.

> [!example] Ejemplos tuku
> ```bash
> tuku todo open --body "pagar la sesión con el psicólogo"  # nace en el primer horizonte. Sin --scope: el por defecto.
> tuku todo open --body "pagar el arriendo" --due "2026-08-14 09:00" --scope personal
> tuku todo open --body "renovar el seguro" --horizon "próxima semana"
> tuku todo close "pagar la sesión con el psicólogo"  # repite el texto tal cual. Sin --at: hoy y ahora.
> ```

Un `warning` en la salida es una alerta y no un fallo: el comando procedió.

### Horizontes

Los horizontes son los plazos de `PENDIENTES.md`, del más cercano al más lejano. Se reconocen por su posición, no por su texto, y su plazo se cuenta desde la columna `Creado`: el primero (`esta semana`) vence a los 7 días, el segundo (`próxima semana`) a los 14, y cualquier otro llega a fin de mes. El primero es donde nace un pendiente sin `--due`. `con fecha` es del sistema. Se escriben con espacios, y el comando también acepta guion (`esta-semana`).

### Horizontes del autor

![Horizontes](reglas/pendientes.user.md)

## AHORA.md y las bitácoras

`AHORA.md` es donde se escribe el día a día y siempre muestra lo reciente; lo anterior pasa solo a `bitacoras/`. De arriba abajo tiene:
1. **El foco:** el callout `> [!abstract] Foco`, un texto breve que sugiere en qué concentrarse los próximos días. Solo lo escribe el autor; `tuku` lo conserva y lo descarta al archivar.
2. **Los pendientes de la ventana:** los del primer horizonte y los que vencen en los próximos `window_days` días, que escribe `tuku`. Un pendiente con fecha aparece además bajo su día.
3. **Los días,** del más nuevo al más viejo y, dentro de cada día, lo más reciente arriba. Un registro con hora se inserta por su hora; uno sin hora conserva su orden relativo.

Las bitácoras de `bitacoras/` son semanales, de lunes a domingo (`bitacora-20261019-20261025.md`), con `from` y `to` en su frontmatter. Debe cumplir:
1. **El archivado se dispara solo al escribir.** `AHORA.md` conserva las últimas `archive_weeks` semanas completas desde el lunes; el primer comando que escribe después de esa ventana mueve lo anterior a la bitácora de su semana y la crea si falta. Un comando que solo lee no archiva.
2. **Solo viajan los registros.** El foco y los pendientes de la semana archivada se descartan, y las rutas de los links se recalculan.
3. **Una bitácora es inmutable.** Solo cambia para reparar rutas cuando se renombra un ámbito o una nota, y con `entry update` y `entry move`. Un registro de fecha antigua va a la suya (capítulo Registro).
4. **El ámbito enlaza a su actividad** en las bitácoras: la página de cada ámbito lista lo suyo de los últimos doce meses.

Lee también: Registro y Pendiente.

## Ámbito

Un ámbito es un frente de actividad con identidad propia: una carpeta en `ambitos/` con su página. Las keywords son las palabras que lo nombran en un dictado, y un hecho que nombra una keyword es de ese ámbito aunque parezca no tener relación. Un ámbito puede vivir dentro de otro. Se crea cuando el autor lo pide, o cuando TUKU ve que algo aparece seguido sin página y lo propone: solo se crea con el sí del autor. Debe cumplir:
1. **Un registro apunta a un ámbito, nunca a una categoría.** Una carpeta de `ambitos/` sin página propia es una categoría: agrupa y no tiene de qué hablar.
2. **Un nombre, en kebab-case y único.** «Depto Centro» es `depto-centro` en la carpeta, la página y los enlaces, y dos ámbitos no se llaman igual aunque cuelguen de padres distintos. Un ámbito que no existe se rechaza: crearlo lo decide el autor.
3. **Las keywords las dice el autor.** Se le preguntan al crear el ámbito, pero el ámbito se crea en el acto, sin esperar la respuesta: las keywords llegan después con `scope update`. No se inventan. Van en kebab-case y sin el nombre del ámbito. Una palabra que ya nombra a otro ámbito es ambigua: se pregunta a cuál va.
4. **Un ámbito dentro de otro.** `--parent` acepta el nombre o la ruta desde `ambitos/` (`negocio/clientes`). `scope move` y `scope rename` recalculan los links de todo el vault, también los de las bitácoras. Cada ámbito muestra solo lo suyo, no lo de sus hijos.
5. **Lo escrito antes de abrir un ámbito se reubica.** `scope create` lista los registros de otros ámbitos que lo nombran: se decide cuáles son suyos, se pregunta por los dudosos y se pasan con `entry move`, sin tocar el cuerpo.
6. **La página.** Lo que el autor escribe va arriba. Debajo van secciones que reescriben los comandos (pendientes, actividad, hijos): lo escrito a mano ahí se pierde.
7. **Archivar es caro y el sistema no lo inicia.** Propone, y el autor delibera qué pasa con los pendientes, las cadencias y los links de lo archivado.

> [!example] Ejemplos tuku
> ```bash
> tuku scope create colegio-los-robles --keyword don-rodolfo,lr
> tuku scope create clientes-nuevos --parent negocio
> tuku scope update colegio-los-robles --keyword cuadernos
> ```

## Capacidad

La capacidad del autor vive en `ambitos/personal/CAPACIDAD.md` y se lee siempre al planificar, para estimar cuánto tiempo tiene. Si el autor lo considera necesario, un ámbito puede tener además su propio `CAPACIDAD.md`, con lo que cuesta sostener ese frente.

![Capacidad](ambitos/personal/CAPACIDAD.md)

## Nota

Una nota es un archivo de `notas/` sobre algo que no pertenece a un día. Toda nota lleva `type: Note`, y las tipadas suman `subtype`. `tuku note create` la escribe. Debe cumplir:
1. **Solo si el autor la pide.** Lo que parezca merecer nota se propone y espera el sí.
2. **Deja una entrada en la bitácora**, con el enlace a la nota. La escribe el mismo `note create`: no se suma un `entry create`.
3. **Cierra con `## Ver además`**, donde cada enlace dice para qué conecta. La sección la agrega `note create` (el ámbito y los enlaces del cuerpo, cada uno con su motivo): el `--body` lleva solo el contenido de la nota, sin esa sección.
4. **Un tipo enlazable se enlaza al nombrarlo.** Si la columna `Enlazable` del tipo dice `sí`, `tuku context` ofrece sus últimas notas (hasta `context_note_limit`), y se enlazan como dice el capítulo Registro; dentro de una nota, la ruta es relativa a `notas/`. Una nota de un tipo no enlazable existe, pero nadie la enlaza sola.
5. **Una persona sigue una plantilla** (`--subtype persona`): el nombre completo como título; quién es y de dónde se conoce; los hechos, cada uno con la fecha del registro que lo sostiene; las inferencias aparte y marcadas como tales. Solo se infiere lo que sirve para trabajar mejor con ella, y una inferencia que no se le podría mostrar a la persona no se escribe. Los otros nombres con que se la nombra van en `aliases`, con `--alias` (repetible, o separados por coma): `--alias "don Rodolfo,Rodolfo"`.

> [!example] Ejemplos tuku
> ```bash
> tuku note create "Reunión con Viana" --body "Quedamos en revisar la cotización." --scope negocio
> tuku note create "Patricia Lillo" --subtype persona --body-file patricia.md --scope liceo-tecnico-andes
> ```

Lee también: Uso de Markdown y Formato OKF.

### Tipos de nota

![Tipos de nota](reglas/notas.user.md)

## Cadencia

Una cadencia es algo que vuelve: se declara una vez y genera un pendiente con fecha cada vez que toca. Se evalúan al planificar los próximos días: cada cadencia que cae en esa ventana se convierte en un pendiente. No hay comando para declararla; se escribe en un `CADENCIAS.md`. Se leen en cascada: las de `ambitos/CADENCIAS.md` valen para todos los ámbitos, y las del `CADENCIAS.md` de un ámbito, solo dentro de él. Se acumulan: una cadencia más adentro no cancela la de arriba. Es lo contrario de un `AGENTS.md`, donde el más cercano prevalece.

Cada cadencia es un encabezado `##` con tres campos de máquina y dos de persona:

```markdown
## Gastos comunes del arriendo

**Cuándo:** día exacto 10, mensual
**Emite:** pendiente con fecha
**Texto:** pagar y enviar comprobante de gastos comunes a [carmen-navarro](../../notas/carmen-navarro.md)

### Procedimiento
Pagado en el portal, con el comprobante enviado por WhatsApp el mismo día.

### Historia
- 2026-08-09: dos veces quedó sin enviar el comprobante y hubo cobro duplicado.
```

| Campo | Para quién | Qué hace |
| --- | --- | --- |
| `Cuándo` | máquina | La condición que dispara |
| `Emite` | máquina | Qué produce: un pendiente con fecha, un reporte, el propio `AHORA.md` |
| `Texto` | máquina | El cuerpo literal del pendiente, en infinitivo. Solo si emite un pendiente |
| `Procedimiento` | persona | Cómo se ve el resultado cuando está hecho, no los pasos |
| `Historia` | persona | Lo aprendido, fechado. Por qué la cadencia quedó así |

Una línea de `Historia` con fecha, explicando qué salió mal, evita que una cadencia se simplifique por parecer arbitraria. Lee también: Uso de Markdown.

## Proceso

Un proceso es un procedimiento con nombre, escrito por el autor en `procesos/` («corre el cierre de mes»). `tuku process` los lista, y cuando el autor nombra uno, el agente lo lee y hace lo que dice. TUKU no trae ninguno propio.

## Estructura del vault

MAYÚSCULAS es de TUKU y minúsculas es del autor. `AHORA.md`, `PENDIENTES.md`, `bitacoras/`, `ambitos/` y `notas/` los escribe el autor, y nada los sobreescribe sin su aprobación; todo lo demás se regenera desde ellos. En `reglas/`, lo que termina en `.user.md` es del autor y TUKU nunca lo toca.

| Archivo | Qué guarda |
| --- | --- |
| `AHORA.md` | Lo reciente: el foco, los pendientes de la ventana y los registros de los últimos días |
| `PENDIENTES.md` | Todo lo que está abierto |
| `LIBRO-DE-ESTILO.md` | Estas convenciones, con las preferencias del autor incluidas |
| `ambitos/` | Los frentes de la vida del autor, uno por carpeta |
| `notas/` | Ideas que no pertenecen a un día |
| `procesos/` | Los procedimientos con nombre del autor |
| `reglas/` | Las preferencias del autor (`*.user.md`), la configuración y las skills (`skills/`) |
| `bitacoras/` | Las semanas archivadas, una bitácora por semana. Aparece al archivar la primera |

Los archivos `.user.md` son la memoria del autor: cuando dice cómo prefiere que se haga algo, el agente lo condensa ahí. Las reglas de cada uno están en su frontmatter.

## Formato OKF

[OKF](https://github.com/open-knowledge-format/open-knowledge-format) (v0.3) es un formato abierto de Google para que personas y agentes compartan conocimiento: Markdown con un bloque YAML arriba, un concepto por archivo, sin herramientas obligatorias. TUKU lo usa porque un vault en OKF lo entiende algo que nunca oyó hablar de TUKU.

Un campo es obligatorio, `type`, y dice qué clase de archivo es. Los nombres de campo van en inglés y el cuerpo, en castellano. Se declara en todo archivo que guarde conocimiento; los `AGENTS.md` y los `SKILL.md` quedan fuera. Los `type` de TUKU son el contrato con OKF y no se renombran; uno propio del autor no puede repetir uno de estos.

| `type` | Qué archivo | Se reconoce por |
| --- | --- | --- |
| `Logbook` | `AHORA.md` y todo lo de `bitacoras/` | Registros fechados, en orden de hora |
| `Todo` | `PENDIENTES.md` | Lo abierto, agrupado por horizonte |
| `Derived` | `ambitos/PENDIENTES-AMBITOS.md` | Archivos generados automáticamente desde fuentes canónicas |
| `Scope` | Los archivos de `ambitos/` | Un frente de la vida del autor |
| `Note` | Los archivos de `notas/` | Algo que no pertenece a un día |
| `Cadence` | Los `CADENCIAS.md` | Lo que vuelve |
| `Capacity` | Los `CAPACIDAD.md` | Lo que rinde un día, y lo que se va antes |
| `Config` | `reglas/config.tuku.md` | Lo que las automatizaciones necesitan saber |
| `Style Guide` | `LIBRO-DE-ESTILO.md` y los `reglas/*.user.md` | Las convenciones del vault y lo que el autor decide |

Un `Logbook` lleva además `status` (`draft` en `AHORA.md`, `stable` en una bitácora archivada); las bitácoras suman `from` y `to`, de lunes a domingo. Un `.user.md` lleva `editable: true`, `modified_time` (`null` hasta que se cambia) y `rules`.

### Tipos OKF propios

![Tipos propios](reglas/types.user.md)

## Configuración

Los valores que las automatizaciones necesitan saber de este vault. `window_days` es cuántos días hacia adelante lista `AHORA.md` y `archive_weeks` cuántas semanas completas conserva.

![Configuración](reglas/config.tuku.md)

## Uso de Markdown

TUKU escribe CommonMark con las tablas y el tachado de GFM, y tres extensiones de Obsidian: el callout (`> [!todo] Título`), la transclusión (`![[archivo.md#^ancla]]`) y el ancla de bloque (`^ancla`). Lo que más se equivoca:
1. **Un párrafo es una sola línea.** El editor la ajusta; un salto manual a mitad de párrafo lo rompe en dos.
2. **Una línea en blanco** antes y después de una lista, una tabla o un bloque de código.
3. **Enlace relativo, no wikilink.** `[texto](ruta/relativa.md)`, con la ruta relativa al archivo que lo contiene. La transclusión es el único wikilink admitido, y `tuku fix link` convierte los que se cuelen. La ruta de un ámbito la calcula `tuku` desde su nombre: nadie la escribe.
4. **Un `|` dentro de una celda se escribe `\|`.**
5. **Lo que lee una máquina está a la vista:** un campo `**Campo:** valor`, una tabla o un encabezado, sin comentarios HTML con significado.
6. **Obsidian muestra, `tuku` calcula.** Una vista que importa es texto que genera `tuku`, no un plugin como Dataview o Bases: desaparece al abrir el vault en otro editor.
