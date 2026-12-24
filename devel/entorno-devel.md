# Entorno de desarrollo

Python 3.14 con `uv`. Todo comando corre con `uv run`:

```bash
uv run ruff check .
uv run ruff format . --check
uv run python tests/tipos.py
uv run pytest
```

Las capas de tests y sus comandos están en [`../tests/README.md`](../tests/README.md).

Todo cambio los mantiene limpios; `tests/tipos.py` corre mypy sobre `src/` y los tests habilitados. El código sin uso se busca con `uv run vulture`.

El hook de `pre-commit` está en `.pre-commit-config.yaml`: corre `ruff`, `mypy` y los unitarios (`uv run pytest --unittests`) antes de cada commit. Si el commit toca las fuentes del sitio, además lo reconstruye en `sitio/_build/` y se detiene ante un enlace roto. Se instala una vez con `uv run pre-commit install`.

## Instalación de `tuku`

Un vault nuevo, con su código en `tuku/`, desde este repositorio:

```bash
uv run python -m tuku.install ../mi-vault
```

Arma el paquete del checkout, guarda su original en `~/.tuku/originales/`, crea el vault y deja el lanzador en `~/.tuku/bin/`, que se agrega al PATH. Desde GitHub se instala con la [guía](../docs/guias/instalar.md).

El lanzador ejecuta el código del vault. Para probar el código del checkout sobre un vault sin reinstalarlo:

```bash
uv run python -m tuku.cli doctor --vault ../mi-vault
```

## Dos invariantes de determinismo

Son lo único de este documento que no depende de qué suite exista.

| Invariante | Cómo se cumple |
| --- | --- |
| **Fecha actual** | Solo `cli.main` lee el reloj, con la zona `TZ` del vault; el resto la recibe por parámetro. [`TUKU_NOW`](../tests/README.md#tiempo-determinista-tuku_now) la fija |
| **Round-trip byte a byte** | Leer y escribir un archivo canónico no altera espacios ni comentarios. |
