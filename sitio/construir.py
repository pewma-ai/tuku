# /// script
# requires-python = ">=3.14"
# dependencies = ["zensical==0.1.8"]
# ///
"""Builds the public site from the repository Markdown.

    uv run sitio/construir.py            # builds into sitio/_build/html
    uv run sitio/construir.py --serve    # builds and serves on http://127.0.0.1:8000

The sources are never edited: they are copied to `sitio/_build/fuentes`, links are
rewritten there and the result is checked for broken internal links.
"""

import argparse
import functools
import http.server
import json
import posixpath
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
SOURCES = SITE / "_build" / "fuentes"
HTML = SITE / "_build" / "html"
CONFIG = SITE / "_build" / "zensical.toml"
REPO = "https://github.com/pewma-ai/tuku"

#: Repository paths published under another name.
RENAMED = {
    "README.md": "index.md",
    "template/vanilla/LIBRO-DE-ESTILO.md": "vault/libro-de-estilo.md",
    "template/vanilla/tuku/agents/GUIA_DE_AGENTES.md": "vault/guia-de-agentes.md",
}

#: Menu sections: label and order. A new folder of `docs/` gets its own section,
#: named after the folder, without touching this.
SECTIONS = {
    "": "Fundamentos",
    "guias": "Guías",
    "tutorial-pyme": "Tutorial: tuku-pyme",
    "tutorial": "Tutorial simple",
    "vault": "El vault",
}
#: Pages listed first in their section; the rest follow by file name.
FIRST = ["README", "brief", "principios", "glosario", "instalar", "actualizar"]
#: Pages shown apart, at the end of the menu.
REFERENCE = {"tuku.md": "Spec de tuku"}

#: README sections that the site shows on their own page, linked from the home page.
SPLIT = {"Instalar": "instalar.md", "Actualizar": "actualizar.md"}

LINK = re.compile(r"(\]\()([^()\s]+)(\))")
CODE = re.compile(r"(`+)(?:(?!\1).)+\1")
FENCE = re.compile(r"^[ >]*(```|~~~)")
TAG = re.compile(r"^((?:> ?)*)#(?=[^#\s])")
LIST_ITEM = re.compile(r"^(?P<quote>(?:> ?)*)(?P<indent> *)(?:[-*+]|\d+\.) ")


def pages() -> dict[str, str]:
    """Repository path of each published page, mapped to its path in the site."""
    found = dict(RENAMED)
    for path in sorted((ROOT / "docs").rglob("*.md")):
        relative = path.relative_to(ROOT / "docs")
        if relative.parts[0] == "tutorial-pyme" and "vault-inicial" in relative.parts:
            continue
        if relative.as_posix() == "README.md":
            continue
        found[path.relative_to(ROOT).as_posix()] = relative.as_posix()
    return found


def rewrite_target(target: str, source: str, published: dict[str, str]) -> str:
    """Link `target`, written in `source`, as it must read in the site."""
    if target.startswith(f"{REPO}/blob/devel/"):
        path, _, anchor = target.removeprefix(f"{REPO}/blob/devel/").partition("#")
        if path not in published:
            return target
    else:
        parts = urlsplit(target)
        if parts.scheme or parts.netloc or not parts.path:
            return target
        path = posixpath.normpath(
            posixpath.join(posixpath.dirname(source), unquote(parts.path))
        )
        anchor = parts.fragment
    if path == "README.md" and (page := SPLIT.get(anchor.capitalize())):
        here = posixpath.dirname(published[source])
        return posixpath.relpath(page, here or ".")
    suffix = f"#{anchor}" if anchor else ""
    if path in published:
        here = posixpath.dirname(published[source])
        return posixpath.relpath(published[path], here or ".") + suffix
    if not (ROOT / path).exists():
        raise SystemExit(f"{source}: el enlace «{target}» no existe. Corrige la fuente.")
    kind = "tree" if (ROOT / path).is_dir() else "blob"
    return f"{REPO}/{kind}/devel/{path}{suffix}"


