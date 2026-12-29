"""Carry a vault over the agents Tuku renamed: folders, tasks, board and links.

`tuku update` runs it before comparing, so the files of a renamed agent are compared
under their new path and what the author kept there moves along. Nothing of the author
is overwritten; every file it changes is first copied to the backup.

**Qué lee y escribe:** `tuku/agents/`, `TAREAS.md`, `PIZARRA.md` y los enlaces de los
`.md` del vault.
**A mano:** mover las carpetas, cambiar el nombre en esas dos tablas y corregir los
enlaces que señale `tuku doctor`.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from tuku import archivo
from tuku.agentic_core import RENAMED

AGENTS = "tuku/agents"
_FORMER = "|".join(RENAMED)
_TASK = re.compile(rf"^(\|[^|\n]*\|[^|\n]*\|[ \t]*)({_FORMER})([ \t]*\|)", re.MULTILINE)
_MARK = re.compile(rf"\b({_FORMER}):")
_LINK = re.compile(r"(\]\()([^)\s#]+)")


def former_path(rel: str) -> str:
    """Where `rel` lived before its agent was renamed; `rel` itself if it was not."""
    for former, current in RENAMED.items():
        if rel.startswith(f"{AGENTS}/{current}/"):
            return rel.replace(f"{AGENTS}/{current}/", f"{AGENTS}/{former}/", 1)
    return rel


def current_path(rel: str) -> str:
    """Where `rel` lives now that its agent may have been renamed."""
    for former, current in RENAMED.items():
        if rel.startswith(f"{AGENTS}/{former}/"):
            return rel.replace(f"{AGENTS}/{former}/", f"{AGENTS}/{current}/", 1)
    return rel


def pending(vault: Path, new: Path) -> list[tuple[str, str]]:
    """The renames `vault` still has a folder for and `new` asks for."""
    return [
        (former, current)
        for former, current in RENAMED.items()
        if (vault / AGENTS / former).is_dir() and (new / AGENTS / current).is_dir()
    ]


def _same_but_for_names(first: bytes, second: bytes) -> bool:
    def plain(content: bytes) -> str:
        text = content.decode("utf-8", "replace").casefold()
        for former, current in RENAMED.items():
            text = text.replace(former, current)
        return text

    return plain(first) == plain(second)


def _keep(backup: Path, vault: Path, file: Path) -> None:
    target = backup / "antes" / file.relative_to(vault)
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, target)


def _move_folder(vault: Path, former: str, current: str, backup: Path) -> list[str]:
    """Move what is in the former folder; returns what stays because both differ."""
    folder = vault / AGENTS / former
    stays = []
    for file in sorted(p for p in folder.rglob("*") if p.is_file()):
        target = vault / AGENTS / current / file.relative_to(folder)
        _keep(backup, vault, file)
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            file.rename(target)
        elif file.name in {".gitkeep", ".DS_Store"} or _same_but_for_names(
            file.read_bytes(), target.read_bytes()
        ):
            file.unlink()
        else:
            stays.append(file.relative_to(vault).as_posix())
    for sub in sorted((p for p in folder.rglob("*") if p.is_dir()), reverse=True):
        if not any(sub.iterdir()):
            sub.rmdir()
    if not any(folder.iterdir()):
        folder.rmdir()
    return stays


def _relink(vault: Path, file: Path, text: str) -> str:
    """Point to the new folder the links of `file` that lead into a former one."""

    def fix(match: re.Match[str]) -> str:
        target = match[2]
        path = (file.parent / target).resolve()
        for former, current in RENAMED.items():
            old = (vault / AGENTS / former).resolve()
            if path.is_relative_to(old) and not path.exists():
                return match[1] + target.replace(f"{former}/", f"{current}/", 1)
        return match[0]

    return _LINK.sub(fix, text)


def migrate(vault: Path, new: Path, backup: Path) -> list[str]:
    """Apply the pending renames to `vault`; returns what to tell the person."""
    renames = pending(vault, new)
    said = []
    for former, current in renames:
        stays = _move_folder(vault, former, current, backup)
        said.append(f"Agente renombrado: {former} → {current}.")
        if stays:
            said.append(
                f"Quedan en {former}/ porque difieren de los de {current}/: "
                f"{', '.join(stays)}. Revísalos con el usuario."
            )
    for file in archivo.vault_markdown(vault):
        rel = file.relative_to(vault).as_posix()
        if rel.startswith("reportes/bitacoras/"):
            continue
        text = archivo.leer(file)
        changed = _relink(vault, file, text)
        if rel == f"{AGENTS}/TAREAS.md":
            changed = _TASK.sub(lambda m: m[1] + RENAMED[m[2]] + m[3], changed)
        if rel == f"{AGENTS}/PIZARRA.md":
            head, mark, body = changed.partition("\n> ")
            changed = _MARK.sub(lambda m: f"{RENAMED[m[1]]}:", head) + mark + body
        if changed != text:
            _keep(backup, vault, file)
            file.write_text(changed, encoding="utf-8")
    return said
