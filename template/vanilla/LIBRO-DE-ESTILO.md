---
type: "Style Guide"
description: "Cómo se escribe en el vault, con ejemplos."
---

# Libro de estilo

> [!note] Cómo leer este libro
> Reglas y ejemplos de este vault. Los dos primeros capítulos describen al autor; los demás explican cómo se organiza y escribe el contenido.

## El autor

> [!info] Sección de usuario
> Quién soy y cómo quiero que me hablen. Cámbialo cuando quieras, aquí o contándoselo a tu agente.

- **Quién soy:** (falta: mi nombre y a qué me dedico. Mientras tanto, el equipo no sabe de qué le hablo y las notas quedan sin firma.)
- **Mis frentes:** (falta: en qué se me va el tiempo. Mientras tanto, todo se guarda junto en `personal`.)
- **Cómo me hablan:** (falta: trato, largo y tecnicismos. Mientras tanto, de tú, breve y con palabras de todos los días.)
- **Cuánto intervienen:** (falta: qué avisarme, qué proponerme y qué temas no tocar. Mientras tanto, me avisan lo que vence y preguntan antes de proponer cambios.)
- **Mi gente:** (falta: a quiénes nombro seguido. Mientras tanto, preguntan quién es cuando un nombre se repite.)

## Capacidad y restricciones

> [!info] Sección de usuario
> Cuánto puedo hacer y cuándo. Con esto se arma un plan que quepa en mi vida.

- **Mi ritmo:** (falta: qué días trabajo y cuáles descanso, o mis turnos y cuándo es el próximo cambio. Mientras tanto, suponen lunes a viernes.)
- **Mis horas:** (falta: cuántas tengo de verdad y a qué hora rindo. Mientras tanto, el plan no sabe si cabe.)
- **Lo que ya está tomado:** (falta: traslados, hijos, reuniones fijas. Mientras tanto, el plan cuenta esas horas como libres.)
- **Lo intocable:** (falta: días u horas en que no quiero que me propongan nada. Mientras tanto, respetan solo mis días de descanso.)
- **Con qué cuento:** (falta: equipos, programas y ayuda de otros. Mientras tanto, preguntan antes de suponer que tengo algo.)

## AHORA

`AHORA.md` es el tablero diario del vault: concentra en un solo lugar lo que importa hoy y los días recientes.

- **Arriba (autogenerado):** el plan del período en curso, el período con tus **prioridades** y los pendientes inmediatos (hoy, atrasados y próximos días).
- **Prioridades:** los ámbitos priorizados para los días en curso, definidos en el frontmatter de `AHORA.md`. Las sugiere el estratega al planificar el período y tú las ajustas cuando quieras, con o sin el asistente; cada ámbito priorizado muestra ahí su foco.
- **Abajo (tuyo):** los días recientes con registros, editables a mano. Un día aparece solo cuando tiene registros; lo que registras queda respaldado en la bitácora del año (`reportes/bitacoras/AAAA.md`) y, pasadas algunas semanas, sale de `AHORA.md` ya archivado.

## Registro

Lo que pasa, día a día, en `AHORA.md`. Un hecho por línea, en pasado y primera persona, con su ámbito y, si fue en un momento preciso, su hora. Varios registros de un mismo día y ámbito pueden combinarse en uno con el rango de horas, `(09:10-11:40)`. La hora también puede ser vaga, `(tarde)`, cuando se cuenta sin instante exacto: `madrugada`, `mañana`, `mediodía`, `tarde` o `noche`.

> [!example] Ejemplo
> ## Lunes 10 de agosto
> - [personal](ambitos/personal/personal.md): **Señal:** pierdo ventas cuando una cotización enviada no recibe seguimiento a los dos días.
> - [personal](ambitos/personal/personal.md): (11:50) Le escribí a Gloria, de Importadora Andina, por los plazos de marzo.
> - [personal](ambitos/personal/personal.md): (09:40) Pagué en Previred las cotizaciones de Katia.

Un registro puede empezar con `**Señal:**` (algo que importa más allá de hoy y pide una acción) o `**Decisión:**` (una elección, con su razón).

## Pendientes

Un compromiso abierto, en infinitivo. Al cerrarlo queda tachado en `AHORA.md` con cómo terminó; si fue un error o duplicado, se borra sin dejar registro:

> [!example] Ejemplo
> - [personal](ambitos/personal/personal.md): (10:20) **Pendiente:** enviar la cotización a Colegio Los Robles
> - [personal](ambitos/personal/personal.md): (16:05) **Pendiente:** ~~enviar la cotización a Colegio Los Robles~~ se la envié por correo

`PENDIENTES.md` guarda todos los abiertos, cada uno con fecha exacta o un horizonte (`esta semana`, `próxima semana`, `fin de mes`, `más adelante`). Los de hoy, atrasados y próximos días se reflejan automáticamente arriba de `AHORA.md`:

> [!example] Ejemplo
> | Horizonte   | Vence            | Creado     | Autor            | Ámbito                                   | Detalle                                      |
> | ----------- | ---------------- | ---------- | ---------------- | ---------------------------------------- | -------------------------------------------- |
> | con fecha   | 2026-08-13 19:00 | 2026-08-10 | nombre-del-autor | [personal](ambitos/personal/personal.md) | asistir a la reunión de apoderados de Emilia |
> | esta semana |                  | 2026-08-10 | nombre-del-autor | [personal](ambitos/personal/personal.md) | confirmar a Gloria la mercadería de marzo    |

