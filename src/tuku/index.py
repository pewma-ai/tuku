"""Fast regeneration of OKF 0.3 `index.md` and `notas/index.md`.

Designed for minimal I/O: reads each file line-by-line only up to the closing
`---` of its frontmatter (never reading the body or invoking a full YAML parser)
and scans directories directly with `os.scandir`.
"""

from __future__ import annotations

import os
from itertools import takewhile
from pathlib import Path

from tuku import archivo
from tuku.scope_tree import ARCHIVED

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
    "- `tuku/agents/<AGENTE>/AGENTS.md`: rol, personalidad y límites de cada agente.",
    "- `tuku/agents/<AGENTE>/skills/*`: procedimientos y comandos específicos de cada agente.",
    "- `tuku/agents/<AGENTE>/bitacora/*`: registro de tareas agénticas ejecutadas "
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


def _count_subscopes(root_dir: str) -> int:
    """Count descendant scope directories (`<name>/<name>.md`) using `os.scandir`."""
    count = 0
    stack = [root_dir]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    name = entry.name
                    if name.startswith(".") or name == ARCHIVED:
                        continue
                    if os.path.isfile(os.path.join(entry.path, f"{name}.md")):
                        count += 1
                    stack.append(entry.path)
        except OSError:
            continue
    return count


def _count_archived(archived_dir: Path) -> int:
    """Count archived scopes (directories or flat `.md` files) under `ambitos/ARCHIVADOS/`."""
    count = 0
    try:
        with os.scandir(archived_dir) as it:
            for entry in it:
                name = entry.name
                if name.startswith("."):
                    continue
                if entry.is_dir(follow_symlinks=False) or (
                    name.endswith(".md") and name not in _IGNORED_NOTE_FILES
                ):
                    count += 1
    except OSError:
        pass
    return count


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
    return f"- [{rel}]({rel}): {desc}" if desc else f"- [{rel}]({rel})"


def _chapter_lines(existing: str | None) -> list[str]:
    """The hand-written chapter list nested under the stylebook bullet, to keep it."""
    lines = (existing or "").splitlines()
    for i, line in enumerate(lines):
        if line[2:].startswith("[LIBRO-DE-ESTILO.md]"):
            return list(takewhile(lambda nested: nested.startswith("  "), lines[i + 1 :]))
    return []


def _plural(count: int, singular: str, plural: str) -> str:
    return f"{count} {singular if count == 1 else plural}"


def render_notes_index(notes_dir: Path, note_files: list[str], existing: str | None) -> str:
    """Build `notas/index.md`, preserving existing frontmatter verbatim."""
    fm = _existing_frontmatter(existing) or (
        '---\nokf_version: "0.3"\ntitle: Notas\n'
        'description: "Índice de notas del vault."\n---\n'
    )
    lines = ["# Notas"]
    if note_files:
        lines.append("")
        for filename in note_files:
            meta = read_frontmatter_fields(notes_dir / filename, ("scope", "description"))
            stem = filename[:-3]
            item = f"- [{stem}]({filename})"
            if scope := meta.get("scope"):
                item += f" (`{scope}`)"
            if desc := meta.get("description"):
                item += f": {desc}"
            lines.append(item)
    archived_dir = notes_dir / ARCHIVED
    if archived_dir.is_dir():
        archived_files = _list_notes(archived_dir)
        lines.append("")
        lines.append("## Archivadas")
        lines.append("")
        lines.append(
            f"- [{ARCHIVED}/]({ARCHIVED}/) "
            f"({_plural(len(archived_files), 'archivada', 'archivadas')})"
        )
    return fm + "\n" + "\n".join(lines) + "\n"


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

    ambitos_dir = vault / "ambitos"
    if ambitos_dir.is_dir():
        root_scopes: list[tuple[str, str]] = []
        has_archived = False
        try:
            with os.scandir(ambitos_dir) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    name = entry.name
                    if name.startswith("."):
                        continue
                    if name == ARCHIVED:
                        has_archived = True
                        continue
                    page_path = os.path.join(entry.path, f"{name}.md")
                    if os.path.isfile(page_path):
                        root_scopes.append((name, entry.path))
        except OSError:
            pass
        root_scopes.sort(key=lambda item: item[0])

        scope_lines: list[str] = []
        for name, dir_path in root_scopes:
            rel = f"ambitos/{name}/{name}.md"
            desc = read_frontmatter_fields(Path(dir_path) / f"{name}.md", ("description",)).get(
                "description"
            )
            sub_count = _count_subscopes(dir_path)
            line = f"- [{name}]({rel})"
            if sub_count:
                line += f" ({_plural(sub_count, 'subámbito', 'subámbitos')})"
            if desc:
                line += f": {desc}"
            scope_lines.append(line)

        if has_archived:
            archived_count = _count_archived(ambitos_dir / ARCHIVED)
            scope_lines.append(
                f"- [ambitos/{ARCHIVED}/](ambitos/{ARCHIVED}/) "
                f"({_plural(archived_count, 'archivado', 'archivados')})"
            )

        if scope_lines:
            sections.append("# Ámbitos\n\n" + "\n".join(scope_lines))

    if has_notes:
        sections.append(
            "# Conocimiento\n\n"
            f"- [notas/index.md](notas/index.md) ({_plural(note_count, 'nota', 'notas')})"
        )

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
        new_notes = render_notes_index(notes_dir, note_files, prev_notes)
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
