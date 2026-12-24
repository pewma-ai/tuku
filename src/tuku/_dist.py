"""Build the tree that is delivered to a vault: the template plus `tuku/`.

The result is a complete, unused vault: the files of `template/<variant>/` and, under
`tuku/`, the code (`src/`), `docs/`, `tests/`, `pyproject.toml` and `uv.lock`. It is what
gets published per version and what `~/.tuku/originales/<versión>/` keeps to compare
against. Run it from the checkout: `uv run python -m tuku._dist DESTINO [--version V]`.

**Qué lee y escribe:** lee `template/`, `src/tuku/`, `docs/` y `tests/vault/`; escribe
`DESTINO`, que debe estar vacío.
**A mano:** copiar esas carpetas con esa forma y correr `uv lock` en `DESTINO/tuku`.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from tuku.init import version_de_tuku

_REPO = Path(__file__).resolve().parents[2]

#: Modules that only make sense in the repository.
_ONLY_REPO = ("_dist.py", "_pack.py")
_IGNORED = shutil.ignore_patterns(
    "__pycache__", "_home", "*.egg-info", ".DS_Store", *_ONLY_REPO
)

#: Runtime dependencies the code imports; their bounds come from the root `pyproject.toml`.
_RUNTIME = ("PyYAML",)

_PYPROJECT = """\
[project]
name = "tuku-vault"
version = "{version}"
requires-python = "{python}"
dependencies = {dependencies}

[dependency-groups]
dev = ["pytest>=8"]

[tool.uv]
package = false

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
addopts = ["-p", "no:cacheprovider"]
"""


def vault_pyproject(repo: Path, version: str) -> str:
    """The `pyproject.toml` of `tuku/`, with the bounds of the repository's one."""
    project = tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    dependencies = [d for d in project["dependencies"] if d.startswith(_RUNTIME)]
    listed = ", ".join(f'"{d}"' for d in dependencies)
    return _PYPROJECT.format(
        version=version, python=project["requires-python"], dependencies=f"[{listed}]"
    )


def build(
    dest: Path,
    *,
    version: str | None = None,
    variant: str = "vanilla",
    repo: Path = _REPO,
    lock: bool = True,
) -> Path:
    """Write the delivery tree in `dest`, which must not exist or be empty."""
    if dest.exists() and any(dest.iterdir()):
        raise FileExistsError(f"{dest} ya tiene contenido: elige una carpeta vacía.")
    shutil.copytree(repo / "template" / variant, dest, ignore=_IGNORED, dirs_exist_ok=True)
    product = dest / "tuku"
    for source, target in (
        ("src/tuku", "src/tuku"),
        ("docs", "docs"),
        ("tests/vault", "tests"),
    ):
        shutil.copytree(repo / source, product / target, ignore=_IGNORED)
    (product / "pyproject.toml").write_text(
        vault_pyproject(repo, version or version_de_tuku()), encoding="utf-8"
    )
    if lock:
        subprocess.run(["uv", "lock", "--quiet", "--project", str(product)], check=True)
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m tuku._dist", description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--version")
    args = parser.parse_args(argv)
    try:
        build(args.dest, version=args.version)
    except (FileExistsError, subprocess.CalledProcessError) as error:
        print(f"_dist: {error}", file=sys.stderr)
        return 1
    print(f"_dist: {args.dest} armado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
