"""Chapters of the style book: `##` headings with at most one table.

`spec/vault.md` ("El libro de estilo") fixes the contract the commands read: a
chapter is a `##` section, and it holds at most one table, so a command asks for
a chapter by name and takes its only table. Headings and rows inside a code
fence are examples, not structure, and are skipped.

**What it reads and writes:** text in, text out. It touches no file.
**By hand:** open the file and find the `##` heading.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

_CAPITULO = re.compile(r"^## (?P<nombre>\S.*?)\s*$")
_VALLA = re.compile(r"^\s*(```|~~~)")
_SEPARADOR = re.compile(r"^[\s|:-]+$")
Tabla = list[list[str]]


@dataclass(frozen=True)
class Capitulo:
    """A `##` section: its name, the 1-based line of its heading and its body."""

    nombre: str
    linea: int
    cuerpo: tuple[str, ...]

    def tablas(self) -> list[Tabla]:
        return tablas(self.cuerpo)


def _estructurales(lineas: Sequence[str]) -> Iterable[tuple[int, str]]:
    """The `(index, line)` pairs outside code fences."""
    en_valla = False
    for i, linea in enumerate(lineas):
        if _VALLA.match(linea):
            en_valla = not en_valla
            continue
        if not en_valla:
            yield i, linea


def separar(texto: str) -> list[Capitulo]:
    """The chapters of `texto` in order. What comes before the first `##` belongs to none."""
    lineas = texto.splitlines()
    marcas = [
        (i, m.group("nombre"))
        for i, linea in _estructurales(lineas)
        if (m := _CAPITULO.match(linea))
    ]
    if not marcas:
        return []
    fines = [i for i, _ in marcas[1:]] + [len(lineas)]
    return [
        Capitulo(nombre, i + 1, tuple(lineas[i + 1 : fin]))
        for (i, nombre), fin in zip(marcas, fines, strict=True)
    ]


def capitulo(texto: str, nombre: str) -> Capitulo | None:
    """The chapter called `nombre` (its heading without the `## `), or `None`."""
    return next((c for c in separar(texto) if c.nombre == nombre), None)


_TODO = re.compile(r"^#todo:\s*(?P<texto>.*\S)\s*$")


def por_resolver(texto: str) -> list[tuple[Capitulo, str]]:
    """The chapters whose first line of text (ignoring leading callouts) is `#todo: ...`.

    The marker sits right under the heading (or its leading callout) and says what the
    chapter still needs (`personalizar este capítulo`, `el usuario debe revisar este
    capítulo`). Whoever resolves the chapter with the user deletes the line.
    """
    resultado = []
    for cap in separar(texto):
        primera = next(
            (
                linea.strip()
                for linea in cap.cuerpo
                if linea.strip() and not linea.lstrip().startswith(">")
            ),
            "",
        )
        if marca := _TODO.match(primera):
            resultado.append((cap, marca.group("texto")))
    return resultado


def _celdas(linea: str) -> list[str]:
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def tablas(cuerpo: Sequence[str]) -> list[Tabla]:
    """The tables in `cuerpo`: each a list of rows (header first, separator dropped)."""
    resultado: list[Tabla] = []
    actual: Tabla | None = None
    previa = -2
    for i, linea in _estructurales(cuerpo):
        if linea.lstrip().startswith("|"):
            if actual is None or i != previa + 1:
                actual = []
                resultado.append(actual)
            if not _SEPARADOR.match(linea):
                actual.append(_celdas(linea))
            previa = i
        else:
            actual = None
    return resultado


def sin_frontmatter(texto: str) -> str:
    """`texto` without its YAML block, if it opens with one."""
    if not texto.startswith("---\n"):
        return texto
    fin = texto.find("\n---", 3)
    if fin == -1:
        return texto
    return texto[fin + 4 :].removeprefix("\n")
