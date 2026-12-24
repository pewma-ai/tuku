# Desarrollo de TUKU: Método y Guía Operativa

Guía de trabajo para agentes y colaboradores. Este repositorio contiene el motor de TUKU en Python; el vault del autor vive en su propio directorio, lleva en `tuku/` una copia del motor y es lo que este crea y asiste.

Las reglas del workspace (alcance, worktrees como hermanos, sesiones de trabajo) viven en [`../AGENTS.md`](../AGENTS.md) y se leen antes que esta guía.

## Principios de trabajo con el autor

- **Deliberar antes de escribir:** Separar el diseño de la ejecución. Durante discusiones conceptuales no se modifican archivos. La edición se realiza tras acordar la solución o por instrucción explícita.
- **Entrada por voz y dictado:** Las instrucciones del autor suelen llegar por dictado (audio a texto), con frases entrecortadas o autocorrecciones. Se debe interpretar la intención de fondo directamente, sin exigir reformulaciones ni detenerse en la sintaxis hablada.
- **Comunicación concisa y directa:** Respuestas breves, sin voseo, sin explicaciones obvias ni disculpas vacías. Reportar los cambios indicando el enlace al archivo y el resultado concreto. No repetir en el chat lo que ya quedó plasmado en el código o documento.
- **Una sola fuente de verdad (cero duplicación):** La información vive en un solo lugar. Si un dato se necesita en dos sitios, se enlaza o se transcluye. Nunca se copian tablas normativas, códigos ni contratos entre documentos.

## Dónde vive cada cosa

| Directorio | Qué contiene | Naturaleza |
|---|---|---|
| [`docs/`](docs/README.md) | Brief, principios, glosario, la [spec del comando](docs/tuku.md), guías de instalación y actualización, y tutoriales. Viaja al vault como `tuku/docs/` | Fundacional y producto |
| [`devel/`](devel/roadmap.md) | [Roadmap](devel/roadmap.md) por hitos, entorno y [borradores](devel/borradores/README.md) de diseño | Planificación |
| [`template/`](template/README.md) | Estructuras Markdown iniciales que se siembran en un nuevo vault | Producto |
| [`src`](src) | Código fuente del paquete Python `tuku`. Viaja al vault como `tuku/src/` | Implementación |
| [`instalar/`](instalar) | Los scripts que traen el instalador con `curl` o PowerShell | Producto |
| [`sitio/`](sitio/construir.py) | El sitio público, generado desde `README.md`, sus páginas en `sitio/`, `docs/`, el libro de estilo y la guía de agentes. Se revisa con `uv run sitio/construir.py --serve`; [el workflow](.github/workflows/sitio.yml) lo publica con la variable `PUBLICAR_SITIO` en `true` | Publicación |
| [`corpus/`](corpus/README.md) | Dictados de referencia reales y ficticios para pruebas de proceso | Datos |
| [`tests/`](tests/README.md) | Unitarios en memoria, el tutorial como test de integración y las pruebas que viajan al vault (`vault/`) | Verificación |
| `playground/` | Entornos de prueba efímeros generados por los tests (ignorado por git) | Descartable |

Desde el 2026-12-13 TUKU se construye desde el uso: el autor traspasa su vault a tuku-jpgil, dicta las reglas que descubre, y este repo las incorpora. El uso manda. El [libro de estilo](template/vanilla/LIBRO-DE-ESTILO.md) dice qué se escribe en el vault, `tuku … -h` dice qué hace cada comando, y [`docs/tuku.md`](docs/tuku.md) es referencia débil hasta que se reescriba en retrospectiva.

Lo construido hasta ese día (epics, escenarios, `devel/VAULT/` y el diario anterior) está en el tag `pre-tuku-jpg`, con un checkout en `../tuku-pre-jpg/`. Se lee para sacar ideas, no se sigue:

```bash
git worktree add --detach ../tuku-pre-jpg pre-tuku-jpg
```

## Cómo llega a un vault

| Paso | Módulo | Qué hace |
|---|---|---|
| Armar | [`_dist.py`](src/tuku/_dist.py) | Junta `template/vanilla/` con `tuku/` (`src/`, `docs/`, `tests/vault/`, `pyproject.toml`, `uv.lock`) |
| Instalar | [`install.py`](src/tuku/install.py) | Guarda el original en `~/.tuku/originales/<versión>/`, crea el vault y deja el [lanzador](src/tuku/launcher.py) |
| Actualizar | [`update.py`](src/tuku/update.py) | Compara original, vault y versión nueva, respalda y aplica lo que no choca |
| Revisar | [`doctor.py`](src/tuku/doctor.py) | `doctor src` compara `tuku/src/` con el original y `doctor tests` corre `tuku/tests/` |

