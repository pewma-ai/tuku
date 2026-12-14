"""Dónde corre un tutorial y cómo se compara lo que cambió.

`BANCO` (bajo `/tmp`) es donde se corre: un vault de prueba dentro del checkout
hereda el árbol de arriba (los `AGENTS.md` del repo, el `.git`), y un agente
moderno resuelve su proyecto por repositorio y no por `cwd`, así que mediría la
configuración de la máquina y no el `AGENTS.md` del vault. `archivar()` copia el
resultado a `playground/<slug>/`, git-ignored, que es lo que el autor revisa.
`instantanea` y `delta` comparan dos estados de un vault.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

#: Raíz del repo. `tests/tutorial/scripts/` cuelga tres niveles bajo la raíz.
RAIZ_REPO = Path(__file__).resolve().parents[3]


#: Donde el autor analiza. Git-ignored, dentro del repo, y **no** es donde se
#: corre: acá se copia el resultado al terminar cada escenario.
ARCHIVO = RAIZ_REPO / "playground"

#: Donde se corre. Fuera del checkout, para que ningún vault de prueba herede el
#: árbol del repo. Es una ruta estable y no un `mktemp -d` por corrida, porque
#: la cadena de un epic hereda el estado del paso anterior con un `cp -r` escrito
#: en el `.md`, y esa herencia tiene que sobrevivir entre tests. Se cambia con
#: `TUKU_BANCO`.
BANCO = Path(os.environ.get("TUKU_BANCO", "/tmp/tuku-banco"))

#: Lo que, puesto por encima del vault, contamina un turno agéntico.
HEREDABLE = ("AGENTS.md", "CLAUDE.md", ".git")


def exigir_banco_limpio(dir: Path = BANCO) -> None:
    """Falla si algo heredable cuelga por encima del banco.

    El aislamiento del epic 003 no es una bandera del arnés: es una propiedad de
    dónde corre el turno, y por eso se comprueba en vez de suponerse. Un
    `AGENTS.md` olvidado en `/tmp` haría pasar o fallar escenarios por una razón
    que ningún `.md` menciona.
    """
    for arriba in [dir, *dir.parents]:
        for nombre in HEREDABLE:
            if (arriba / nombre).exists():
                raise RuntimeError(
                    f"el banco de pruebas no está aislado: {arriba / nombre} cuelga "
                    f"por encima de {dir}. Un turno agéntico lo heredaría."
                )


def archivar(slug: str) -> Path | None:
    """Copia lo que quedó de `slug` en el banco al `playground/` del repo.

    Se llama al terminar el escenario, no durante: lo que se archiva es el
    resultado, y el turno no se repite, así que esta copia es la única evidencia
    que va a existir de la corrida.
    """
    origen = BANCO / slug
    if not origen.is_dir():
        return None
    destino = ARCHIVO / slug
    if destino.exists():
        shutil.rmtree(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(origen, destino)
    return destino


def instantanea(raiz: Path) -> dict[str, bytes]:
    """El contenido de todos los archivos del vault, por ruta relativa."""
    return {
        str(p.relative_to(raiz)): p.read_bytes()
        for p in sorted(raiz.rglob("*"))
        if p.is_file()
        and not p.name.startswith(".")
        and not p.name.endswith(".partial")
        and not p.name.endswith(".tmp")
    }


def delta(antes: dict[str, bytes], despues: dict[str, bytes]) -> dict[str, str]:
    """Rutas que cambiaron entre dos instantáneas: 'nuevo', 'borrado' o 'modificado'."""
    cambios: dict[str, str] = {}
    for ruta in antes.keys() | despues.keys():
        anterior, posterior = antes.get(ruta), despues.get(ruta)
        if anterior == posterior:
            continue
        cambios[ruta] = (
            "nuevo" if anterior is None else "borrado" if posterior is None else "modificado"
        )
    return cambios


