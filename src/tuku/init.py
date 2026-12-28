"""Siembra un vault: copia un árbol de origen y escribe el primer registro.

El origen es el original de la versión, `~/.tuku/originales/<versión>/`, que deja la
instalación ([`install.py`](install.py)); en el repositorio, `template/<variante>`.
El primer registro es «Instalé Tuku», en `AHORA.md` y en `log.md`. No toca la red.

`~/.tuku` (o `TUKU_HOME`) guarda lo que no viaja con el vault: `originales/`,
`entornos/` y el lanzador en `bin/`.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import tomllib
from datetime import datetime
from importlib import metadata
from pathlib import Path

_PAQUETE = Path(__file__).resolve().parent

#: Los días de la semana, de lunes a domingo.
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


class DestinoNoVacio(Exception):
    """El directorio destino ya tiene contenido y no se pidió `force`."""


#: What a destination may already hold: the downloaded installer and tool settings.
TOLERATED = frozenset(
    {"tuku-instalador", ".claude", ".agents", ".hermes", ".obsidian", ".git", ".DS_Store"}
)


class DestinoProhibido(Exception):
    """El destino es el home del usuario o un directorio que lo contiene."""


class TukuHomeInvalido(Exception):
    """No se encontró el template: ni original de la versión ni checkout."""


def _raiz_checkout() -> Path | None:
    """La raíz del repositorio, subiendo desde este archivo. `None` si no está."""
    for ancestro in _PAQUETE.parents:
        if (ancestro / "template").is_dir() and (ancestro / "pyproject.toml").is_file():
            return ancestro
    return None


def package_version(root: Path) -> str | None:
    """The version of the code a vault (or delivery tree) carries, if it carries any."""
    project = root / "tuku" / "pyproject.toml"
    if not project.is_file():
        return None
    data = tomllib.loads(project.read_text(encoding="utf-8")).get("project", {})
    return str(data["version"]) if data.get("name") == "tuku-vault" else None


def version_de_tuku() -> str:
    """La versión de este `tuku`, o `desconocida` si no se sabe.

    Dentro de un vault la dice `tuku/pyproject.toml`; instalado, sus metadatos.
    """
    if version := package_version(_PAQUETE.parents[2]):
        return version
    try:
        return metadata.version("tuku")
    except metadata.PackageNotFoundError:
        return "desconocida"


def huella(arbol: Path) -> str:
    """El SHA-256 de las rutas y el contenido de `arbol`, sin cachés."""
    h = hashlib.sha256()
    for archivo in sorted(p for p in arbol.rglob("*") if p.is_file()):
        relativa = archivo.relative_to(arbol)
        if "__pycache__" in relativa.parts or relativa.name == ".DS_Store":
            continue
        h.update(relativa.as_posix().encode())
        h.update(archivo.read_bytes())
    return h.hexdigest()


def tuku_home() -> Path:
    """`TUKU_HOME`, o `~/.tuku`."""
    return Path(os.environ.get("TUKU_HOME") or "~/.tuku").expanduser()


def original_dir(version: str | None = None) -> Path:
    """Where the delivered tree of `version` (by default, this one) is kept."""
    return tuku_home() / "originales" / (version or version_de_tuku())


def template_dir(variant: str = "vanilla", home: Path | str | None = None) -> Path:
    """The pristine template: `home/template/variant`, the original or the checkout."""
    if home is not None:
        found = Path(home).expanduser() / "template" / variant
    elif original_dir().is_dir():
        return original_dir()
    else:
        raiz = _raiz_checkout()
        if raiz is None:
            raise TukuHomeInvalido(
                f"falta el original de la versión {version_de_tuku()} en {original_dir()}. "
                "Recupéralo repitiendo la descarga de esa versión."
            )
        found = raiz / "template" / variant
    if not found.is_dir():
        raise TukuHomeInvalido(f"no existe la variante {variant!r}: falta {found}.")
    return found


#: The first record of every vault: the installation is a fact of the vault.
PRIMER_REGISTRO = "Instalé Tuku."


def _sembrar_primer_registro(destino: Path, now: datetime) -> None:
    """Writes «Instalé Tuku» in `AHORA.md`."""
    from tuku import entry
    from tuku.config import ambito_por_defecto

    resultado = entry.add_al_vault(
        destino, body=PRIMER_REGISTRO, scope=ambito_por_defecto(destino), now=now
    )
    if not resultado.ok:
        raise TukuHomeInvalido(f"el template no acepta el primer registro: {resultado.mensaje}")


def _exigir_destino_permitido(destino: Path) -> None:
    """Rechaza el home del usuario y todo directorio que lo contenga.

    Cubre `~`, `/Users`, `C:\\Users` y la raíz del disco, en Mac, Linux y
    Windows. Va antes de `force`: con `--force` el destino se borra entero, y
    sembrar en el home sería borrarlo. `samefile` compara por inodo (o índice de
    archivo en Windows), así que no lo engañan los symlinks ni las mayúsculas.
    """
    if not destino.exists():
        return
    home = Path.home()
    for prohibido in (home, *home.parents):
        if prohibido.exists() and os.path.samefile(destino, prohibido):
            raise DestinoProhibido(
                f"{destino.resolve()} es el home del usuario o un directorio que lo contiene. "
                "Siembra el vault en una carpeta propia."
            )


def _accepts(dest: Path, source: Path) -> bool:
    """Whether `source` fits in `dest` without overwriting anything."""
    if any(entry.name not in TOLERATED for entry in dest.iterdir()):
        return False
    return not any(
        (dest / file.relative_to(source)).exists()
        for file in source.rglob("*")
        if file.is_file() and file.name != ".DS_Store"
    )


def init(
    destino: Path | str,
    *,
    variant: str = "vanilla",
    variante: str | None = None,
    force: bool = False,
    home: Path | str | None = None,
    source: Path | None = None,
    now: datetime | None = None,
) -> Path:
    """Siembra un vault de la `variant` en `destino` y devuelve su ruta.

    `source` es el árbol a copiar; sin él, `template_dir(variant, home)`.

    Un directorio que solo tiene el instalador y configuración de herramientas
    (`TOLERATED`) recibe el vault sin pisar ningún archivo. Con otro contenido se
    rechaza con `DestinoNoVacio`, salvo `force=True`, que lo reemplaza entero. Después de
    copiar escribe el primer registro, «Instalé Tuku», con `now` (el reloj si no
    se da), y la inicialización en `log.md`.
    """
    valor_variante = variante if variante is not None else variant
    destino = Path(destino).expanduser()
    _exigir_destino_permitido(destino)
    origen = source or template_dir(valor_variante, home)

    if destino.exists() and any(destino.iterdir()) and (force or not _accepts(destino, origen)):
        if not force:
            raise DestinoNoVacio(
                f"{destino.resolve()} ya tiene contenido. Elige una carpeta vacía, o una "
                "que solo tenga `tuku-instalador/` y configuración que el vault no pise."
            )
        shutil.rmtree(destino)

    shutil.copytree(origen, destino, dirs_exist_ok=True)
    _sembrar_primer_registro(destino, now or datetime.now())
    return destino
