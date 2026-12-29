"""El sitio: qué publica `sitio/construir.py` y qué nombra el menú de `zensical.toml`.

Los enlaces y las anclas los revisa Zensical al construir (`--strict`).
"""

import importlib.util
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
SCRIPT = ROOT / "sitio" / "construir.py"
spec = importlib.util.spec_from_file_location("construir", SCRIPT)
assert spec and spec.loader
construir = importlib.util.module_from_spec(spec)
spec.loader.exec_module(construir)


def pages(entry: object) -> list[str]:
    """Every page named by a menu entry, at any depth."""
    if isinstance(entry, str):
        return [entry]
    children = entry.values() if isinstance(entry, dict) else entry
    return [page for child in children for page in pages(child)]  # type: ignore[attr-defined]


def test_el_menu_nombra_cada_pagina_una_vez() -> None:
    config = tomllib.loads((ROOT / "sitio" / "zensical.toml").read_text(encoding="utf-8"))
    docs = ROOT / "docs"
    published = [p.relative_to(docs).as_posix() for p in docs.rglob("*.md")]
    published += [f"vault/{page}" for page in construir.FROM_TEMPLATE.values()]
    assert sorted(pages(config["project"]["nav"])) == sorted(published)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("[a](index.md)", f"[a]({construir.TEMPLATE}index.md)"),
        ("[a](#ahora)", "[a](#ahora)"),
        ("[a](https://pewma.ai)", "[a](https://pewma.ai)"),
        ("`[a](index.md)`", "`[a](index.md)`"),
    ],
)
def test_los_enlaces_de_la_plantilla_apuntan_al_repositorio(text: str, expected: str) -> None:
    assert construir.absolute_links(text) == expected


def test_un_enlace_relativo_parte_de_la_carpeta_de_su_pagina() -> None:
    expected = f"[a]({construir.TEMPLATE}tuku/agents/auto.toml)"
    assert construir.absolute_links("[a](auto.toml)", "tuku/agents/") == expected
