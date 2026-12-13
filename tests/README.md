# tests/

Cómo se verifica TUKU. Hay dos capas, cada una con su comando y su costo.

| Directorio | Naturaleza | Qué prueba | Ejecución |
|---|---|---|---|
| [`unitarios/`](unitarios/README.md) | En memoria, o en `tmp_path` | Lo determinista del CLI: el núcleo puro, los planners y el contrato de cada comando | Unos 5 s toda la capa, sin red ni tokens |
| [`tutorial/`](tutorial/scripts/README.md) | Integración | Los capítulos de [`docs/tutorial/`](../docs/tutorial/README.md) corridos por un agente real, y los tests del propio arnés | El arnés gratis; los capítulos cuestan tokens |

Los escenarios Gherkin por epic (`tests/escenarios/`) se retiraron el 2026-12-13 junto con los epics ([`../devel/borradores/tuku-jpg.md`](../devel/borradores/tuku-jpg.md)). Están en el tag `pre-tuku-jpg`, en `../tuku-pre-jpg/tests/escenarios/`.

## Principios

1. **Lo determinista va en unitarios.** Una regla que solo se puede probar corriendo un agente está en la capa equivocada.
2. **El tutorial es la prueba de integración.** Lo que un capítulo le promete al autor es lo que el arnés le pide a un agente, y un juez lo contrasta con el delta del vault.
3. **Idempotencia comprobable:** todo comando que escribe da un delta vacío en su segunda corrida.

## Tiempo determinista (`TUKU_NOW`)

`cli.main` es el único que lee el reloj, y `TUKU_NOW="AAAA-MM-DD HH:MM"` lo fija. Los casos de uso reciben `now`, y los unitarios les pasan la constante `AHORA` de [`conftest.py`](conftest.py). Cada capítulo del tutorial corre con su propio `TUKU_NOW`.

## Comandos

```bash
uv run pytest                                          # todo lo que no gasta tokens ni red
uv run pytest --unittests                              # solo unitarios (lo corre el pre-commit)
uv run python tests/tutorial/scripts/test-tui.py tutorial      # los capítulos con agente
uv run python tests/tutorial/scripts/test-tui.py tutorial 3-6  # un tramo
uv run ruff check .
uv run mypy src tests
```
