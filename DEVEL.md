# Desarrollo de Tuku

Este repositorio tiene las dos partes de Tuku: el motor en Python ([`src/`](src)) y los [templates](template/README.md), donde está todo el trabajo agéntico: el `AGENTS.md` del vault y los [agentes con sus skills](template/vanilla/tuku/agents/GUIA_DE_AGENTES.md). Cada vault recibe ambos y corre su propia copia del motor. Antes de esta guía se leen las reglas del repositorio, en [`AGENTS.md`](AGENTS.md).

| Para                                                               | Lee                                                                         |
| ------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| Preparar el entorno, enviar un cambio y las convenciones de idioma | [`CONTRIBUTING.md`](CONTRIBUTING.md)                                        |
| Qué falta por hacer y por decidir                                  | [`TODO.md`](TODO.md)                                                        |
| Capas de tests, cómo se corren y cómo se escriben                  | [`tests/README.md`](tests/README.md) y [`tests/AGENTS.md`](tests/AGENTS.md) |
| Ramas, versiones y publicación                                     | [`RELEASING.md`](RELEASING.md)                                              |
| Qué cambió en cada versión                                         | [`CHANGELOG.md`](CHANGELOG.md)                                              |

## Trabajo con el autor

- **Deliberar antes de escribir:** durante el diseño no se modifican archivos; se edita con la solución acordada o por instrucción explícita.
- **Una sola fuente de verdad:** lo que se necesita en dos sitios se enlaza o se transcluye.
- **Pendientes y decisiones abiertas:** viven en [una sola lista](TODO.md), que se lee al partir.

## Dónde vive cada cosa

| Directorio | Contenido |
| --- | --- |
| [`src`](src) | El paquete Python `tuku`. Viaja al vault como `tuku/src/` |
| [`template/`](template/README.md) | Los archivos que se siembran en un vault nuevo |
| [`docs/`](docs/README.md) | Las páginas del sitio. Viajan al vault como `tuku/docs/` |
| [`instalar/`](instalar) | Los scripts de `curl` y PowerShell |
| [`sitio/`](sitio/construir.py) | El sitio: `docs/` más el libro de estilo y la guía de agentes. Menú en [`zensical.toml`](sitio/zensical.toml), aspecto según la [guía de PEWMA.AI](sitio/guia-de-estilo-pewma.md) y su [aplicación en Zensical](sitio/guia-de-estilo-zensical.md) |
| [`tests/`](tests/README.md) | La verificación |
| [`devel/`](devel) | Diseños en curso, [el equipo de agentes](devel/agentes.md) y [el vault como grafo](devel/grafo.md), y [la evaluación de Hypothesis](devel/hypothesis.md) |
| [`corpus/`](corpus/README.md) | Dictados de referencia para pruebas |
| `playground/` | Vaults efímeros de los tests, ignorados por git |

## Cómo se construye

Tuku se construye desde el uso, y es la forma recomendada de desarrollarlo:

1. Instala Tuku y trabaja con él.
2. Cuando veas algo que quieres cambiar, cámbialo en el `tuku/` de tu vault. `tuku doctor src` lista lo que cambiaste en el código.
3. Con el cambio probado en el uso, crea desde ahí el [issue](https://github.com/pewma-ai/tuku/issues).

Este repositorio incorpora el cambio y llega a los demás vaults cuando se actualizan. El [libro de estilo](template/vanilla/LIBRO-DE-ESTILO.md) dice qué se escribe en el vault, `tuku … -h` qué hace cada comando y [`docs/tuku.md`](docs/tuku.md) los resume: si no coinciden, vale la ayuda.

- **El tutorial guía:** una capacidad nueva parte del capítulo que se le promete al autor, que es su test de integración. Primero lo determinista, lo simple y el caso feliz.
- **Idempotencia:** la segunda corrida de una operación da un delta vacío.

## Qué va en el CHANGELOG

Quien hace un cambio lo anota en el mismo commit, si lo nota quien usa Tuku: cambia algo en su vault, en lo que hace `tuku`, en cómo se comporta su agente o en la instalación. Las pruebas, los refactors, los workflows y los documentos del repositorio quedan fuera.

Va en el [CHANGELOG](CHANGELOG.md), bajo la versión «sin publicar», en la primera sección que corresponda, con el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/):

| Pregunta | Sección |
| --- | --- |
| ¿Algo dejó de existir? | `### Eliminado` |
| ¿Fallaba algo que el libro, la ayuda o la documentación prometían? | `### Corregido`, o `### Seguridad` si exponía datos o permitía ejecutar código |
| ¿Se puede hacer algo que antes no? | `### Agregado` |
| ¿Lo mismo se hace o se ve de otra forma? | `### Cambiado` |
| ¿Algo sigue funcionando y se va a quitar? | `### Obsoleto` |

