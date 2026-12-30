"""Fast regeneration of OKF 0.3 `index.md` and `notas/index.md`.

Designed for minimal I/O: reads each file line-by-line only up to the closing
`---` of its frontmatter (never reading the body or invoking a full YAML parser)
and scans directories directly with `os.scandir`.
"""

from __future__ import annotations

import os
from itertools import takewhile
from pathlib import Path
from urllib.parse import quote

from tuku import archivo
from tuku.scope_tree import ARCHIVED, NO_FOCUS

_IGNORED_NOTE_FILES = frozenset({"index.md", "AGENTS.md"})
_DAILY_FILES = ("AHORA.md", "PENDIENTES.md", "ambitos/RESUMEN-AMBITOS.md")
_ASSISTANT_FILES = (
    "tuku/agents/GUIA_DE_AGENTES.md",
    "tuku/agents/TAREAS.md",
    "tuku/agents/PIZARRA.md",
    "tuku/agents/BITACORA.md",
    "tuku/agents/CADENCIAS_AGENTES.md",
    "tuku/agents/APRENDIDO.md",
)
_ASSISTANT_LAYOUT_NOTES = (
    "* `tuku/agents/<AGENTE>/AGENTS.md` - rol, personalidad y límites de cada agente.",
    "* `tuku/agents/<AGENTE>/skills/*` - procedimientos y comandos específicos de cada agente.",
    "* `tuku/agents/<AGENTE>/bitacora/*` - registro de tareas agénticas ejecutadas "
    "por cada agente.",
)


def _unquote(value: str) -> str:
    """Strip a single pair of matching YAML quotes from a scalar string."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        inner = value[1:-1]
        return inner.replace('\\"', '"') if value[0] == '"' else inner
    return value


def read_frontmatter_fields(path: Path, keys: tuple[str, ...]) -> dict[str, str]:
    """Read only the requested scalar keys from `path`'s frontmatter, stopping at `---`."""
    out: dict[str, str] = {}
    want = len(keys)
    try:
        with path.open("r", encoding="utf-8") as fh:
            first = fh.readline()
            if first.rstrip("\r\n") != "---":
                return out
            for line in fh:
                stripped = line.rstrip("\r\n")
                if stripped == "---":
                    break
                key, sep, rest = stripped.partition(":")
                if sep and key in keys:
                    val = _unquote(rest.strip())
                    if val:
                        out[key] = val
                    if len(out) == want:
                        break
    except OSError:
        pass
    return out


def _existing_frontmatter(text: str | None) -> str | None:
    """Return the verbatim frontmatter block (including trailing newline) if present."""
    if not text or not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 3)
    if end != -1:
        return text[: end + 5]
    if text.endswith("\n---"):
        return text + "\n"
    return None


def _subfolders(folder: Path) -> list[str]:
    """Sorted names of the folders in `folder`, without hidden ones or the archive."""
    try:
        with os.scandir(folder) as it:
            return sorted(
                entry.name
                for entry in it
                if entry.is_dir(follow_symlinks=False)
                and not entry.name.startswith(".")
                and entry.name != ARCHIVED
            )
    except OSError:
        return []


def _entry(title: str, target: str, description: str | None = None) -> str:
    """One OKF 0.3 index entry: `* [Title](url) - description`."""
    line = f"* [{title}]({quote(target, safe='/#')})"
    return f"{line} - {description}" if description else line


def _scope_tree(vault: Path, folder: Path) -> list[str]:
    """Nested entries of the active scopes under `folder`; a paused one hides its branch.

    A folder without a page only groups, and appears when it holds an active scope.
    """
    lines: list[str] = []
    for name in _subfolders(folder):
        sub = folder / name
        page = sub / f"{name}.md"
        if page.is_file():
            meta = read_frontmatter_fields(
                page, ("description", "x-tuku-focus", "x-tuku-status")
            )
            if meta.get("x-tuku-status") == "pausado":
                continue
            focus = meta.get("x-tuku-focus")
            description = meta.get("description") or (
                f"Foco: {focus}" if focus and focus != NO_FOCUS else None
            )
            line = _entry(name, page.relative_to(vault).as_posix(), description)
            children = _scope_tree(vault, sub)
        else:
            children = _scope_tree(vault, sub)
            if not children:
                continue
            line = f"* {name}/"
        lines.append(line)
        lines.extend(f"  {child}" for child in children)
    return lines


def _list_notes(notes_dir: Path) -> list[str]:
    """Sorted filenames of `.md` notes in `notas/`, excluding `index.md` and `AGENTS.md`."""
    names: list[str] = []
    try:
        with os.scandir(notes_dir) as it:
            for entry in it:
                name = entry.name
                if (
                    name.endswith(".md")
                    and not name.startswith(".")
                    and name not in _IGNORED_NOTE_FILES
                    and entry.is_file(follow_symlinks=False)
                ):
                    names.append(name)
    except OSError:
        return []
    names.sort()
    return names


