# Contribuir a Tuku

Gracias por querer mejorar Tuku. Es un proyecto de [PEWMA.AI](https://pewma.ai), y su mantenedor principal es Juan Pablo Gil Ramírez ([@jpgil](https://github.com/jpgil)), quien revisa y decide qué entra.

## Reportar una falla o proponer algo

Abre un [issue](https://github.com/pewma-ai/tuku/issues). Para una falla, incluye:

- lo que le dijiste a tu agente o el comando que corriste;
- lo que esperabas y lo que pasó;
- la versión (`tuku --version`), el sistema operativo y el agente que usas.

Los issues son públicos: cambia nombres, montos y datos reales por otros inventados. Un problema de seguridad se avisa como dice [SECURITY](SECURITY.md).

## Enviar un cambio

Antes de un cambio grande, conversémoslo en un issue.

1. Haz un fork y crea una rama desde `devel`.
2. Sigue [DEVEL.md](DEVEL.md), que dice dónde vive cada cosa, y [el entorno de desarrollo](devel/entorno-devel.md).
3. Agrega o ajusta las pruebas y corre:

    ```bash
    uv sync --extra dev
    ```

    ```bash
    uv run ruff check .
    ```

    ```bash
    uv run ruff format --check .
    ```

    ```bash
    uv run python tests/tipos.py
    ```

    ```bash
    uv run pytest -m "not agentic"
    ```

4. Anota el cambio en el [CHANGELOG](CHANGELOG.md) si lo nota quien usa Tuku.
5. Abre el pull request contra `devel`. `main` guarda las versiones publicadas.

Las pruebas con agente gastan cuota de un modelo y no son obligatorias para enviar un cambio.

## Convenciones

- La documentación, los mensajes del comando y los commits van en español.
- Los identificadores, docstrings y comentarios del código nuevo van en inglés.

## Licencia

Al enviar un aporte, aceptas que se publique bajo la [licencia Apache 2.0](LICENSE) del proyecto, como dice su sección 5.