def rewrite(text: str, source: str, published: dict[str, str]) -> str:
    """Rewrites links and adapts what Python-Markdown reads differently from GitHub."""
    out: list[str] = []
    fenced = False
    for line in text.split("\n"):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            # «#todo» is a tag, not a heading; Python-Markdown would read it as one.
            line = TAG.sub(r"\1\\#", line)
            code = [match.span() for match in CODE.finditer(line)]

            def link(match: re.Match[str], code: list[tuple[int, int]] = code) -> str:
                if any(start <= match.start() < end for start, end in code):
                    return match[0]
                return match[1] + rewrite_target(match[2], source, published) + match[3]

            line = LINK.sub(link, line)
            if (item := LIST_ITEM.match(line)) and not item["indent"] and out:
                previous = out[-1].removeprefix(item["quote"].rstrip()).strip()
                if (
                    previous
                    and not LIST_ITEM.match(out[-1])
                    and not out[-1].removeprefix(item["quote"]).startswith(" ")
                    and not previous.startswith("[!")
                ):
                    out.append(item["quote"].rstrip())
        out.append(line)
    return "\n".join(out)


def without_contact_data(readme: str) -> str:
    """The home page drops the author's personal links and e-mail."""
    author = re.compile(r"## Autor\n.*?(?=\n## )", re.DOTALL)
    replacement = (
        "## Autor\n\nJuan Pablo Gil Ramírez. Desarrollado por [PEWMA.AI](https://pewma.ai), "
        "laboratorio de herramientas agénticas.\n"
    )
    result, count = author.subn(replacement, readme)
    if count != 1:
        raise SystemExit("README.md: falta la sección «## Autor». Ajusta sitio/construir.py.")
    return result


def split_home(readme: str) -> tuple[str, dict[str, str]]:
    """Moves each `SPLIT` section of the README to its own page."""
    split: dict[str, str] = {}
    for heading, page in SPLIT.items():
        section = re.compile(rf"^## {heading}\n(.*?)(?=^## )", re.DOTALL | re.MULTILINE)
        found = section.search(readme)
        if not found:
            raise SystemExit(f"README.md: falta la sección «## {heading}».")
        split[page] = f"# {heading}\n{found[1]}"
        readme = section.sub("", readme)
    return readme, split


def with_opening(home: str, opening: str) -> str:
    """Adds `sitio/portada.md`: its lead under the title, its sections before the rest.

    The README's pointer to the brief goes away, since the opening already links it.
    """
    lead, sections = opening.split("\n## ", 1)
    home = re.sub(r"^Qué es y para quién.*\n\n", "", home, flags=re.MULTILINE)
    title, rest = home.split("\n", 1)
    intro, body = rest.split("\n## ", 1)
    parts = [title, lead.strip(), intro.strip(), f"## {sections.strip()}", f"## {body}"]
    return "\n\n".join(parts)


def title(source: str) -> str:
    """Menu label of a page: its first heading, without the product prefix."""
    text = (ROOT / source).read_text(encoding="utf-8")
    heading = re.search(r"^# (.+)$", text, re.MULTILINE)
    label = heading[1] if heading else Path(source).stem
    label = label.replace("`", "").removeprefix("TUKU: ")
    return label[0].upper() + label[1:]


def navigation(published: dict[str, str]) -> list[dict[str, object]]:
    """The menu, built from the published pages."""

    def order(item: tuple[str, str]) -> tuple[int, str]:
        stem = Path(item[1]).stem
        return (FIRST.index(stem) if stem in FIRST else len(FIRST), item[1])

    folders: dict[str, list[dict[str, object]]] = {name: [] for name in SECTIONS}
    for source, destination in sorted(published.items(), key=order):
        if destination == "index.md" or destination in REFERENCE:
            continue
        folder = posixpath.dirname(destination)
        folders.setdefault(folder, []).append({title(source): destination})
    # The page for people (from the README) goes before the guide the agent follows.
    people: list[dict[str, object]] = [{name: page} for name, page in SPLIT.items()]
    agents = [
        {f"Guía del agente: {name.lower()}": f"guias/{page}"} for name, page in SPLIT.items()
    ]
    others = [
        e
        for e in folders["guias"]
        if not set(e.values()) & set(f"guias/{p}" for p in SPLIT.values())
    ]
    folders["guias"] = people + agents + others
    menu: list[dict[str, object]] = [{"Inicio": "index.md"}]
    for folder, entries in folders.items():
        if entries:
            menu.append({SECTIONS.get(folder, folder.capitalize()): entries})
    menu.append({"Referencia": [{label: page} for page, label in REFERENCE.items()]})
    return menu