def _file_bullet(vault: Path, rel: str) -> str | None:
    path = vault / rel
    if not path.is_file():
        return None
    desc = read_frontmatter_fields(path, ("description",)).get("description")
    return _entry(rel, rel, desc)


def _chapter_lines(existing: str | None) -> list[str]:
    """The hand-written chapter list nested under the stylebook bullet, to keep it."""
    lines = (existing or "").splitlines()
    for i, line in enumerate(lines):
        if line[2:].startswith("[LIBRO-DE-ESTILO.md]"):
            return list(takewhile(lambda nested: nested.startswith("  "), lines[i + 1 :]))
    return []


def _plural(count: int, singular: str, plural: str) -> str:
    return f"{count} {singular if count == 1 else plural}"


def render_notes_index(notes_dir: Path, note_files: list[str]) -> str:
    """Build `notas/index.md`; OKF gives an index in a subdirectory no frontmatter."""
    lines = ["# Notas"]
    if note_files:
        lines.append("")
        for filename in note_files:
            meta = read_frontmatter_fields(notes_dir / filename, ("scope", "description"))
            scope = f"(`{meta['scope']}`)" if meta.get("scope") else ""
            description = " ".join(filter(None, (scope, meta.get("description"))))
            lines.append(_entry(filename[:-3], filename, description))
    archived_dir = notes_dir / ARCHIVED
    if archived_dir.is_dir():
        count = _plural(len(_list_notes(archived_dir)), "archivada", "archivadas")
        lines += ["", "## Archivadas", "", _entry(f"{ARCHIVED}/", f"{ARCHIVED}/", count)]
    return "\n".join(lines) + "\n"


def render_root_index(
    vault: Path,
    *,
    has_notes: bool,
    note_count: int,
    existing: str | None,
) -> str:
    """Build root `index.md`, preserving existing frontmatter verbatim."""
    title_val = f'"{vault.name}"' if any(c in vault.name for c in " :.,;!?()/") else vault.name
    fm = _existing_frontmatter(existing) or (
        f'---\nokf_version: "0.3"\ntitle: {title_val}\n---\n'
    )
    sections: list[str] = []

    daily = [b for rel in _DAILY_FILES if (b := _file_bullet(vault, rel)) is not None]
    if daily:
        sections.append("# Operación diaria\n\n" + "\n".join(daily))

    if scopes := _scope_tree(vault, vault / "ambitos"):
        sections.append("# Ámbitos\n\n" + "\n".join(scopes))

    if has_notes:
        count = _plural(note_count, "nota", "notas")
        sections.append(f"# Conocimiento\n\n* [notas/](notas/) ({count})")

    if (reports := vault / "reportes").is_dir():
        lines = [_entry("reportes/", "reportes/")]
        lines += [
            "  " + _entry(f"reportes/{name}/", f"reportes/{name}/")
            for name in _subfolders(reports)
        ]
        sections.append("# Reportes\n\n" + "\n".join(lines))

    assistant = [b for rel in _ASSISTANT_FILES if (b := _file_bullet(vault, rel)) is not None]
    if assistant:
        assistant.extend(_ASSISTANT_LAYOUT_NOTES)
        sections.append("# Agentes\n\n" + "\n".join(assistant))

    if (rules := _file_bullet(vault, "LIBRO-DE-ESTILO.md")) is not None:
        sections.append("# Reglas\n\n" + "\n".join([rules, *_chapter_lines(existing)]))

    body = "\n\n".join(sections)
    return f"{fm}\n{body}\n" if body else fm


def _write_if_changed(path: Path, content: str, existing: str | None) -> bool:
    if content == existing:
        return False
    archivo.escribir(path, content, conservar_fecha=True)
    return True


def regenerate(vault: Path) -> list[Path]:
    """Regenerate `index.md` and `notas/index.md` (if `notas/` exists).

    Writes only files whose content changed and returns their paths.
    """
    changed: list[Path] = []
    notes_dir = vault / "notas"
    has_notes = notes_dir.is_dir()
    note_files = _list_notes(notes_dir) if has_notes else []

    if has_notes:
        notes_index = notes_dir / "index.md"
        prev_notes = notes_index.read_text(encoding="utf-8") if notes_index.is_file() else None
        new_notes = render_notes_index(notes_dir, note_files)
        if _write_if_changed(notes_index, new_notes, prev_notes):
            changed.append(notes_index)

    root_index = vault / "index.md"
    prev_root = root_index.read_text(encoding="utf-8") if root_index.is_file() else None
    new_root = render_root_index(
        vault,
        has_notes=has_notes,
        note_count=len(note_files),
        existing=prev_root,
    )
    if _write_if_changed(root_index, new_root, prev_root):
        changed.append(root_index)

    return changed
