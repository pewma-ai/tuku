# Publicar una versión

## Ramas

| Rama | Qué es | Quién la usa |
| --- | --- | --- |
| `devel` | El desarrollo. Los pull requests van aquí | Quien desarrolla y quien usa la [versión unstable](DEVEL.md#instalar-la-versión-unstable) |
| `main` | La última versión publicada. Solo avanza con el workflow [publicar](.github/workflows/publicar.yml) | El instalador, `tuku update` y el [sitio](https://tuku.pewma.ai/) |

## Versiones

Siguen [Semantic Versioning](https://semver.org/lang/es/) y viven en `pyproject.toml`. `tuku update` distingue dos entregas solo por este número: con el mismo responde «ya está en la versión» aunque el contenido cambie.

| En `pyproject.toml` | Dónde | `tuku --version` |
| --- | --- | --- |
| `0.2.0.dev0` | `devel`, mientras se desarrolla | `tuku 0.2.0.dev0+h0b8ea179`, con la huella del contenido |
| `0.2.0` | El commit que se publica en `main` | `tuku 0.2.0` |

`tuku --version` responde dentro de un vault: la versión es la del código que el vault lleva.

El número no se edita a mano: lo mueve el workflow. La excepción es elegir otro antes de publicar, por ejemplo `0.1.1.dev0` para una corrección. [`uv.lock`](uv.lock) guarda también el número: después de editarlo, `uv lock`.

## Mientras se desarrolla

Cada cambio que nota quien usa Tuku se anota en el [CHANGELOG](CHANGELOG.md), bajo la versión «sin publicar» (la fecha la pone el workflow), con el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## Publicar

1. Revisa en `devel` la entrada del CHANGELOG.
2. [Prueba en aislado](#probar-en-aislado) la [versión unstable](DEVEL.md#instalar-la-versión-unstable), con `rama=devel`: `tuku --version` muestra `X.Y.Z.dev0+h…` y `tuku doctor` dice que el vault está sano.
3. Lanza la publicación desde `devel`, con el botón de la pestaña Actions, eligiendo `devel` (viene `main`, la rama por defecto, y desde ella no publica), o con:

    ```bash
    gh workflow run publicar.yml --ref devel
    ```

    Para que `devel` quede en otra versión que la siguiente menor, agrega `-f siguiente=1.0.0`.
4. Comprueba lo publicado:
    - el release en GitHub, con la entrada del CHANGELOG como notas;
    - el workflow `sitio` sobre `main` terminado sin errores, y [tuku.pewma.ai](https://tuku.pewma.ai/) con lo nuevo;
    - [en aislado](#probar-en-aislado), con `rama=main`: `tuku --version` muestra `X.Y.Z`, `tuku doctor` dice que está sano y `tuku update` responde que ya está en esa versión.
5. En tu checkout de `devel`, trae los dos commits que dejó el workflow:

    ```bash
    git pull
    ```

## Probar en aislado

Instala una rama en una carpeta temporal, con su propio `TUKU_HOME`: `~/.tuku` y tus vaults quedan como están. El subshell descarta las variables al terminar.

```bash
(
  rama=devel
  cd "$(mktemp -d)" &&
  export TUKU_HOME="$PWD/home" TUKU_ORIGEN="https://github.com/pewma-ai/tuku/archive/refs/heads/$rama.tar.gz" &&
  curl -fsSL "https://raw.githubusercontent.com/pewma-ai/tuku/$rama/instalar/instalar.sh" | sh &&
  uv run --project tuku-instalador python -m tuku.install vault &&
  cd vault &&
  "$TUKU_HOME/bin/tuku" --version &&
  "$TUKU_HOME/bin/tuku" doctor &&
  "$TUKU_HOME/bin/tuku" update
)
```

Esto prueba el instalador y el motor. La instalación que [guía un agente](docs/guias/instalar.md) se prueba aparte.

## Ajustes de GitHub

El sitio se publica desde `main`: el ambiente `github-pages` (`Settings > Environments`) autoriza solo esa rama y la variable `PUBLICAR_SITIO` del repositorio vale `true`. Cambiar estos ajustes es decisión del autor: un agente dice qué va a cambiar y espera su sí.

## Qué hace el workflow

1. [`publicar.py`](.github/publicar.py) quita `.dev0` y fecha la entrada del CHANGELOG.
2. Corre `ruff`, `mypy`, las pruebas sin modelo y la construcción del sitio.
3. Deja el commit «Publicar X.Y.Z» con el tag `vX.Y.Z`, y encima «Abrir» la siguiente versión con `.dev0`.
4. Sube todo de una vez: `main` al commit publicado, `devel` al siguiente.
5. Crea el release con la entrada del CHANGELOG como notas y lanza el sitio.

## Si algo falla

| Falla en | Qué quedó publicado | Qué hacer |
| --- | --- | --- |
| Las pruebas o el push | Nada | Corregir en `devel` y volver a lanzar |
| El release | Ramas y tag | `gh release create vX.Y.Z --verify-tag --title "Tuku X.Y.Z" --notes "..."` |
| El sitio | Ramas, tag y release | `gh workflow run sitio.yml --ref main` |

El [workflow de pruebas](.github/workflows/pruebas.yml) rechaza una versión con `.dev` o ya publicada en los pull requests contra `main`. La publicación corre sus propias pruebas: el push que hace un workflow no dispara otros.