Las guías que sigue el agente son [instalar](docs/guias/instalar.md) y [actualizar](docs/guias/actualizar.md). Cuatro cuidados:

- **Un push a `devel` publica.** El canal `unstable` es el estado actual de la rama.
- **Un vault instalado corre su propio código.** Un cambio en `src/` le llega cuando se actualiza, también a `tuku-jpgil`.
- **`template/`, `docs/` y `src/` son producto.** Lo que se agrega en ellos viaja a cada vault.
- **Un archivo nuevo con datos del autor** se agrega a `AUTHOR_DATA` en [`update.py`](src/tuku/update.py), para que una actualización lo deje como está.

### Vaults de simulación

`../tuku-pyme/` y `../tuku-faena/` son vaults de juego, hermanos de este repo. Son repositorios git: lo que se va construyendo se versiona con commit, y se rehacen borrando todo salvo `.git` y lo que empieza con `_`, para luego sembrarlos (`uv run python -m tuku.install` pide una carpeta vacía: se siembra en una nueva y se mueve su contenido). La historia queda en git aunque el vault se rehaga. Cada uno simula a un perfil del [corpus](corpus/README.md) ([pyme](corpus/referencia/referencia-pyme.md), [faena](corpus/referencia/referencia-faena.md)): el dictado de su Parte 1 se entrega a `tuku` y al agente como lo haría el autor, y la Parte 2 dice qué debió quedar escrito.

Todo lo que empieza con `_` en esos directorios (`_notas_devel/`) es del desarrollo: nunca se borra, porque al rehacer un vault se borra el resto, y el agente del vault nunca lo lee, porque contaminaría la simulación. Lo dice el `AGENTS.md` de cada vault de simulación. Lo que el juego descubre no se queda en el vault: una regla va al [libro de estilo](template/vanilla/LIBRO-DE-ESTILO.md) o al CLI, y un recorrido que vale la pena repetir se vuelve un capítulo del tutorial. Se distinguen de [`playground/`](playground/README.md), que son corridas de los tests dentro del repo, y de tuku-jpgil, que es el vault real del autor.

### Artefactos, libro y código

Antes de cambiar un artefacto del vault, esta tabla dice qué más se toca. La plantilla es `template/vanilla/<la misma ruta>`, que `python -m tuku._dist` arma junto con `tuku/` en el árbol que se entrega a un vault. Un archivo derivado se cambia en su función constructora, nunca solo en disco.

| Artefacto | Capítulo del libro | Módulos | Lo escriben |
|---|---|---|---|
| `AHORA.md` y `reportes/bitacoras/` | Registro, AHORA.md y las bitácoras | [`entry.py`](src/tuku/entry.py), [`ahora.py`](src/tuku/ahora.py), [`archive.py`](src/tuku/archive.py), [`regenerate.py`](src/tuku/regenerate.py) | `tuku entry create`; el archivado, cualquier comando que escribe; la ventana de pendientes, `tuku regenerate` (tema `todo`) |
| `PENDIENTES.md` | Pendiente | [`todo.py`](src/tuku/todo.py) | `tuku todo open`, `tuku todo close` |
| `ambitos/RESUMEN-AMBITOS.md` | Pendiente, Ámbito | [`regenerate.py`](src/tuku/regenerate.py) | `tuku regenerate` (tema `todo`) |
| `ambitos/<nombre>/<nombre>.md` | Ámbito | [`scope.py`](src/tuku/scope.py), [`link.py`](src/tuku/link.py) | `tuku scope create`, `tuku scope rename`; la actividad, `tuku regenerate` (tema `scope`) |
| `LIBRO-DE-ESTILO.md` | todos, con ejemplos; `El autor` arriba y `Valores` al final | [`config.py`](src/tuku/config.py) (los `Valores`), [`lint.py`](src/tuku/lint.py) (sus clasificaciones) | el autor; `tuku doctor` revisa el vault contra él y que `Valores` sea YAML válido, y `tuku doctor stylebook` avisa los capítulos con `#todo:` bajo el título y los capítulos y valores del template que le faltan, con su texto, para que el agente del vault los incorpore |
| `AGENTS.md`, `ambitos/AGENTS.md`, `notas/AGENTS.md`, `tuku/agents/` | — | [`doctor.py`](src/tuku/doctor.py) | el autor; `tuku doctor` revisa que los comandos que nombra existan |
| `index.md`, `notas/index.md`, `log.md` | — | [`init.py`](src/tuku/init.py), [`index.py`](src/tuku/index.py) | la instalación siembra `log.md`; `tuku regenerate` rehace los dos `index.md` |

