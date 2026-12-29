# /// script
# requires-python = ">=3.14"
# dependencies = ["zensical==0.1.8"]
# ///
"""Builds the public site from `docs/`, plus two pages that live in the template.

    uv run sitio/construir.py          # builds into sitio/_build/html
    uv run sitio/construir.py serve    # serves it on http://localhost:8000

The menu is in `zensical.toml`. Zensical stops on a broken internal link.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
PAGES = SITE / "_build" / "docs"
TEMPLATE = "https://github.com/pewma-ai/tuku/blob/devel/template/vanilla/"

#: Pages every vault receives, published too. Their links point into the vault.
FROM_TEMPLATE = {
    "LIBRO-DE-ESTILO.md": "libro-de-estilo.md",
    "tuku/agents/GUIA_DE_AGENTES.md": "guia-de-agentes.md",
}
#: Code spans, left as they are, or the opening of a link to another file.
LINK = re.compile(r"`[^`]*`|\]\((?!#|\w+:)")


def absolute_links(text: str, folder: str = "") -> str:
    base = TEMPLATE + folder
    return LINK.sub(lambda m: m[0] + base if m[0] == "](" else m[0], text)


def prepare() -> None:
    shutil.rmtree(PAGES, ignore_errors=True)
    shutil.copytree(ROOT / "docs", PAGES)
    (PAGES / "vault").mkdir()
    for source, page in FROM_TEMPLATE.items():
        text = (ROOT / "template" / "vanilla" / source).read_text(encoding="utf-8")
        folder = source[: source.rfind("/") + 1]
        (PAGES / "vault" / page).write_text(absolute_links(text, folder), encoding="utf-8")
    for asset in ("estilo.css", "analitica.js", "favicon.svg", "og.png"):
        shutil.copy(SITE / asset, PAGES)


if __name__ == "__main__":
    prepare()
    command = sys.argv[1:] or ["build", "--clean", "--strict"]
    zensical = [sys.executable, "-m", "zensical", *command, "-f", str(SITE / "zensical.toml")]
    sys.exit(subprocess.run(zensical).returncode)
