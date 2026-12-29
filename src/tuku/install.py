"""Install Tuku: keep the original, create the vault and leave the launcher.

`uv run --project PAQUETE/tuku python -m tuku.install DESTINO`, where `PAQUETE` is the
downloaded delivery tree. From the repository, `uv run python -m tuku.install DESTINO`
builds that tree first. It is how every new vault is created. `DESTINO` may be the
folder that holds the downloaded `tuku-instalador/`.

**Qué lee y escribe:** lee el paquete; escribe en `DESTINO`, que puede tener otros
archivos y no pisa ninguno,
`~/.tuku/originales/<versión>/` y `~/.tuku/bin/`.
**A mano:** copiar el paquete a esas dos rutas y agregar el día de hoy a `AHORA.md`.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from tuku.init import (
    DestinoNoVacio,
    DestinoProhibido,
    TukuHomeInvalido,
    huella,
    init,
    original_dir,
    package_version,
    tuku_home,
    version_de_tuku,
)

_PAQUETE = Path(__file__).resolve().parent
_JUNK = shutil.ignore_patterns("__pycache__", ".venv", ".pytest_cache", ".DS_Store")

_SH = """#!/bin/sh
TUKU_HOME="${{TUKU_HOME:-{home}}}" exec uv run --no-project --quiet python "{launcher}" "$@"
"""
_CMD = """@echo off
if not defined TUKU_HOME set "TUKU_HOME={home}"
uv run --no-project --quiet python "{launcher}" %*
"""


class PaqueteInvalido(Exception):
    """The tree to install from cannot be kept as the original."""


def delivered_package(tmp: Path) -> Path:
    """The delivery tree this code belongs to; from the repository, a fresh build."""
    if not (_PAQUETE / "_dist.py").is_file():
        return _PAQUETE.parents[2]
    from tuku import _dist

    probe = _dist.build(tmp / "probe", version="0", lock=False)
    version = installed_version(version_de_tuku(), huella(probe))
    return _dist.build(tmp / "paquete", version=version)


def installed_version(declared: str, fingerprint: str) -> str:
    """The version a vault gets: a release keeps its number, a `.devN` adds its content.

    `tuku update` and the originals tell two trees apart only by this string.
    """
    base = declared.split("+")[0]
    if re.search(r"\.dev\d+$", base):
        return f"{base}+h{fingerprint[:8]}"
    return base


def keep_original(package: Path) -> Path:
    """Copy `package` to `originales/<versión>/`, which never changes once written."""
    version = package_version(package)
    if version is None:
        raise PaqueteInvalido(f"{package} no es un paquete de Tuku: falta tuku/pyproject.toml.")
    target = original_dir(version)
    if target.is_dir():
        return target
    ahora = package / "AHORA.md"
    if not ahora.is_file() or re.search(r"^## ", ahora.read_text("utf-8"), re.M):
        raise PaqueteInvalido(
            f"{package} ya se usa como vault y no sirve de original. Descarga el paquete."
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(f"{target.name}.partial")
    shutil.rmtree(partial, ignore_errors=True)
    shutil.copytree(package, partial, ignore=_JUNK)
    partial.rename(target)
    return target


def write_launcher() -> Path:
    """Leave `tuku`, `tuku.cmd` and `tuku.py` in `~/.tuku/bin/`; returns that folder."""
    home = tuku_home().resolve()
    folder = home / "bin"
    folder.mkdir(parents=True, exist_ok=True)
    launcher = folder / "tuku.py"
    shutil.copyfile(_PAQUETE / "launcher.py", launcher)
    paths = {"home": home, "launcher": launcher}
    (folder / "tuku.cmd").write_text(_CMD.format(**paths), encoding="utf-8")
    script = folder / "tuku"
    script.write_text(_SH.format(**paths), encoding="utf-8")
    script.chmod(0o755)
    return folder


def install(dest: Path, *, package: Path | None = None, now: datetime | None = None) -> Path:
    """Create a vault in `dest` from `package`; returns the launcher's folder."""
    with tempfile.TemporaryDirectory() as tmp:
        original = keep_original(package or delivered_package(Path(tmp)))
        init(dest, source=original, now=now)
    return write_launcher()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m tuku.install", description=__doc__)
    parser.add_argument("dest", type=Path, nargs="?", help="carpeta del vault nuevo")
    parser.add_argument(
        "--original-only",
        action="store_true",
        help="guarda solo el original de este paquete, para un vault traído de otra máquina",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if args.original_only == (args.dest is not None):
        parser.error("pasa la carpeta del vault nuevo o `--original-only`")
    try:
        if args.original_only:
            with tempfile.TemporaryDirectory() as tmp:
                print(f"original guardado en {keep_original(delivered_package(Path(tmp)))}.")
            return 0
        folder = install(args.dest)
    except (DestinoNoVacio, DestinoProhibido, PaqueteInvalido, TukuHomeInvalido) as error:
        print(f"tuku.install: {error}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"tuku.install: {error}", file=sys.stderr)
        return 3
    dest = args.dest.resolve()
    print(f"vault creado en {dest}. El lanzador quedó en {folder}: agrégalo al PATH.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
