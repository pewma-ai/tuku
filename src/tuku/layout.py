"""The layout of `reportes/`: every report lives in the folder of its type.

`reportes/bitacoras/` holds the yearly logbooks and `reportes/periodos/` the plan and
report of each period; any other type has its own folder, such as `reportes/mom/`.
Vaults with `bitacoras/` at the root or reports loose in `reportes/` are moved by the
first command that writes (`migrate_vault`): the files change place and the links that
go in and out of them are recalculated.

`plan_migration` is a pure planner over text; running it on its own result moves nothing.

**Qué lee y escribe:** lee los `.md` del vault solo si hay algo que mover; mueve
`bitacoras/*.md` a `reportes/bitacoras/`, `reportes/*_<período>.md` a
`reportes/periodos/` y `reportes/*_mom.md` a `reportes/mom/` (sin el sufijo), y reescribe
los links que apuntan a ellos.
**A mano:** mover los archivos a esas carpetas y corregir sus links y los que los apuntan.
"""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

from tuku import archivo, link
from tuku.archive import LOGBOOK_DIR
from tuku.report_core import PERIOD_DIR, REPORT_DIR

#: Where the logbooks of older vaults live.
OLD_LOGBOOK_DIR = "bitacoras"
MOM_DIR = f"{REPORT_DIR}/mom"
#: Files that describe `reportes/` itself.
_OWN_FILES = frozenset({"AGENTS.md", "README.md", "index.md"})

_DATES = r"\d{4}-\d{2}-\d{2}(?:_\d{4}-\d{2}-\d{2})?"
_MOM = re.compile(rf"^{_DATES}[-_][^_]+_mom\.md$")
_PERIOD = re.compile(rf"^{_DATES}[-_][^_]+\.md$")
_REPORT_TYPE = re.compile(r'^type:\s*"?Report"?\s*$', re.MULTILINE)


@dataclass(frozen=True)
class Migration:
    """`moves` maps old to new path, `texts` the new text of every file to write."""

    moves: Mapping[str, str] = field(default_factory=dict)
    texts: Mapping[str, str] = field(default_factory=dict)
    conflicts: tuple[str, ...] = ()


def destination(rel: str, text: str) -> str | None:
    """Where the file `rel` belongs, or `None` if it stays where it is."""
    folder, _, name = rel.rpartition("/")
    if folder == OLD_LOGBOOK_DIR:
        return f"{LOGBOOK_DIR}/{name}"
    if folder != REPORT_DIR or name in _OWN_FILES:
        return None
    if _MOM.match(name):
        return f"{MOM_DIR}/{name.removesuffix('_mom.md')}.md"
    if _PERIOD.match(name) and _REPORT_TYPE.search(text):
        return f"{PERIOD_DIR}/{name}"
    return None


def plan_migration(files: Mapping[str, str]) -> Migration:
    """The migration of a vault whose markdown files are `files`, by relative path."""
    wanted = {
        rel: new for rel, text in files.items() if (new := destination(rel, text)) is not None
    }
    if not wanted:
        return Migration()
    # A transclusion names its file without `.md`.
    targets = dict(wanted)
    targets |= {old.removesuffix(".md"): new.removesuffix(".md") for old, new in wanted.items()}
    moves: dict[str, str] = {}
    texts: dict[str, str] = {}
    conflicts: list[str] = []
    for old, new in wanted.items():
        text = link.reubicar(files[old], old, new, targets)
        if new in files and _unsealed(files[new]) != _unsealed(text):
            conflicts.append(old)
            continue
        moves[old] = new
        texts[new] = text

    needles = {
        f"{OLD_LOGBOOK_DIR}/"
        if old.startswith(f"{OLD_LOGBOOK_DIR}/")
        else old.rpartition("/")[2].removesuffix(".md")
        for old in moves
    }
    for rel, text in files.items():
        if rel in wanted or rel in moves.values():
            continue
        if not any(n in unquote(text) for n in needles):
            continue
        new_text = link.reubicar(text, rel, rel, targets)
        for old, new in moves.items():
            new_text = new_text.replace(
                f"Autogenerado desde {old}", f"Autogenerado desde {new}"
            )
        if new_text != text:
            texts[rel] = new_text
    return Migration(moves, texts, tuple(sorted(conflicts)))


def _unsealed(text: str) -> str:
    return re.sub(rf"^{archivo.SELLO}: .*\n", "", text, flags=re.MULTILINE)


def pending(vault: Path) -> list[str]:
    """The files that are not in the folder of their type, by name only."""
    old = sorted((vault / OLD_LOGBOOK_DIR).glob("*.md"))
    loose = sorted(p for p in (vault / REPORT_DIR).glob("*.md") if p.name not in _OWN_FILES)
    return [p.relative_to(vault).as_posix() for p in (*old, *loose)]


def lint_layout(vault: Path) -> list[str]:
    """One warning for each file that is not in the folder of its type."""
    findings = []
    for rel in pending(vault):
        new = destination(rel, (vault / rel).read_text(encoding="utf-8"))
        if new is None:
            findings.append(
                f"{rel}: aviso: un reporte vive en `{REPORT_DIR}/<tipo>/`. Muévelo a la "
                "carpeta de su tipo."
            )
        elif (vault / new).exists():
            findings.append(
                f"{rel}: aviso: ya existe `{new}` con otro contenido. Junta los dos a mano "
                f"y borra `{rel}`."
            )
        else:
            findings.append(
                f"{rel}: aviso: va en `{new}`. El siguiente comando que escribe lo mueve."
            )
    return findings


def migrate_vault(vault: Path) -> None:
    """Moves what is out of place; with nothing to move it reads and writes nothing."""
    if not pending(vault):
        return
    files = {
        p.relative_to(vault).as_posix(): archivo.leer(p) for p in archivo.vault_markdown(vault)
    }
    migration = plan_migration(files)
    for rel in migration.conflicts:
        print(f"tuku: {rel}: aviso: no lo muevo, su destino ya existe.", file=sys.stderr)
    # Referencing files go first: if this stops halfway, the next run finishes the move.
    moved = set(migration.moves.values())
    for rel, text in migration.texts.items():
        if rel not in moved:
            archivo.escribir(vault / rel, text, conservar_fecha=True)
    for old, new in migration.moves.items():
        source, target = vault / old, vault / new
        if archivo.sello_valido(files[old]) is False:
            print(
                f"tuku: {old}: aviso: estaba editada fuera de `tuku`; se vuelve a sellar.",
                file=sys.stderr,
            )
        stat = source.stat()
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            archivo.escribir(target, migration.texts[new])
            os.utime(target, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        source.chmod(0o644)
        source.unlink()
        print(f"tuku: moví {old} a {new}.", file=sys.stderr)
    _remove_if_empty(vault / OLD_LOGBOOK_DIR)


def _remove_if_empty(folder: Path) -> None:
    if not folder.is_dir() or any(p.name != ".DS_Store" for p in folder.iterdir()):
        return
    (folder / ".DS_Store").unlink(missing_ok=True)
    folder.rmdir()
