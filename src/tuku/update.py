"""Update a vault to the Tuku of a downloaded package, without losing the author's changes.

`uv run --project PAQUETE python -m tuku.update VAULT` compares three versions of every
product file (the original the vault came from, the vault, the new original) and prints
what would happen. With `--apply` it does it, except for the files changed on both
sides, which are left as they are for the agent to merge with the author.

**Qué lee y escribe:** lee el paquete, el vault y `~/.tuku/originales/<versión>/`; guarda
`~/.tuku/originales/<nueva>/`. Con `--apply` escribe en el vault solo archivos de
producto, rehace `~/.tuku/bin/` y antes copia lo que cambia en
`~/.tuku/respaldos/<vault>/<fecha>/`.
**A mano:** comparar las tres carpetas y copiar según la tabla de la guía de actualizar.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path

import yaml

from tuku import agentic, renamed
from tuku.init import original_dir, package_version, tuku_home
from tuku.install import PaqueteInvalido, delivered_package, keep_original, write_launcher

ROOT_RULES = (
    "AGENTS.md",
    "LIBRO-DE-ESTILO.md",
    "ambitos/AGENTS.md",
    "notas/AGENTS.md",
    "reportes/AGENTS.md",
)
AUTHOR_DATA = frozenset(
    {
        *(f"tuku/agents/{name}.md" for name in ("PIZARRA", "TAREAS", "APRENDIDO", "BITACORA")),
        "tuku/agents/auto.toml",
    }
)
#: The doctor is never modified: it is restored even if the author changed it.
DOCTOR = "tuku/src/tuku/doctor.py"
_JUNK = frozenset({"__pycache__", ".venv", ".pytest_cache", ".DS_Store", ".runs"})


class Action(StrEnum):
    REPLACE = "reemplaza"
    ADD = "agrega"
    REMOVE = "retira"
    KEEP = "conserva"
    MERGE = "fusionar"


@dataclass(frozen=True)
class Step:
    path: str
    action: Action


class NoEsVault(Exception):
    """The folder does not carry Tuku's code."""


def _skill_origin(content: bytes) -> str | None:
    """Return the `x-tuku-origin` frontmatter value of a `SKILL.md`, or `None`."""
    try:
        text = content.decode("utf-8").replace("\r\n", "\n")
    except UnicodeDecodeError:
        return None
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    try:
        meta = yaml.safe_load(text[4:end])
    except yaml.YAMLError:
        return None
    if not isinstance(meta, dict):
        return None
    origin = meta.get("x-tuku-origin")
    return origin if isinstance(origin, str) else None


def classify(
    path: str, old: bytes | None, mine: bytes | None, new: bytes | None
) -> Action | None:
    """What to do with one product file; `None` if there is nothing to say."""
    if mine == new:
        return None
    if path == DOCTOR and new is not None:
        return Action.REPLACE
    if Path(path).name == "SKILL.md" and mine is not None and _skill_origin(mine) == "user":
        return Action.KEEP
    if old == new:
        return Action.KEEP
    if mine == old:
        if new is None:
            return Action.REMOVE
        return Action.ADD if mine is None else Action.REPLACE
    return Action.MERGE


def product_files(root: Path) -> set[str]:
    """The product files a tree (original or vault) has, as relative paths."""
    found = {name for name in ROOT_RULES if (root / name).is_file()}
    for file in (root / "tuku").rglob("*"):
        rel = file.relative_to(root)
        if not file.is_file() or _JUNK.intersection(rel.parts) or "bitacora" in rel.parts:
            continue
        if rel.as_posix() not in AUTHOR_DATA:
            found.add(rel.as_posix())
    return found


def _read(root: Path | None, rel: str) -> bytes | None:
    if root is None or not (root / rel).is_file():
        return None
    return (root / rel).read_bytes()


def _read_old(old: Path | None, rel: str) -> bytes | None:
    """The installed original of `rel`, under the name its agent had then."""
    content = _read(old, rel)
    return content if content is not None else _read(old, renamed.former_path(rel))


def _read_mine(vault: Path, rel: str) -> bytes | None:
    """The vault's file, still under the former folder until the rename is applied."""
    content = _read(vault, rel)
    return content if content is not None else _read(vault, renamed.former_path(rel))


