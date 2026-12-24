---
type: "Style Guide"
description: "Cómo se escribe en el vault, con ejemplos."
---

# Libro de estilo

> [!info] Cómo leer este libro
> Dice cómo se escribe este vault, y cada regla trae su ejemplo. Los dos primeros capítulos son del usuario: quién es y qué puede hacer. Siguen los capítulos de lo que se escribe (registro, pendiente, cadencia, nota, ámbito y reporte), `Sin decidir` guarda lo que aún no se resuelve y `Valores` fija lo que usan `tuku` y el agente. El formato lo pone `tuku`, que escribe el vault, y `tuku doctor` corrige lo que no calce.

## El autor

#todo: personalizar este capítulo

Entrevista al usuario para escribir este capítulo, que dice quién es y cuánto quiere que intervenga el agente. Escribe sus respuestas aquí, con sus palabras y en su voz, en lugar de este texto guía, y borra la línea `#todo:`. Pregunta, una cosa por vez:

- quién es y a qué se dedica;
- cómo habla (tuteo, voseo o formal) y con qué voz se escribe su vault;
- cuánto quiere que intervenga el agente y en qué temas;
- sus frentes principales, los que ocupan su tiempo (por ejemplo un trabajo, un proyecto propio y su vida personal). De sus respuestas, propón los primeros ámbitos a crear, con un nombre corto en minúsculas cada uno, y con su sí créalos con `tuku scope create`. Los demás nacen después, cuando un nombre se repita en los registros.

## Capacidad y restricciones

#todo: personalizar este capítulo

Entrevista al usuario para escribir este capítulo, que dice qué puede hacer y qué le limita: es lo que el agente consulta para planificar. Escribe sus respuestas aquí, con sus palabras, en lugar de este texto guía, y borra la línea `#todo:`. Pregunta, una cosa por vez:

- su ritmo: qué períodos vive (como turno y descanso), cuándo empiezan y terminan, y si hay variaciones. Si cambian los `periods` de `Valores`, se ajustan con `tuku agents stylebook set-periods`;
- cuántas horas reales tiene en cada período, en qué horario y en qué días no;
- qué le consume tiempo fijo (un rol, un traslado, los hijos) y cuánto;
- qué días o bloques son intocables y para qué tipo de tareas;
- qué recursos tiene (equipo, herramientas, suscripciones) y qué le falta.

Lo que el usuario corrige después se agrega como una línea con su fecha, por ejemplo `(regla 2026-11-13)`.

## Registro

Lo que pasa, día a día, en `AHORA.md`. Un hecho por línea, en pasado y primera persona, con su ámbito y, si fue en un momento preciso, su hora. Lo escribe `tuku entry create`. Varios registros de un mismo día y ámbito se combinan en uno con `tuku entry merge`, que pone como hora el rango entre el primero y el último, `(09:10-11:40)`. La hora puede ser vaga, `(tarde)`, cuando se cuenta sin instante: `madrugada`, `mañana`, `mediodía`, `tarde` o `noche`. Los de un día entero se escriben de una vez con `tuku entry create --table`.

`AHORA.md` es tuyo y lo puedes editar a mano. Cada comando que escribe copia el día que cambió a `reportes/bitacoras/AAAA.md`, la bitácora del año, con `## Mes`, `### AAAA-MM-DD` y debajo los registros iguales a los de `AHORA.md`. Esa bitácora es de `tuku`: queda de solo lectura y `tuku doctor archive` avisa si alguien la editó. Un día sale de `AHORA.md` pasadas `archive_weeks` semanas, ya guardado.

> [!example] Ejemplo
> ## Lunes 10 de agosto
> - [personal](ambitos/personal/personal.md): **Señal:** pierdo ventas cuando una cotización enviada no recibe seguimiento a los dos días.
> - [personal](ambitos/personal/personal.md): (11:50) Le escribí a Gloria, de Importadora Andina, por los plazos de marzo.
> - [personal](ambitos/personal/personal.md): (09:40) Pagué en Previred las cotizaciones de Katia.

Un registro puede empezar con `**Señal:**` (algo que importa más allá de hoy y pide una acción) o `**Decisión:**` (una elección, con su razón).

## Pendientes

Un compromiso abierto, en infinitivo. Lo abre `tuku todo open` y lo cierra `tuku todo close`, que tacha el texto y agrega cómo terminó:

> [!example] Ejemplo
> - [personal](ambitos/personal/personal.md): (10:20) **Pendiente:** enviar la cotización a Colegio Los Robles
> - [personal](ambitos/personal/personal.md): (16:05) **Pendiente:** ~~enviar la cotización a Colegio Los Robles~~ se la envié por correo

