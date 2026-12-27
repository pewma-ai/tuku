"""Lo que cada capítulo muestra del vault de Andrea es lo que `tuku` escribe.

`estados.py` construye el vault con que empieza cada capítulo. Un `> [!example]` se compara
con ese vault, o con el del capítulo siguiente si su título dice «al terminar».
"""

from __future__ import annotations

import re
from pathlib import Path

import estados
import pytest

import tutorial
from tuku import cli

_ENLACE = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def _ejemplos(texto: str) -> list[tuple[str, list[str]]]:
    """Cada `[!example]`: su título y sus líneas sin el `>` ni las vacías."""
    salida: list[tuple[str, list[str]]] = []
    dentro = False
    for linea in texto.splitlines():
        if m := re.match(r"> \[!example\] (.*)$", linea):
            salida.append((m[1], []))
            dentro = True
        elif dentro and linea.startswith(">"):
            if cuerpo := linea[1:].strip():
                salida[-1][1].append(cuerpo)
        else:
            dentro = False
    return salida


def _dia(archivo: Path) -> list[str]:
    """`AHORA.md` como se lee en Obsidian: sin rutas ni comentarios, los títulos en negrita."""
    salida = []
    for cruda in archivo.read_text("utf-8").splitlines():
        linea = _ENLACE.sub(r"\1", cruda.removeprefix(">").strip())
        linea = re.sub(r"^(?:## |\[!\w+\]-? )(.*)$", r"**\1**", linea)
        salida.append(linea)
    return salida


def _tabla(lineas: list[str]) -> list[dict[str, str]]:
    filas = [
        [c.strip() for c in _ENLACE.sub(r"\1", x).strip("|").split("|")]
        for x in lineas
        if x.startswith("|")
    ]
    return [dict(zip(filas[0], f, strict=True)) for f in filas[2:]]


def _carpetas(vault: Path) -> dict[str, list[str]]:
    return {
        "Ámbitos": sorted(p.name for p in (vault / "ambitos").iterdir() if p.is_dir()),
        "Notas": sorted(
            p.stem for p in (vault / "notas").glob("*.md") if p.stem not in ("AGENTS", "index")
        ),
    }


def _comparar(titulo: str, lineas: list[str], vault: Path) -> None:
    if titulo.startswith("AHORA.md"):
        reales = iter(_dia(vault / "AHORA.md"))
        for linea in lineas:  # en el mismo orden; `…` marca lo que se omite
            assert linea == "- …" or linea in reales, linea
    elif titulo.startswith("PENDIENTES.md"):
        reales_ = _tabla((vault / "PENDIENTES.md").read_text("utf-8").splitlines())
        mostradas = _tabla(lineas)
        assert mostradas == [{c: r[c] for c in mostradas[0]} for r in reales_]
    elif titulo.startswith("Carpetas"):
        hay = _carpetas(vault)
        mostrado = {
            nombre: sorted(x.strip() for x in resto.split(","))
            for nombre, _, resto in (x.partition(":") for x in lineas)
        }
        assert mostrado == {k: v for k, v in hay.items() if v}
    else:
        pytest.fail(f"no sé con qué comparar el ejemplo «{titulo}»")


@pytest.mark.parametrize("numero", sorted(estados.INICIO))
def test_el_estado_del_capitulo_es_sano_y_es_el_que_se_muestra(
    numero: int,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    vault = estados.construir(numero, tmp_path / "mi-vault")
    monkeypatch.setenv("TUKU_NOW", estados.INICIO[numero])
    assert cli.main(["doctor", "--vault", str(vault)]) == 0, capsys.readouterr().out

    capitulos = tutorial.archivos()
    vistos = [
        (titulo, lineas)
        for n, al_terminar in ((numero, False), (numero - 1, True))
        if n in capitulos
        for titulo, lineas in _ejemplos(capitulos[n].read_text("utf-8"))
        if ("al terminar" in titulo) is al_terminar
    ]
    for titulo, lineas in vistos:
        _comparar(titulo, lineas, vault)
    # Desde el día dos, el lector parte de lo que el capítulo le muestra.
    assert vistos or numero == 1
