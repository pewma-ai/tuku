"""tuku init: siembra un vault nuevo copiando una variante de `template/`.

Copia `<TUKU_HOME>/template/<variante>` al destino y escribe el primer
registro, «Instalé Tuku», en `AHORA.md` y en `log.md`. **No toca la red:** es
copia de archivos y nada más.

`TUKU_HOME` es el árbol de TUKU instalado. Se resuelve, en este orden:

1. el argumento `home=` (lo usan los tests, que apuntan al checkout de trabajo);
2. la variable de entorno `TUKU_HOME`;
3. `~/.tuku`, si ya existe y contiene `template/`;
4. los datos que el wheel trae empaquetados en `tuku/_home/` (una instalación
   por `pipx` / `uv tool install`). La primera vez que se siembra desde ahí, el
   árbol se copia a `~/.tuku`, para que quede a la vista y editable;
5. la raíz del checkout, subiendo desde este archivo (desarrollo sin instalar).

La lógica vive acá y es importable; `tuku/cli/` es una capa fina de argparse
encima. Los tests llaman a `init()` directo, sin subprocesos.
"""

from __future__ import annotations

import hashlib
import os
import shutil
from datetime import datetime
from importlib import metadata
from pathlib import Path

_PAQUETE = Path(__file__).resolve().parent
_HOME_EMPAQUETADO = _PAQUETE / "_home"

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

#: De dónde sale TUKU: se escribe en cada vault para saber dónde revisar cambios.
ORIGEN = "https://github.com/pewma-ai/tuku"

#: Archivo de `~/.tuku` con la versión de TUKU que lo escribió, en la primera
#: línea, y la huella de lo que copió, en la segunda.
SELLO = "tuku.version"


class DestinoNoVacio(Exception):
    """El directorio destino ya tiene contenido y no se pidió `force`."""


class DestinoProhibido(Exception):
    """El destino es el home del usuario o un directorio que lo contiene."""


class TukuHomeInvalido(Exception):
    """No se encontró un árbol de TUKU con `template/` en ninguna ubicación."""


def _tiene_template(p: Path) -> bool:
    return (p / "template").is_dir()


def _raiz_checkout() -> Path | None:
    """La raíz del repositorio, subiendo desde este archivo. `None` si no está."""
    for ancestro in _PAQUETE.parents:
        if (ancestro / "template").is_dir() and (ancestro / "pyproject.toml").is_file():
            return ancestro
    return None


def version_de_tuku() -> str:
    """La versión del `tuku` instalado, o `desconocida` si no hay metadatos."""
    try:
        return metadata.version("tuku")
    except metadata.PackageNotFoundError:
        return "desconocida"


def version_del_home(home: Path) -> str | None:
    """La versión que sella `home`, o `None` si no tiene sello (checkout, `TUKU_HOME`)."""
    sello = home / SELLO
    if not sello.is_file():
        return None
    lineas = sello.read_text(encoding="utf-8").split()
    return lineas[0] if lineas else None


def huella(arbol: Path) -> str:
    """El SHA-256 de las rutas y el contenido de `arbol`.

    La versión sola no alcanza: instalado en modo editable, el `tuku` de un
    checkout conserva la versión con que se instaló aunque `template/` cambie
    en cada commit, y `~/.tuku` se quedaba atrás en silencio.
    """
    h = hashlib.sha256()
    for archivo in sorted(p for p in arbol.rglob("*") if p.is_file()):
        h.update(archivo.relative_to(arbol).as_posix().encode())
        h.update(archivo.read_bytes())
    return h.hexdigest()


def _sello() -> str:
    return f"{version_de_tuku()}\n{huella(_HOME_EMPAQUETADO)}\n"


def _materializar(destino: Path) -> Path:
    """Reemplaza `destino` con la copia empaquetada y la sella con la versión actual."""
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(_HOME_EMPAQUETADO, destino)
    (destino / SELLO).write_text(_sello(), encoding="utf-8")
    return destino


