# tests/

Cómo se verifica Tuku. Hay tres capas, cada una con su comando y su costo.

| Directorio | Naturaleza | Qué prueba | Ejecución |
|---|---|---|---|
| [`unitarios/`](unitarios/README.md) | En memoria, o en `tmp_path` | Lo determinista del CLI: el núcleo puro, los planners y el contrato de cada comando | Unos 10 s toda la capa, sin red ni tokens |
| [`tutorial/`](tutorial/scripts/README.md) | Integración | Los capítulos de [`docs/tutorial/`](../docs/tutorial/README.md) corridos por un agente real, y los tests del propio arnés | El arnés gratis; los capítulos cuestan tokens |
| [`instalacion/`](instalacion/README.md) | Integración | La instalación y la primera entrevista, con un agente real y un usuario de guion | Cuesta tokens; a pedido |

## Principios

1. **Lo determinista va en unitarios.** Una regla que solo se puede probar corriendo un agente está en la capa equivocada.
2. **El tutorial es la prueba de integración.** Lo que un capítulo le promete al autor es lo que el arnés le pide a un agente, y un juez lo contrasta con el delta del vault.
3. **Idempotencia comprobable:** todo comando que escribe da un delta vacío en su segunda corrida.

## Tiempo determinista (`TUKU_NOW`)

`cli.main` es el único que lee el reloj, y `TUKU_NOW="AAAA-MM-DD HH:MM"` lo fija. Los casos de uso reciben `now`, y los unitarios les pasan la constante `AHORA` de [`conftest.py`](conftest.py). Cada capítulo del tutorial corre con su propio `TUKU_NOW`, sobre el vault que construye [`estados.py`](tutorial/scripts/estados.py).

## Comandos

`pytest` corre en 4 procesos (`pytest-xdist`), con los tests de cada archivo en uno solo.

```bash
uv run pytest                                          # todo lo que no gasta tokens ni es lento (unos 10 s)
uv run pytest -m lento                                 # los que esperan procesos reales (unos 9 s)
uv run pytest -m "not agentic"                         # todo sin modelo, lentos incluidos (unos 15 s; lo corre CI en main)
uv run pytest --unittests                              # unitarios/ y vault/ (unos 12 s; lo corre el pre-commit)
uv run pytest -n0                                      # en serie, para depurar (`-s`, `--pdb`)
uv run python tests/tutorial/scripts/test-tui.py tutorial      # los capítulos con agente
uv run python tests/tutorial/scripts/test-tui.py tutorial 3-6  # un tramo
uv run python tests/instalacion/simular.py correr      # instalación y entrevista con agente
uv run ruff check .
uv run mypy src tests
```