def _write(target: Path, content: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def plan(old: Path | None, vault: Path, new: Path) -> list[Step]:
    """The steps to take `vault` to `new`. Files only the vault has are the author's."""
    paths = product_files(new)
    paths |= {renamed.current_path(rel) for rel in product_files(old)} if old else set()
    steps = []
    for rel in sorted(paths):
        action = classify(rel, _read_old(old, rel), _read_mine(vault, rel), _read(new, rel))
        if action is not None:
            steps.append(Step(rel, action))
    return steps


def apply(steps: list[Step], old: Path | None, vault: Path, new: Path, backup: Path) -> None:
    """Write the steps, keeping in `backup` what changes and what has to be merged."""
    for step in steps:
        if step.action is Action.KEEP:
            continue
        mine, theirs = _read(vault, step.path), _read(new, step.path)
        if mine is not None:
            _write(backup / "antes" / step.path, mine)
        if step.action is Action.MERGE:
            original = _read_old(old, step.path)
            for suffix, content in ((".original", original), (".nuevo", theirs)):
                if content is not None:
                    _write(backup / "conflictos" / f"{step.path}{suffix}", content)
        elif theirs is None:
            (vault / step.path).unlink()
            _remove_empty((vault / step.path).parent, stop=vault / "tuku")
        else:
            target = vault / step.path
            _write(target, theirs)
            mode = (new / step.path).stat().st_mode
            if mode & 0o111:
                os.chmod(target, mode)


def _remove_empty(folder: Path, *, stop: Path) -> None:
    """Remove `folder` and its parents, below `stop`, while nothing is left in them."""
    while folder != stop and folder.is_dir():
        if any(entry.name != ".DS_Store" for entry in folder.iterdir()):
            return
        shutil.rmtree(folder)
        folder = folder.parent


def make_logbooks(vault: Path, new: Path) -> None:
    """Create the `bitacora/` folders of the agents, which are not product files."""
    for folder in (new / "tuku" / "agents").rglob("bitacora"):
        if folder.is_dir():
            (vault / folder.relative_to(new)).mkdir(parents=True, exist_ok=True)


def remove_retired_agents(old: Path | None, vault: Path, new: Path) -> None:
    """Remove the folder of an agent Tuku retired, once nothing of the author is in it."""
    if old is None:
        return
    for agent in (old / "tuku" / "agents").iterdir():
        mine = vault / "tuku" / "agents" / agent.name
        if not agent.is_dir() or (new / "tuku" / "agents" / agent.name).is_dir():
            continue
        if mine.is_dir() and all(
            path.is_dir() or path.name in {".gitkeep", ".DS_Store"} for path in mine.rglob("*")
        ):
            shutil.rmtree(mine)


def report(steps: list[Step]) -> str:
    lines = [f"{step.action.value:<10} {step.path}" for step in steps]
    merges = sum(step.action is Action.MERGE for step in steps)
    lines.append(f"{len(steps)} archivo(s) con diferencias, {merges} por fusionar.")
    return "\n".join(lines)


#: How many backups of a vault are kept.
BACKUPS_KEPT = 5


def clean(home: Path, vault_name: str) -> str | None:
    """Remove old backups of this vault and environments of vaults that are gone.

    An environment is rebuilt on its own, so a vault that was only unreachable loses
    nothing. Originals are kept: without the one of a vault, its next update cannot
    tell what its author changed.
    """
    backups = sorted(p for p in (home / "respaldos" / vault_name).glob("*") if p.is_dir())
    old = backups[:-BACKUPS_KEPT]
    gone = [
        note.parent
        for note in (home / "entornos").glob("*/vault.txt")
        if not Path(note.read_text("utf-8").strip()).is_dir()
    ]
    for folder in (*old, *gone):
        shutil.rmtree(folder, ignore_errors=True)
    if not (old or gone):
        return None
    return (
        f"Limpieza: {len(old)} respaldo(s) antiguo(s) y {len(gone)} entorno(s) de "
        "vaults que ya no existen."
    )


def update(
    vault: Path, *, write: bool, now: datetime, package: Path | None = None
) -> tuple[str, Path | None]:
    """Compare, and with `write` apply; returns the report and the backup folder."""
    vault = vault.expanduser().resolve()
    current = package_version(vault)
    if current is None:
        raise NoEsVault(f"{vault} no es un vault con su código: falta tuku/pyproject.toml.")
    with tempfile.TemporaryDirectory() as tmp:
        new = kept = keep_original(package or delivered_package(Path(tmp)))
    version = package_version(new)
    if version == current:
        return f"El vault ya está en la versión {current}.", None

    old: Path | None = original_dir(current)
    header = f"De la versión {current} a la {version}:"
    if old is not None and not old.is_dir():
        old = None
        header += (
            f"\naviso: falta el original de {current}; todo lo que difiere se fusiona "
            "y no se retira nada."
        )
    backup = tuku_home() / "respaldos" / vault.name / f"{now:%Y-%m-%d_%H%M%S}"
    moved: list[str] = []
    if write:
        backup.mkdir(parents=True)
        moved = renamed.migrate(vault, new, backup)
    else:
        moved = [
            f"Agente renombrado: {a} → {b}; al aplicar se mueven su carpeta, sus tareas, "
            "sus marcas y sus enlaces."
            for a, b in renamed.pending(vault, new)
        ]
    steps = plan(old, vault, new)
    text = "\n".join([header, *moved, report(steps)])
    if not write:
        if old is not None:
            text += (
                f"\nPara comparar tú: el original instalado está en {old} y el nuevo en {kept}."
            )
        return f"{text}\nNo se escribió en el vault.", None
    apply(steps, old, vault, new, backup)
    make_logbooks(vault, new)
    remove_retired_agents(old, vault, new)
    merges = sum(step.action == Action.MERGE for step in steps)
    agentic.log_in_vault(
        vault,
        body=f"⚡️ tuku update: {current} → {version}, {merges} por fusionar "
        f"(respaldo {backup.name})",
        now=now,
    )
    write_launcher()
    if cleaned := clean(tuku_home(), vault.name):
        text = f"{text}\n{cleaned}"
    return f"{text}\nAplicado. Respaldo y archivos por fusionar en {backup}.", backup


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m tuku.update", description=__doc__)
    parser.add_argument("vault", type=Path, help="carpeta del vault que se actualiza")
    parser.add_argument("--apply", action="store_true", help="escribe lo que no choca")
    # Vaults installed before `--apply` run this package with the old name.
    parser.add_argument("--aplicar", dest="apply", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        text, _ = update(args.vault, write=args.apply, now=datetime.now())
    except (NoEsVault, PaqueteInvalido) as error:
        print(f"tuku.update: {error}", file=sys.stderr)
        return 1
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