El template es el vault de simulación `tuku-pyme` recién instalado ([`template/README.md`](template/README.md#el-estado-cero)). El libro es autocontenido: no hay `reglas/`, y [`config.py`](src/tuku/config.py) lee los `Valores` del libro, con los de fábrica para lo que falte. Las notas, las cadencias y la capacidad siguen en el código, sin template.

## El ciclo de desarrollo e iteraciones

1. **El tutorial guía:** cada capacidad nueva se abre escribiendo el capítulo que se le promete al autor, y ese capítulo es su test de integración. Se construye de lo determinista a lo agéntico, de lo simple a lo complejo, y del caso feliz a los casos borde.
2. **Idempotencia:** toda operación sobre el vault da un delta vacío en su segunda corrida.
3. **Registro obligatorio de sesión:** Toda sesión de trabajo inicia leyendo la última sesión de `tuku` y finaliza actualizándola en [`../work_sessions/`](../work_sessions/AGENTS.md), según [`../AGENTS.md`](../AGENTS.md). Se registran las decisiones del autor, el trabajo verificado, los pendientes y el estado de la suite de pruebas. Las decisiones que quedan en el chat se pierden.
4. **Decisiones abiertas:** Lo que el diseño todavía no decide vive en una sola lista, [Decisiones abiertas](devel/borradores/README.md#decisiones-abiertas), y se lee al iniciar la sesión junto con la última iteración. Lo que el uso decide se escribe en el libro de estilo o en el CLI y sale de la lista.

## Reglas de implementación (`src/`)

- **Principio 1 (soberanía y offline):** Todo comando de TUKU opera localmente sobre archivos Markdown, y su ayuda dice qué archivos toca y cómo, con precisión para hacerlo con un editor ([`docs/tuku.md`](docs/tuku.md)). Si una función solo es operable mediante el software, viola el principio 1.
- **Contrato de CLI ([`docs/tuku.md`](docs/tuku.md)):** Los códigos de salida son contrato y viven en su tabla. Toda salida de error o rechazo debe nombrar explícitamente el defecto y la acción correctiva sugerida. Una sola salida en prosa humana (sin flags como `--json`).
- **Tres capas, y `tuku/cli/` es solo la de arriba.** El núcleo son funciones puras de texto a texto, sin disco, y es donde vive la lógica: `entry.add`, `todo.abrir`, `note.lint`. Encima, un caso de uso por comando en el módulo de su noun (`entry.add_al_vault`, `todo.cerrar_en_vault`, `note.crear_con_constancia`), que lee el vault, llama a su planner (`todo.plan_open`, `entry.plan_add`, `note.plan_create`) y entrega lo que decidió al ejecutor único [`plan.apply`](src/tuku/plan.py), que escribe solo lo que difiere, regenera lo derivado y devuelve un [`Resultado`](src/tuku/resultado.py). El planner es una función pura: recibe lo leído (`State`) y el instante (`now`), y devuelve un `Change` (los textos nuevos por ruta, el mensaje y los avisos) o el rechazo, así que sus reglas se prueban sobre texto, sin vault. Arriba del todo, [`tuku/cli/`](src/tuku/cli), un módulo por noun: argparse y la traducción de ese `Resultado` a texto y código de salida, nada más. Una regla del sistema que termine dentro de un `_cmd_*` está en la capa equivocada, y la señal es que solo se puede probar con un escenario E2E. El núcleo puro de cada noun puede vivir en su propio módulo (`todo_core`, `scope_tree`), que el módulo del noun reexporta. El reloj se lee una sola vez, en [`cli.main`](src/tuku/cli/__init__.py), y baja como `now` hasta el caso de uso: ningún otro módulo llama a `date.today()` ni a `datetime.now()`.
- **Código en inglés:** identificadores, docstrings y comentarios del código nuevo van en inglés, sin mezclar castellano. Los mensajes que ve quien invoca `tuku` y los `.md` siguen en español. Lo existente no se renombra salvo que cambie por otra razón.
- **Centralización de lecturas:** Ningún comando lee archivos de configuración o reglas por su cuenta. Toda lectura de los `Valores` y las clasificaciones de `LIBRO-DE-ESTILO.md` se delega a [`src/tuku/config.py`](src/tuku/config.py).
- **Markdown:** Todo lo que se escribe en el vault sigue el capítulo Uso de Markdown del [libro de estilo](template/vanilla/LIBRO-DE-ESTILO.md): el dialecto admitido y los datos de máquina en estructura visible (nunca en comentarios HTML). Regla interna: cualquier callout generado por `tuku` parte con un comentario HTML `<!-- Autogenerado desde <origen> -->` para indicar al lector dónde editar la fuente.

## Verificación y pruebas (`tests/`)

Las reglas de los tests, el lenguaje de los escenarios y cómo se corre la suite viven en [`tests/AGENTS.md`](tests/AGENTS.md).

El sitio lo construye y publica [el workflow](.github/workflows/sitio.yml): tras el push el trabajo está terminado, sin esperar ni revisar la publicación.

### Modelo de los tutoriales con agente

El arnés ([`tests/tutorial/scripts/agente.py`](tests/tutorial/scripts/agente.py)) corre un capítulo con el agente que diga el entorno, y por diseño corre barato: modelo mínimo y esfuerzo `low`, porque un `AGENTS.md` que solo funciona con el modelo más caro no cumple lo que promete. Haiku entra en ese rango (`BARATOS` lo reconoce):

```bash
TUKU_AGENTE=claude TUKU_AGENTE_MODELO=claude-haiku-5-5 uv run python tests/tutorial/scripts/test-tui.py tutorial-pyme 1-8
```

`tutorial-pyme` corre [`docs/tutorial-pyme/`](docs/tutorial-pyme/README.md): el capítulo 1 parte de su `vault-inicial/` y cada capítulo del vault del anterior, archivado en `playground/011-NN-…/`. Con `--listar` muestra los pasos sin correr nada, y `tutorial` sin sufijo corre el de `docs/tutorial/`. [`recorrido.sh`](docs/tutorial-pyme/recorrido.sh) hace el recorrido de pyme sin agente, con los comandos que el agente debería correr: `docs/tutorial-pyme/recorrido.sh ../pyme-replica`.

- Sin `TUKU_AGENTE_MODELO` el arnés le pregunta al CLI cuál es su modelo más barato y usa ese.
- `TUKU_AGENTE_ESFUERZO` sube el esfuerzo cuando lo que se mide es el techo.
- **La medición es CUMPLE, PARCIAL o ERROR**, por chequeo y por capítulo (el peor de sus chequeos). PARCIAL es lo que el evaluador da por DISCUTIBLE: se aparta de lo esperado sin dañar el vault, y se ve con `~`. Solo un ERROR hace fallar el comando (código 2).
- **Tutorial antiguo reescrito (`tutorial`, 2026-12-14):** con Haiku cumplen 1 a 3, y 4, 8, 9 y 10 salen PARCIAL; 5 a 7 fallan por conducta del modelo. Con Sonnet, 5 sale PARCIAL, 6 CUMPLE y 7 PARCIAL: lo que falla con Haiku es el modelo, no las reglas del `AGENTS.md`.
- **Corrida con Haiku (2026-12-14), capítulos 1 a 6 de pyme, medida antes con CUMPLE o NO CUMPLE:** pasan 1, 3, 5 y 6. Fallan 2 y 4, y los dos son del modelo: en el 2 reescribió el dictado («como todos los lunes» se perdió) y registró dos `**Señal:**` donde el capítulo espera una; en el 4 abrió el ámbito `colegio-los-robles` el lunes, por su cuenta, y el martes ya existía. Son las reglas del `AGENTS.md` que un modelo barato no sigue: el siguiente paso es ajustarlas, no subir de modelo.

## Entorno e higiene técnica

Python 3.14 con `uv`, linters, hook de pre-commit, instalación y determinismo: [`devel/entorno-devel.md`](devel/entorno-devel.md).