`PENDIENTES.md` guarda los abiertos, con su fecha o su horizonte (`esta semana`, `próxima semana`, `fin de mes`, `más adelante`). Arriba de `AHORA.md` aparecen, plegado, el `Plan` del período en curso (una transclusión del capítulo `Plan` del reporte `reportes/periodos/AAAA-MM-DD_AAAA-MM-DD_<período>.md` más reciente, si existe), el período actual (`Estoy en <período>`, si `period` está en el frontmatter, con los ámbitos que liste `x-tuku-focus-scopes` en el mismo frontmatter, cada uno con su foco), los `Pendientes de hoy: ¡A por ello!`, los `Pendientes atrasados` y los `Pendientes de los próximos 7 días`; un día aparece en `AHORA.md` solo cuando tiene registros:

> [!example] Ejemplo
> | Horizonte   | Vence            | Creado     | Autor            | Ámbito                                   | Detalle                                      |
> | ----------- | ---------------- | ---------- | ---------------- | ---------------------------------------- | -------------------------------------------- |
> | con fecha   | 2026-08-13 19:00 | 2026-08-10 | nombre-del-autor | [personal](ambitos/personal/personal.md) | asistir a la reunión de apoderados de Emilia |
> | esta semana |                  | 2026-08-10 | nombre-del-autor | [personal](ambitos/personal/personal.md) | confirmar a Gloria la mercadería de marzo    |

## Cadencias

Lo que vuelve cada cierto tiempo: el pago del día 10, la reunión de cada jueves. Se escribe como un capítulo de `CADENCIAS.md`, en la carpeta del ámbito al que pertenece (`ambitos/personal/CADENCIAS.md`), y cuando ese ámbito se archiva en `ambitos/ARCHIVADOS/` sus cadencias dejan de existir. El conserje abre su pendiente con fecha cuando el día entra en la ventana de `window_days`, y deja en `Emitida hasta` hasta dónde ya lo hizo, y ese campo lo escribe solo él; no abre nada hacia atrás.

> [!example] Ejemplo
> ```markdown
> ---
> type: Cadences
> scope: personal
> description: "Lo que vuelve en personal."
> ---
>
> ## 1. Gastos comunes
>
> **Cuándo:** el día 10 de cada mes
> **Emite:** pendiente con fecha
> **Texto:** pagar los gastos comunes y enviar el comprobante
> **Emitida hasta:** 2026-09-11
>
> ### Procedimiento
> El comprobante está pagado en el portal y enviado el mismo día.
>
> ### Historia
> - 2026-08-09: dos veces quedó sin enviar y hubo cobro duplicado.
> ```

`Cuándo`, `Emite` y `Texto` los lee la máquina. `Texto` es el pendiente tal cual, en infinitivo; el día va en la fecha, no en el texto. `Hasta` (opcional) pone fin a una cadencia temporal. `Procedimiento` dice cómo se ve lo hecho y `Historia` guarda lo aprendido, con fecha. `Cuándo` admite estas formas:

- `el día 10 de cada mes`, con `, de marzo a diciembre` si es solo parte del año.
- `el día 10 de abril, junio y noviembre`, o `el día 26 de octubre` si es anual.
- `cada jueves`.
- `del día 31 al día 4 de cada mes`: el pendiente se abre el 31 y vence el 4.
- `al entrar en vacaciones`: cuando empieza ese período (uno de `periods` en `Valores`), vence el día en que empieza. Con `, el jueves del período` vence el primer jueves desde que empieza, el mismo día si empieza en jueves.

Un día que el mes no tiene cae en su último día (el 31 en febrero es el 28).

## Nota

Una idea o un dato que vale más allá de un día, en su propio archivo de `notas/`. Lo escribe `tuku note create`, que deja además un registro del día. Cuando una nota deja de estar vigente, `tuku note archive` la mueve a `notas/ARCHIVADOS/`, marca `status: deprecated` (y `superseded_by` si otra la reemplaza) en su frontmatter y recalcula todos los enlaces del vault. `## Ver además` conecta la nota con las que se relacionan y con su ámbito, como en un Zettelkasten: dice lo que el texto no dice por sí solo, cada enlace lleva el motivo que lo hace útil, y solo falta cuando todavía no hay nada que enlazar; un nombre con que se la nombra de otra forma va en `aliases`. `scope` (solo si la nota tiene ámbito) y `author` (el de `Valores`, si lo hay) van en el frontmatter para que un agente pueda filtrar por ellos.