def toml(value: object) -> str:
    """`value` written as an inline TOML value."""
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{toml(k)} = {toml(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(toml(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False)


def prepare() -> None:
    shutil.rmtree(SOURCES, ignore_errors=True)
    published = pages()
    for source, destination in published.items():
        text = (ROOT / source).read_text(encoding="utf-8")
        target = SOURCES / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        if source == "README.md":
            home, split = split_home(rewrite(without_contact_data(text), source, published))
            opening = (SITE / "portada.md").read_text(encoding="utf-8")
            here = published | {"sitio/portada.md": destination}
            home = with_opening(home, rewrite(opening, "sitio/portada.md", here))
            for page, section in split.items():
                (SOURCES / page).write_text(section, encoding="utf-8")
            target.write_text(home, encoding="utf-8")
        else:
            target.write_text(rewrite(text, source, published), encoding="utf-8")
    shutil.copy(SITE / "estilo.css", SOURCES / "estilo.css")
    config = (SITE / "zensical.toml").read_text(encoding="utf-8")
    menu = f"nav = {toml(navigation(published))}"
    CONFIG.write_text(config.replace("nav = []", menu), encoding="utf-8")


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if identifier := values.get("id"):
            self.ids.add(identifier)
        for key in ("href", "src"):
            if value := values.get(key):
                self.links.append(value)


def broken_links(html: Path) -> list[str]:
    """Internal links of the built site that point to a missing page or anchor."""
    parsed: dict[Path, Page] = {}
    for path in html.rglob("*.html"):
        parsed[path] = Page()
        parsed[path].feed(path.read_text(encoding="utf-8"))
    broken = []
    for path, page in parsed.items():
        if path.name == "404.html":
            continue
        for link in page.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                continue
            target = path
            if parts.path:
                base = html if parts.path.startswith("/") else path.parent
                target = (base / unquote(parts.path).lstrip("/")).resolve()
                if target.is_dir():
                    target /= "index.html"
            anchor = unquote(parts.fragment)
            if not target.exists() or (
                anchor and target in parsed and anchor not in parsed[target].ids
            ):
                broken.append(f"{path.relative_to(html)}: {link}")
    return broken


def add_analytics(html: Path) -> None:
    """Puts the visit counter of `sitio/analitica.html` at the end of every page."""
    snippet = (SITE / "analitica.html").read_text(encoding="utf-8")
    for path in html.rglob("*.html"):
        page = path.read_text(encoding="utf-8")
        path.write_text(page.replace("</body>", f"{snippet}</body>"), encoding="utf-8")


def build(*, local: bool = False) -> None:
    prepare()
    shutil.rmtree(HTML, ignore_errors=True)
    command = [sys.executable, "-m", "zensical", "build", "--clean", "--strict"]
    subprocess.run([*command, "-f", str(CONFIG)], check=True)
    if broken := broken_links(HTML.resolve()):
        raise SystemExit("Enlaces rotos:\n" + "\n".join(broken))
    if not local:  # previews do not count as visits
        add_analytics(HTML)
    print(f"Sitio en {HTML.relative_to(ROOT)}, sin enlaces internos rotos.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Construye el sitio de TUKU.")
    parser.add_argument("--serve", action="store_true", help="sirve el resultado en local")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    build(local=args.serve)
    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(HTML))
        print(f"http://127.0.0.1:{args.port}/", flush=True)
        http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()


if __name__ == "__main__":
    main()
