"""The version edits of a release, for the workflow `publicar`. Standard library only.

    python3 .github/publicar.py publicar --date 2026-12-29   # 0.1.1.dev0 -> 0.2.0
    python3 .github/publicar.py abrir                        # 0.2.0 -> 0.2.1.dev0

`publicar` takes the number from the sections of the CHANGELOG entry and dates it;
`abrir` opens the next one (`--next` chooses the number instead of the next patch). Both
print the version they leave; `notas` prints the CHANGELOG entry of the current one.
Rules: RELEASING.md.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_VERSION = re.compile(r'(?m)^version = "([^"]+)"$')
_RELEASED = re.compile(r"(?m)^## \[(\d+)\.(\d+)\.(\d+)\] - \d{4}-\d{2}-\d{2}")
#: The sections of an entry and the part of X.Y.Z each one raises.
_MINOR = ("Agregado", "Cambiado", "Obsoleto", "Eliminado")
_PATCH = ("Corregido", "Seguridad")


class NotPublishable(Exception):
    """The repository is not in a state this step can work from."""


def declared(pyproject: str) -> str:
    found = _VERSION.search(pyproject)
    if found is None:
        raise NotPublishable("pyproject.toml no declara `version`.")
    return found[1]


def with_version(pyproject: str, version: str) -> str:
    return _VERSION.sub(f'version = "{version}"', pyproject, count=1)


def entry(changelog: str, version: str) -> str:
    """The text under the heading of `version`."""
    found = re.search(
        rf"(?ms)^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog
    )
    if found is None or not found[1].strip():
        raise NotPublishable(f"CHANGELOG.md no tiene cambios anotados para {version}.")
    return found[1].strip()


def _numbers(version: str) -> tuple[int, int, int]:
    found = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    if found is None:
        raise NotPublishable(f"{version} no es una versión X.Y.Z.")
    return int(found[1]), int(found[2]), int(found[3])


def required(changelog: str, version: str) -> str:
    """The lowest number the entry of `version` can be released with.

    Counted from the last release: a new minor with any of `_MINOR`, a new patch with
    only `_PATCH`. Without a previous release it is `version`.
    """
    text = entry(changelog, version)
    sections = re.findall(r"(?m)^### (.+?)\s*$", text)
    unknown = [s for s in sections if s not in _MINOR + _PATCH]
    loose = re.search(r"(?m)^\s*[-*] ", text.split("\n### ")[0])
    if unknown or not sections or (loose and not text.startswith("### ")):
        raise NotPublishable(
            f"CHANGELOG.md, {version}: cada cambio va bajo una de estas secciones: "
            f"{', '.join(f'`### {s}`' for s in _MINOR + _PATCH)}."
        )
    released = [(int(a), int(b), int(c)) for a, b, c in _RELEASED.findall(changelog)]
    if not released:
        return version
    major, minor, patch = max(released)
    if any(s in _MINOR for s in sections):
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def release(pyproject: str, changelog: str, date: str) -> tuple[str, str, str]:
    """Drop `.devN`, number and date the entry; returns the new texts and the version.

    The declared number is a floor: one raised by hand, such as 1.0.0, is kept.
    """
    current = declared(pyproject)
    opened, found = re.subn(r"\.dev\d+$", "", current)
    if not found:
        raise NotPublishable(f"{current} no es una versión de desarrollo (`.dev0`).")
    version = max(opened, required(changelog, opened), key=_numbers)
    heading = rf"(?m)^## \[{re.escape(opened)}\].*$"
    changelog = re.sub(heading, f"## [{version}] - {date}", changelog, count=1)
    return with_version(pyproject, version), changelog, version


def reopen(
    pyproject: str, changelog: str, following: str | None = None
) -> tuple[str, str, str]:
    """Move to the next `.dev0` and open its entry; returns the new texts and the version."""
    current = declared(pyproject)
    major, minor, patch = _numbers(current)
    following = following or f"{major}.{minor}.{patch + 1}"
    if _numbers(following) <= (major, minor, patch):
        raise NotPublishable(f"la siguiente versión debe ser X.Y.Z mayor que {current}.")
    first = changelog.index("\n## [") + 1
    changelog = f"{changelog[:first]}## [{following}] - sin publicar\n\n{changelog[first:]}"
    return with_version(pyproject, f"{following}.dev0"), changelog, f"{following}.dev0"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("publicar", "abrir", "notas"))
    parser.add_argument("--date")
    parser.add_argument("--next", dest="following")
    args = parser.parse_args(argv)
    pyproject, changelog = Path("pyproject.toml"), Path("CHANGELOG.md")
    texts = pyproject.read_text("utf-8"), changelog.read_text("utf-8")
    try:
        if args.step == "notas":
            print(entry(texts[1], declared(texts[0])))
            return 0
        if args.step == "publicar":
            if not args.date:
                parser.error("`publicar` necesita --date AAAA-MM-DD.")
            new_pyproject, new_changelog, version = release(*texts, args.date)
        else:
            new_pyproject, new_changelog, version = reopen(*texts, args.following)
    except NotPublishable as error:
        print(f"publicar: {error}", file=sys.stderr)
        return 1
    pyproject.write_text(new_pyproject, "utf-8")
    changelog.write_text(new_changelog, "utf-8")
    print(version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