> [!example] Ejemplo
> `notas/plazos-de-importadora-andina.md`, con su ámbito `personal`:
> - `---`
> - `type: Note`
> - `aliases: [Gloria]`
> - `scope: personal`
> - `author: nombre-del-autor`
> - `created: 2026-08-10`
> - `updated: 2026-08-10`
> - `---`
> - `# Plazos de Importadora Andina`
> - `Gloria pide confirmar en agosto la mercadería de marzo.`
> - `## Ver además`
> - `* [personal](../ambitos/personal/personal.md): Gloria es la proveedora de la que depende el negocio.`
>
> Y en `AHORA.md`, el registro: `- [personal](ambitos/personal/personal.md): (16:00) Escribí la nota [plazos-de-importadora-andina](notas/plazos-de-importadora-andina.md)`

## Ámbito

Un frente con identidad propia: una carpeta de `ambitos/` con su página, como `ambitos/personal/personal.md`. Todo cae en `personal` hasta que haya otros. La página tiene arriba el texto del usuario y abajo lo que escribe `tuku`. En su frontmatter puede llevar `x-tuku-focus` (meta o foco actual, una frase de hasta 30 palabras; se fija con `tuku scope update NOMBRE --focus "frase"`, que también lo lista en `x-tuku-focus-scopes` de `AHORA.md`) y `x-tuku-status` (estado operativo con vocabulario controlado: `activo`, `en espera` o `pausado`; el agente puede proponer cambiarlo en hitos de cambio de fase y el usuario ratifica). Ambos se muestran en `RESUMEN-AMBITOS.md`, y el foco de los ámbitos que lista `x-tuku-focus-scopes` en `AHORA.md` aparece en su callout de período. Los crea, mueve y renombra `tuku scope`. La página de un ámbito muestra, bajo `## Esta semana`, los días que `AHORA.md` aún tiene, y bajo `## Actividad reciente` lo de sus últimos `scope_days` días, que `tuku` saca de `reportes/bitacoras/`. Lo anterior es resumen que escribe el agente en las secciones de arriba (`## Resumen reciente`, `## Histórico`), un resumen por mes cerrado que no se reescribe.

## Reporte

Cada reporte vive en `reportes/<tipo>/` ([reglas](reportes/AGENTS.md)). El contralor cierra cada período con un reporte, un archivo de `reportes/periodos/` con el nombre `AAAA-MM-DD_AAAA-MM-DD_<período>.md` (las fechas son el día en que el período empezó y el día en que terminó) y `type: Report`. Lo redacta el contralor con juicio, siguiendo `tuku/agents/contralor/skills/reporte/template_reporte.md`: ningún comando lo escribe. El archivo lo abre `tuku agents plan` al empezar el período, con el capítulo `Plan`: la intención del período, lo que no entra y las señales a vigilar. Al cerrar, el contralor agrega al mismo archivo el resto de los capítulos que pide la plantilla.

Lo que aún espera al agente dice `Por redactar.`. Al escribir el plan queda un pendiente para que lo revises.

## Los agentes

El equipo que atiende el vault, con la carita que firma lo que cada uno escribe. Quién es cada uno y cómo se le habla está en la [guía de agentes](tuku/agents/GUIA_DE_AGENTES.md).

| Carita | Agente |
| --- | --- |
| ⚡️ | asistente |
| 🧹 | conserje |
| 📊 | contralor |
| 🔭 | estratega |
| 🪶 | escriba |
| 🛠️ | cuñado |

## Sin decidir

- Los tipos de nota, y las personas.

## Valores

Lo que `tuku` y el agente usan por defecto. Cámbialos si quieres otro ritmo; `tuku doctor` revisa que se puedan leer.

```yaml
scope_default: personal          # dónde cae lo que no nombra otro ámbito
# author: nombre-del-autor       # reemplaza por el nombre del autor y quita el primer #: firma cada nota que crea `tuku`
context_since_days: 2            # cuántos días atrás lee `tuku context`
window_days: 7                   # cuántos días adelante muestra AHORA.md
archive_weeks: 2                 # semanas que conserva AHORA.md; antes ya se copiaron a reportes/bitacoras/
scope_days: 30                   # días que muestra la página de un ámbito en Actividad reciente
date_format: MMM/DD              # cómo se ven las fechas en las vistas
horizons: [esta semana, próxima semana, fin de mes, más adelante]
scope_suggestion: {mentions: 2, days: 7}   # cuándo sugerir un ámbito nuevo
day_starts: "06:00"                # desde qué hora cuenta el día nuevo para el equipo de agentes
periods: [semana laboral, fin de semana]   # los períodos que el estratega marca en AHORA.md; el ritmo va en Capacidad y restricciones
```