## Cadencias

Lo que vuelve cada cierto tiempo: el pago del día 10, la reunión de cada jueves. Se escribe como un capítulo de `CADENCIAS.md`, en la carpeta del ámbito al que pertenece (`ambitos/personal/CADENCIAS.md`), y cuando ese ámbito se archiva sus cadencias dejan de existir. Se crea con `tuku cadence create`. Su pendiente se abre solo, con tu primer mensaje del día en que entra en la ventana de próximos días. `Emitida hasta` dice hasta dónde ya se hizo: lo escribe `tuku`, que no abre nada hacia atrás.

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

Las que llevan fecha admiten la hora al final (`cada lunes a las 12:00`), y su pendiente vence a esa hora.

Un día que el mes no tiene cae en su último día (el 31 en febrero es el 28).

## Nota

Una idea o un dato que vale más allá de un día, en su propio archivo de `notas/`. Al crearla queda un registro en `AHORA.md`, y cuando deja de estar vigente se archiva en `notas/ARCHIVADOS/` sin perder historia ni romper enlaces. `## Ver además` conecta la nota con otras relacionadas y con su ámbito, como en un Zettelkasten: cada enlace explica por qué sirve seguirlo, y solo se omite cuando aún no hay nada que enlazar. Su frontmatter guarda los metadatos (como alias, ámbito y autor) para facilitar la búsqueda.

> [!example] Ejemplo
> `notas/plazos-de-importadora-andina.md`, con su ámbito `personal`:
>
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

Un frente con identidad propia: una carpeta en `ambitos/` con su página, como `ambitos/personal/personal.md`. Todo cae en `personal` hasta que existan otros; los ámbitos nacen de forma orgánica a medida que un tema o proyecto se repite, por lo que tanto tú como el asistente están atentos para crear uno nuevo cuando hace falta. La página tiene arriba tu texto y resúmenes cerrados (`## Resumen reciente`, `## Histórico`), y abajo las secciones que se actualizan solas: `## Últimas 20 actividades` (las más recientes de `AHORA.md` y del histórico) y `## Actividad reciente` (el resto de los últimos días del histórico).

En su frontmatter, cada ámbito puede llevar su **foco** (meta actual propia, en una frase breve; cambiarlo no altera las prioridades de [AHORA](#ahora)) y su **estado** (vacío, `permanente`, `activo` o `pausado`; `permanente` es para temas siempre prendidos, como salud o hijos). Ambos se reflejan en `RESUMEN-AMBITOS.md`.

## Reporte

Cada reporte vive en `reportes/<tipo>/` ([reglas](reportes/AGENTS.md)). Al empezar un período, el estratega abre el archivo en `reportes/periodos/` con el capítulo `Plan` (intención del período, lo que no entra y señales a vigilar) y deja un pendiente para que lo revises. Al cerrar el período, el contralor completa el mismo archivo con los resultados.

Lo que aún espera al agente dice `Por redactar.`.

## Los agentes

El equipo que atiende el vault, con la carita que firma lo que cada uno escribe. Quién es cada uno y cómo se le habla está en la [guía de agentes](tuku/agents/GUIA_DE_AGENTES.md). El más importante es el ⚡️ ASISTENTE, que actualiza el `AHORA.md` y los pendientes, y el 🛠️ CUÑADO, que maneja tus skills personales (por eso contrataste a la familia).

## Comando tuku

`tuku` es la herramienta de línea de comandos que mantiene el formato, los enlaces, el respaldo anual y las vistas derivadas del vault. Los agentes la usan por debajo, y tú puedes ejecutarla directo desde la terminal cuando prefieras hacerlo a mano. Cualquier subcomando acepta `-h` para ver su ayuda completa.

```bash
# Registrar un hecho del día
tuku entry create --scope personal --body "Llamé al seguro por la póliza"

# Abrir un pendiente (también existen close, update y delete)
tuku todo open --scope personal --horizon "esta semana" --body "cotizar seguro de salud"

# Crear un ámbito o actualizar su foco y keywords
tuku scope create proyecto --parent personal
tuku scope update personal --focus "Cerrar cotización de seguro y trámites pendientes"

# Regenerar vistas tras editar a mano y revisar salud del vault
tuku regenerate
tuku doctor
```

## Vistas derivadas

Archivos y bloques que `tuku` reconstruye solos a partir de tu contenido para darte contexto rápido sin mantener copias a mano (no conviene editarlos directamente):

- [index.md](index.md): mapa general del vault con accesos a la operación diaria, ámbitos activos, notas, reportes, agentes y reglas.
- [ambitos/RESUMEN-AMBITOS.md](ambitos/RESUMEN-AMBITOS.md): vista panorámica de cada ámbito con su estado, foco y pendientes abiertos.
- `notas/index.md`: índice navegable de todas las notas del vault.
- **Encabezado de [AHORA.md](AHORA.md):** junta el plan del período, tus prioridades y los pendientes inmediatos.
- **Secciones inferiores de cada ámbito:** notas relacionadas, `## Últimas 20 actividades` y `## Actividad reciente`.
- `reportes/bitacoras/` (`AAAA.md`): histórico anual de solo lectura que respalda los días registrados en [AHORA.md](AHORA.md).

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
periods: [semana laboral, fin de semana, vacaciones]   # los períodos que vives; AHORA.md dice en cuál estás
period_starts: {semana laboral: lunes, fin de semana: sábado}   # qué día empieza cada uno, si el ritmo es semanal
```
