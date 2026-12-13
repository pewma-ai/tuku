# OKF v0.3, el Open Knowledge Format

> Resumen del estándar y de lo que importa a TUKU. Referencia externa, no normativa: lo que TUKU adopte se escribe en el [libro de estilo](../template/vanilla/LIBRO-DE-ESTILO.md) (capítulo Formato OKF). Leído el 2026-12-13 desde el [`SPEC.md`](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md).

**La versión vigente es v0.3.** El repositorio de Google ([GoogleCloudPlatform/open-knowledge-format](https://github.com/GoogleCloudPlatform/open-knowledge-format)) quedó deprecado el 2026-11-18 y el desarrollo sigue en [open-knowledge-format/open-knowledge-format](https://github.com/open-knowledge-format/open-knowledge-format). No tiene releases ni tags: la versión sale del encabezado del `SPEC.md`. Antes de 1.0 una versión menor puede romper compatibilidad.

## Qué es

Un directorio de archivos Markdown con frontmatter YAML, un concepto por archivo. Sin registro de esquemas, sin autoridad central, sin herramientas obligatorias: si se puede `cat` un archivo, se puede leer OKF. Su apuesta es que agentes y personas mantengan el mismo corpus, así que vuelve de primera clase cinco preguntas: de dónde sale (procedencia), cuánto se confía (confianza), si sigue vigente (frescura), si es la versión actual (ciclo de vida) y si el número se calculó como se dijo (atestación).

La coincidencia con TUKU es casi total: texto plano versionado como formato para personas y agentes.

## El estándar en una página

**Bundle.** Un árbol de directorios. Las rutas con `/` inicial parten de la raíz del bundle. Una raíz con `index.md` y frontmatter identifica el bundle dentro de un repo mayor.

**Qué es un concepto.** Un `.md` que no es reservado y cuyo frontmatter tiene un `type` no vacío. Un `.md` sin `type` (`README.md`, `AGENTS.md`, `SKILL.md`) no es concepto y no rompe nada. Lo que no termina en `.md` es un asset. Lo que empieza con `.` no es parte del bundle. Los symlinks que salen de la raíz no se siguen.

**Archivos reservados.** `index.md` (listado de un directorio, para descubrir antes de abrir) y `log.md` (historia de cambios por fecha ISO, el más nuevo primero, prosa, sin frontmatter). Nunca son conceptos.

**Frontmatter.** YAML 1.2, delimitado por `---`, sin claves duplicadas, sin tags YAML propios. Entre comillas lo que parezca número o booleano (`okf_version: "0.3"`). Quien modifica un archivo no reserializa valores que no cambió y conserva las claves que no conoce.

| Campo | Qué es |
| --- | --- |
| `type` | **Único obligatorio.** Clase del concepto. Vocabulario libre; un lector acepta tipos que no conoce |
| `title`, `description`, `tags` | Nombre, una frase, etiquetas |
| `resource` | URI del activo que el concepto describe |
| `sources` | Lista de materiales de los que deriva: `resource` obligatorio, y `id`, `title`, `author`, `usage_count`, `last_modified` opcionales |
| `generated` | `{ by, at }`: cómo se hizo el contenido actual. `at` es el último cambio significativo, no un retoque de formato |
| `verified` | Lista de `{ by, at }`: quién lo confirmó y cuándo. Un evento sin `by` y `at` se ignora |
| `status` | `draft`, `stable` (por omisión) o `deprecated`. Un valor desconocido no es `stable` |
| `superseded_by` | Ruta del concepto que reemplaza a uno `deprecated` |
| `stale_after` | Instante desde el cual hay que revisar el contenido. Vencido no es falso |
| `x-<productor>-<nombre>` | Claves propias. Solo este prefijo está garantizado contra futuras claves de OKF |

**Fechas.** Todo campo de tiempo es un `date-time` RFC 3339 con zona (`"2026-06-30T14:00:00Z"`) o una fecha sola (`"2026-06-30"`, el inicio de ese día en UTC). Un valor nulo, vacío o ausente es lo mismo.

**Actores.** `<productor>/<versión>` para agentes (`reference_agent/gemini-2.5-pro`) y `<esquema>:<id>` para el resto: `human:`, `team:`, `process:`. Los esquemas ajenos se tratan como no humanos.

**Niveles de confianza.** Un evento de `verified` es vigente si su `at` es igual o posterior a `generated.at`. Sin eventos vigentes, el concepto es *no verificado*; con eventos solo de actores no humanos, *confirmado por máquina*; con uno `human:`, *revisado por una persona*. Un `team:` no cuenta como persona. Si un agente reescribe lo que una persona revisó, el concepto deja de estar revisado hasta que la persona lo confirme otra vez. Los niveles orientan, no controlan acceso.

**Enlaces.** Solo `[texto](destino)` y los de referencia son enlaces. `[[wikilinks]]` no lo son. Un enlace es una relación sin tipo y dirigida, y el texto de alrededor dice de qué clase. Un destino con `/` parte de la raíz; cualquier otro parte del directorio del archivo que lo contiene. Ambas formas valen. Un enlace roto es válido: puede ser conocimiento que nadie escribió. Los campos que son rutas (`resource`, `sources[].resource`, `superseded_by`) cuentan como aristas del grafo del bundle, igual que los enlaces.

**Cuerpo.** CommonMark con tablas y notas al pie GFM. Una nota al pie cuyo rótulo es el `id` de un `sources` atribuye una afirmación a esa fuente, sin depender de la posición en la lista.

**`index.md` raíz.** Puede llevar `okf_version`, `title`, `description` (para que un agente elija entre bundles) y `license`. Quien regenera el índice conserva ese frontmatter. Se recomienda declarar `okf_version`.

**Retirar o mover un concepto.** Se conserva el archivo con `status: deprecated` y, si hay reemplazo, `superseded_by`. Al mover o renombrar, queda en la ruta vieja un concepto breve `deprecated` que apunta a la nueva.

**Conformidad.** Un bundle es conforme si cada frontmatter parsea como mapa YAML y los reservados cumplen su forma. Un lector nunca rechaza por falta de campos opcionales, `type` desconocido, claves desconocidas, enlaces rotos o falta de `index.md`.

**Atestación.** Los conceptos `Attested Computation` (`executor`, `attester`, `runtime`) verifican un valor ejecutándolo. Fuera del alcance de TUKU.

## Qué cambió de v0.2 a v0.3

| Cambio | Efecto |
| --- | --- |
| Una ruta sin `/` parte del directorio de su archivo | Rompe los v0.2 que la escribían desde la raíz. Fallback: probar desde la raíz si el bundle declara 0.2 o nada |
| Solo los eventos de `verified` vigentes dan el nivel de confianza | Un concepto puede bajar de nivel. Es el sentido seguro |
| Fechas: `date-time` con zona o fecha sola | v0.2 había exigido zona siempre; la fecha sola vuelve y vale UTC |
| `status` desconocido no es `stable` | Antes quedaba sin definir |
| `.md` sin `type` no es concepto | Antes quedaba sin definir |
| Nuevos | `superseded_by`, metadatos del bundle en el `index.md` raíz, prefijo `x-` para claves propias, forma general `<esquema>:<id>` con `team:` |

## Lo que toca a TUKU

**Ya calza.**
- **Un `type` por archivo:** el libro lo exige y [`doctor.py`](../src/tuku/doctor.py) lo valida. Los `type` de TUKU son los de su tabla (`Logbook`, `Todo`, `Derived`, `Scope`, `Note`, `Cadence`, `Capacity`, `Config`, `Style Guide`) y no hay que renombrarlos.
- **Archivos sin `type`:** los `AGENTS.md` y `SKILL.md` están fuera de OKF por la misma regla de §3.2.
- **Enlaces relativos desde el archivo:** el libro de estilo manda `[texto](ruta/relativa.md)` con la ruta relativa al archivo que lo contiene, que es exactamente la resolución de v0.3. Al archivar, TUKU recalcula las rutas de los registros que viajan a `bitacoras/`.
- **Enlaces rotos:** son válidos en OKF. TUKU los trata como defecto en `tuku doctor`, que es más estricto y está bien.
- **`status` en la bitácora:** `draft` en `AHORA.md` y `stable` en las archivadas son dos valores de su vocabulario.
- **`.obsidian/`:** empieza con punto, así que no es parte del bundle.
- **`modified_time: null` en los `.user.md`:** nulo equivale a ausente.

**Fricciones.**
- **Wikilinks.** En OKF `[[x]]` no es enlace. El libro ya los prohíbe salvo la transclusión de Obsidian, que OKF tampoco entiende. El corpus (Parte 2) y el reporte del [roadmap](roadmap.md) usan `[[wikilinks]]`: quien los envía los limpia, pero en el vault deben seguir siendo enlaces Markdown para que un lector OKF vea el grafo.
- **Claves sin prefijo.** `from`, `to`, `editable`, `modified_time` y `rules` no llevan `x-`. OKF solo garantiza no definir claves `x-`, así que una versión futura podría definir `from` o `to` por su cuenta. Hoy no chocan con nada. Decidir si se renombran o se asume el riesgo.
- **Callouts y anclas.** `> [!todo]` es una cita para OKF y `^ancla` es texto. El cuerpo sigue siendo legible, pero la spec pide no depender de más extensiones que GFM.
- **Sin `index.md` ni `okf_version`.** Un vault de TUKU no declara versión. Es opcional, pero un `index.md` raíz con `okf_version`, `title` y `description` haría al vault descubrible para un agente que ve varios bundles. `tuku context` ya cumple el papel de la divulgación progresiva.
- **`log.md` y las bitácoras.** Se parecen (historia por fecha, el más nuevo arriba), pero `log.md` es prosa sin frontmatter y las bitácoras son registros con hora, ámbito y clasificación. No se reemplazan.

**Qué conviene tomar** (propuestas; lo que se decida va al libro de estilo):
- **`generated` y `verified` para el principio 3.** Es el campo de mayor valor para TUKU: separa lo que escribió el autor (`human:<id>`), lo que propuso un agente (`<agente>/<modelo>`) y lo que emitió un comando (`process:tuku`). Aplica sobre todo a lo que el agente genera y el autor revisa, como el reporte por ámbito del Hito 2: si el agente lo reescribe después de la revisión, deja de estar revisado.
- **`sources` para lo derivado.** Un ámbito poblado o una nota destilada salen de registros concretos. `sources` dice de cuáles, con rutas que son aristas del grafo.
- **`status: deprecated` y `superseded_by` para archivar.** Resuelve la decisión abierta de [archivar una nota](borradores/README.md#decisiones-abiertas): la nota queda en `notas/`, ningún enlace se rompe y `tuku context` deja de ofrecerla. Para renombrar, la alternativa de OKF (dejar un concepto breve en la ruta vieja) compite con lo que hoy hace `scope rename` (reescribir los enlaces de todo el vault).
- **Prefijo `x-tuku-`** para los campos propios nuevos, en lugar de nombres sueltos.

**Qué no conviene tomar.** `resource` no aplica: los archivos de un vault son el activo y no describen uno externo. `usage_count` y `usage_window` son señales de catálogo de datos. `stale_after` en `AHORA.md` duplicaría `to`. `Attested Computation` sobra.

## Fuentes

- [Especificación, v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)
- [Anuncio de v0.2 y las señales de confianza](https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals)
- [Anuncio original del formato](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing)
