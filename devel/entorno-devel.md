# Entorno de desarrollo

Python 3.14 con `uv`. Todo comando corre con `uv run`:

```bash
uv run ruff check .
uv run ruff format . --check
uv run mypy src
uv run pytest
```

Las capas de tests y sus comandos están en [`../tests/README.md`](../tests/README.md).

Todo cambio mantiene limpios `ruff` y `uv run python tests/tipos.py` (mypy de `src/` y de los tests habilitados). El código sin uso se busca con `uv run vulture`.

El hook de `pre-commit` está en `.pre-commit-config.yaml`: corre `ruff`, `mypy` y los unitarios (`uv run pytest --unittests`) antes de cada commit. Se instala una vez con `uv run pre-commit install`.

## Instalación de `tuku`

Un vault nuevo, con su código en `tuku/`, desde este repositorio:

```bash
uv run python -m tuku.install ../mi-vault
```

Arma el paquete del checkout, guarda su original en `~/.tuku/originales/`, crea el vault y deja el lanzador en `~/.tuku/bin/`, que se agrega al PATH. La publicación por versión desde GitHub es la [fase 7](borradores/codigo-en-el-vault.md#fase-7-publicar-e-instalar).

Para desarrollar, sobre un vault sin código propio: `tuku` queda en el PATH apuntando a `src/`, y cada edición se ve sin reinstalar.

```bash
uv tool install --force --editable .
```

## Tres invariantes de determinismo

Son lo único de este documento que no depende de qué suite exista.

| Invariante | Cómo se cumple |
| --- | --- |
| **Zona horaria** | `TZ=UTC` en todo el proceso, antes de la primera llamada a `time.localtime()`. Ningún test de hoy depende de la hora local (usan fechas fijas por parámetro); cuando alguno la necesite, se fuerza en un `conftest.py`, no dentro de la lógica. Un test que pase en Chile y falle en CI es una tarde perdida |
| **Fecha actual** | Se inyecta por parámetro. Prohibido llamar `date.today()` dentro de la lógica: el usuario instala con hoy, el test con una fecha fija |
| **Round-trip byte a byte** | Leer y escribir un archivo canónico no altera espacios ni comentarios. |

La segunda no es teórica: `sembrar_ahora()` etiquetaba los días por posición y solo se vio al fijar la fecha en un martes.
