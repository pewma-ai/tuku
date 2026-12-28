"""The `tuku` in the PATH: runs the code of the vault one is standing in.

Installed as `~/.tuku/bin/tuku.py`, so it uses only the standard library. It walks up
from the current folder (or `--vault`) to the first one with `tuku/src/`, as `git` does
with `.git`, and runs it with `uv`. The environment and the Python caches of each vault
live in `~/.tuku/entornos/<nombre>-<huella>/`: nothing is written into the vault.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path


def find_vault(start: Path) -> Path | None:
    """The closest folder, from `start` upwards, with Tuku's code."""
    start = start.resolve()
    for folder in (start, *start.parents):
        if (folder / "tuku" / "src" / "tuku").is_dir():
            return folder
    return None


def vault_argument(argv: list[str]) -> str | None:
    """The value of `--vault`, if the command names one."""
    for i, word in enumerate(argv):
        if word == "--vault" and i + 1 < len(argv):
            return argv[i + 1]
        if word.startswith("--vault="):
            return word.removeprefix("--vault=")
    return None


def environment(vault: Path, home: Path) -> dict[str, str]:
    """The variables that keep this vault's environment and caches in `home`."""
    digest = hashlib.sha256(str(vault).encode()).hexdigest()[:8]
    folder = home / "entornos" / f"{vault.name}-{digest}"
    return {
        "TUKU_HOME": str(home),
        "TUKU_VAULT": str(vault),
        "UV_PROJECT_ENVIRONMENT": str(folder / "venv"),
        "PYTHONPYCACHEPREFIX": str(folder / "pycache"),
        "PYTHONPATH": str(vault / "tuku" / "src"),
        "PYTHONSAFEPATH": "1",
    }


def remember_vault(folder: Path, vault: Path) -> None:
    """Write which vault an environment belongs to, so it can be removed once that is gone."""
    note = folder / "vault.txt"
    if not note.is_file():
        folder.mkdir(parents=True, exist_ok=True)
        note.write_text(str(vault), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    vault = find_vault(Path(vault_argument(argv) or "."))
    if vault is None:
        print(
            "tuku: aquí no hay un vault con su código (falta tuku/src/ en esta carpeta y "
            "en las de arriba). Entra a un vault o pasa `--vault <ruta>`.",
            file=sys.stderr,
        )
        return 1
    home = Path(os.environ.get("TUKU_HOME") or "~/.tuku").expanduser().resolve()
    command = ["uv", "run", "--quiet", "--project", str(vault / "tuku")]
    command += ["python", "-m", "tuku.cli", *argv]
    variables = environment(vault, home)
    remember_vault(Path(variables["UV_PROJECT_ENVIRONMENT"]).parent, vault)
    return subprocess.run(command, env={**os.environ, **variables}).returncode


if __name__ == "__main__":
    sys.exit(main())