Una línea por cambio, escrita para quien usa Tuku: qué puede hacer o qué dejó de fallar, sin nombres de archivos ni de funciones del código. La sección decide el [número de versión](RELEASING.md#versiones): ante la duda entre dos que den números distintos, pregunta al autor.

**Informa el impacto:** cada vez que anotes en `### Cambiado` o `### Corregido`, dilo al autor en el chat, con la sección y el número que saldrá al publicar (desde 0.3.0: «Cambiado», publica 0.4.0; «Corregido», 0.3.1).

## Instalar desde el checkout

```bash
uv run python -m tuku.install ../mi-vault
```

Arma el paquete del checkout, guarda su original en `~/.tuku/originales/`, crea el vault y deja el lanzador en `~/.tuku/bin/`, que se agrega al PATH. El lanzador ejecuta el código del vault; para probar el del checkout sin reinstalar:

```bash
uv run python -m tuku.cli doctor --vault ../mi-vault
```

El código sin uso se busca con `uv run vulture`.

## Cómo llega a un vault

[`_dist.py`](src/tuku/_dist.py) junta `template/vanilla/` con `tuku/`, [`install.py`](src/tuku/install.py) crea el vault y su [lanzador](src/tuku/launcher.py), [`update.py`](src/tuku/update.py) actualiza sin pisar lo del autor y [`doctor.py`](src/tuku/doctor.py) revisa. El agente sigue las guías de [instalar](docs/guias/instalar.md) y [actualizar](docs/guias/actualizar.md).

- **`main` es lo publicado:** de ella bajan el instalador y `tuku update`, y desde ella se publica el [sitio](.github/workflows/sitio.yml).
- **`devel` es el desarrollo:** un cambio llega a todos cuando pasa a `main`. Antes se prueba con la [versión unstable](#instalar-la-versión-unstable).
- **Antes de tocar la versión, `main` o publicar,** lee [`RELEASING.md`](RELEASING.md): ramas, versiones y publicación.
- **`template/`, `docs/` y `src/` son producto:** llegan a cada vault cuando se actualiza.
- **Un archivo nuevo con datos del autor** se agrega a `AUTHOR_DATA` en [`update.py`](src/tuku/update.py).

## Instalar la versión unstable

La versión unstable es el estado actual de la rama `devel`, y puede tener fallas. `TUKU_ORIGEN` fija de dónde se baja. Para un vault nuevo, abre tu agente en la carpeta que será el vault, corre el comando y dile «Sigue tuku-instalador/docs/guias/instalar.md».

macOS y Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | TUKU_ORIGEN=https://github.com/pewma-ai/tuku/archive/refs/heads/devel.tar.gz sh
```

Windows, en PowerShell:

```powershell
$env:TUKU_ORIGEN='https://github.com/pewma-ai/tuku/archive/refs/heads/devel.tar.gz'; irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex
```

Un vault que ya existe se pasa a `devel` desde su carpeta:

```bash
tuku update --from https://github.com/pewma-ai/tuku/archive/refs/heads/devel.tar.gz
```

Muestra la diferencia sin escribir en el vault y nombra la guía que sigue el agente; `tuku update --apply` la aplica.

Para que el vault siga siempre `devel`, pon `update_channel: devel` en los `Valores` de su libro de estilo. Sin `--from`, `tuku update` baja esa rama; sin la línea, `main`.

## Artefactos, libro y código

Antes de cambiar un artefacto del vault, mira qué más se toca. Su plantilla es `template/vanilla/<la misma ruta>`, y un archivo derivado se cambia en la función que lo construye.

| Artefacto | Capítulo del libro | Módulos | Lo escriben |
| --- | --- | --- | --- |
| `AHORA.md`, `reportes/bitacoras/` | Registro | [`entry.py`](src/tuku/entry.py), [`ahora.py`](src/tuku/ahora.py), [`archive.py`](src/tuku/archive.py), [`regenerate.py`](src/tuku/regenerate.py) | `tuku entry create`; archiva todo comando que escribe; `tuku regenerate` |
| `PENDIENTES.md` | Pendiente | [`todo.py`](src/tuku/todo.py) | `tuku todo open`, `tuku todo close` |
| `ambitos/<nombre>/CADENCIAS.md` | Cadencias | [`cadence.py`](src/tuku/cadence.py) | `tuku cadence create`, `tuku agents cadences` (el cursor) y el autor |
| `ambitos/RESUMEN-AMBITOS.md` | Pendiente, Ámbito | [`regenerate.py`](src/tuku/regenerate.py) | `tuku regenerate` |
| `ambitos/<nombre>/<nombre>.md` | Ámbito | [`scope.py`](src/tuku/scope.py), [`link.py`](src/tuku/link.py) | `tuku scope create`, `tuku scope rename`, `tuku regenerate` |
| `LIBRO-DE-ESTILO.md` | Todos; `Valores` al final | [`config.py`](src/tuku/config.py), [`lint.py`](src/tuku/lint.py) | El autor. Lo revisa `tuku doctor` |
| `AGENTS.md`, `tuku/agents/` | — | [`doctor.py`](src/tuku/doctor.py) | El autor. `tuku doctor` revisa que sus comandos existan |
| `index.md`, `notas/index.md`, `log.md` | — | [`init.py`](src/tuku/init.py), [`index.py`](src/tuku/index.py) | La instalación y `tuku regenerate` |

El template es un vault recién instalado ([estado cero](template/README.md#el-estado-cero)). Las notas y la capacidad siguen en el código, sin template.

## Reglas de implementación (`src/`)

- **Principio 1 (soberanía y offline):** todo comando opera en local sobre Markdown, y su ayuda dice qué archivos toca y cómo, para poder hacerlo con un editor. Lo que solo se puede hacer con el software lo viola.
- **Lo que el libro no explica lo dice `tuku`:** el libro dice qué es cada cosa y qué comando la escribe; el detalle vive en el `-h` del comando y lo verifica `tuku doctor`.
- **El modelo mínimo es Deepseek v4.1 Flash:** contra él se valida el `AGENTS.md` del vault. Si falla, la primera hipótesis es que la regla está mal escrita.
- **Contrato del CLI:** los códigos de salida viven en la tabla de [`docs/tuku.md`](docs/tuku.md). Todo error o rechazo nombra el defecto y la corrección. La salida es prosa, sin `--json`.
- **Tres capas.** (1) El núcleo: funciones puras de texto a texto, sin disco, con la lógica (`entry.add`, `todo.abrir`, `note.lint`); puede vivir aparte (`todo_core`, `scope_tree`). (2) Un caso de uso por comando en el módulo de su noun (`entry.add_al_vault`): lee el vault, llama a un planner puro (`todo.plan_open`), que recibe `State` y `now` y devuelve un `Change` o el rechazo, y lo entrega a [`plan.apply`](src/tuku/plan.py), que escribe solo lo que difiere, regenera lo derivado y devuelve un [`Resultado`](src/tuku/resultado.py). (3) [`tuku/cli/`](src/tuku/cli): argparse y traducción a texto y código de salida. Una regla metida en un `_cmd_*` está en la capa equivocada: solo se podría probar de punta a punta.
- **El reloj** se lee una vez, en [`cli.main`](src/tuku/cli/__init__.py), y baja como `now`. Ningún otro módulo llama a `date.today()` ni a `datetime.now()`. En los tests la fija [`TUKU_NOW`](tests/README.md#tiempo-determinista-tuku_now).
- **Round-trip byte a byte:** leer y escribir un archivo canónico conserva espacios y comentarios.
- **Configuración:** los `Valores` y las clasificaciones del libro se leen solo por [`config.py`](src/tuku/config.py).
- **Markdown:** lo que se escribe en el vault sigue el capítulo Uso de Markdown del libro, con los datos de máquina visibles y nunca en comentarios HTML. Un callout generado por `tuku` parte con `<!-- Autogenerado desde <origen> -->`; los de pendientes de `RESUMEN-AMBITOS.md` comparten uno solo, bajo `Vista derivada`.
- **Idioma:** el de las [convenciones](CONTRIBUTING.md#convenciones). Lo existente no se renombra salvo que cambie por otra razón.

## Tutoriales con agente

```bash
uv run python tests/tutorial/scripts/test-tui.py tutorial 1-3
```

Corre [`docs/tutorial/`](docs/tutorial/README.md) con `claude`, Sonnet 5.6 y esfuerzo `low` (decisión del autor, 2026-12-27: no usar Haiku). Cada capítulo parte de su propio vault, que arma [`estados.py`](tests/tutorial/scripts/estados.py), y corre suelto. `test_estados.py` compara sin gastar tokens los recuadros de Andrea con esos vaults, y `--listar` muestra los pasos sin correr nada.

- `TUKU_AGENTE` y `TUKU_AGENTE_MODELO` cambian arnés y modelo; `TUKU_AGENTE_ESFUERZO` sube el esfuerzo para medir el techo.
- Cada chequeo da **CUMPLE, PARCIAL** (`~`: se aparta sin dañar el vault) o **ERROR**, y el capítulo toma el peor. Solo ERROR hace fallar el comando (código 2).