def resolver_home(home: Path | str | None = None) -> Path:
    """Devuelve el árbol de TUKU instalado, según la cascada del módulo.

    `~/.tuku` es un artefacto de la instalación: lleva el sello de la versión de
    TUKU que lo escribió (`tuku.version`) y, si ese sello no coincide con el
    `tuku` instalado, se reemplaza entero con la copia empaquetada. Es la forma
    de que quede poblado tras un `uv tool install` sin red, y de que no se quede
    atrás tras reinstalar. No se edita a mano: se pierde en el próximo refresco.

    """
    if home is not None:
        h = Path(home).expanduser()
        if not _tiene_template(h):
            raise TukuHomeInvalido(f"{h} no contiene template/")
        return h

    entorno = os.environ.get("TUKU_HOME")
    if entorno:
        h = Path(entorno).expanduser()
        if not _tiene_template(h):
            raise TukuHomeInvalido(f"TUKU_HOME={h} no contiene template/")
        return h

    predeterminado = Path("~/.tuku").expanduser()
    if _tiene_template(_HOME_EMPAQUETADO):
        vigente = _tiene_template(predeterminado)
        sello = predeterminado / SELLO
        if vigente and sello.is_file() and sello.read_text(encoding="utf-8") == _sello():
            return predeterminado
        if vigente or not predeterminado.exists():
            return _materializar(predeterminado)
        return _HOME_EMPAQUETADO

    if _tiene_template(predeterminado):
        return predeterminado

    raiz = _raiz_checkout()
    if raiz is not None:
        return raiz

    raise TukuHomeInvalido(
        "no se encontró un árbol de TUKU: ni el argumento home, ni TUKU_HOME, ni "
        "~/.tuku, ni una copia empaquetada, ni un checkout. ¿Instalaste con "
        "`pipx install` / `uv tool install`?"
    )


#: The first record of every vault: the installation is a fact of the vault.
PRIMER_REGISTRO = "Instalé Tuku."


def _sembrar_primer_registro(destino: Path, now: datetime) -> None:
    """Writes «Instalé Tuku» in `AHORA.md` and the initialization in `log.md`."""
    from tuku import entry
    from tuku.config import ambito_por_defecto

    resultado = entry.add_al_vault(
        destino, body=PRIMER_REGISTRO, scope=ambito_por_defecto(destino), now=now
    )
    if not resultado.ok:
        raise TukuHomeInvalido(f"el template no acepta el primer registro: {resultado.mensaje}")
    log = destino / "log.md"
    if log.is_file():
        previo = log.read_text(encoding="utf-8").rstrip()
        log.write_text(
            f"{previo}\n\n## {now.date().isoformat()}\n\n"
            "* **Initialization**: `tuku init` sembró el vault con el ámbito "
            "[personal](ambitos/personal/personal.md), "
            "el [libro de estilo](LIBRO-DE-ESTILO.md), "
            "un [PENDIENTES.md](PENDIENTES.md) vacío y el primer registro de "
            "[AHORA.md](AHORA.md), «Instalé Tuku».\n",
            encoding="utf-8",
        )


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
                "Siembra el vault en una carpeta propia: `tuku init <dir>`."
            )


def init(
    destino: Path | str,
    *,
    variant: str = "vanilla",
    variante: str | None = None,
    force: bool = False,
    home: Path | str | None = None,
    now: datetime | None = None,
) -> Path:
    """Siembra un vault de la `variant` en `destino` y devuelve su ruta.

    Sembrar en un directorio que ya tiene contenido se rechaza con
    `DestinoNoVacio`, salvo `force=True`, que lo reemplaza entero. Después de
    copiar escribe el primer registro, «Instalé Tuku», con `now` (el reloj si no
    se da), y la inicialización en `log.md`.
    """
    valor_variante = variante if variante is not None else variant
    destino = Path(destino).expanduser()
    _exigir_destino_permitido(destino)
    home_dir = resolver_home(home)
    variante_dir = home_dir / "template" / valor_variante
    if not variante_dir.is_dir():
        raise TukuHomeInvalido(
            f"no existe la variante {valor_variante!r} en {home_dir / 'template'}"
        )

    if destino.exists() and any(destino.iterdir()):
        if not force:
            raise DestinoNoVacio(
                f"{destino} ya tiene contenido. Usa `tuku init --force` para reemplazarlo."
            )
        shutil.rmtree(destino)

    shutil.copytree(variante_dir, destino, dirs_exist_ok=True)
    _sembrar_primer_registro(destino, now or datetime.now())
    return destino
