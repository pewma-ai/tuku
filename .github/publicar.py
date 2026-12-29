"""The version edits of a release, for the workflow `publicar`. Standard library only.

    python3 .github/publicar.py publicar --date 2026-12-29   # 0.1.0.dev0 -> 0.1.0
    python3 .github/publicar.py abrir                        # 0.1.0 -> 0.2.0.dev0

`publicar` also dates the CHANGELOG entry; `abrir` opens the next one (`--next` chooses
the number instead of the next minor). Both print the version they leave; `notas` prints
the CHANGELOG entry of the current one. Rules: DEVEL.md, «Versiones y publicación».
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_VERSION = re.compile(r'(?m)^version = "([^"]+)"$')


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


def release(pyproject: str, changelog: str, date: str) -> tuple[str, str, str]:
    """Drop `.devN` and date the entry; returns the new texts and the version."""
    current = declared(pyproject)
    version, found = re.subn(r"\.dev\d+$", "", current)
    if not found:
        raise NotPublishable(f"{current} no es una versión de desarrollo (`.dev0`).")
    entry(changelog, version)
    heading = rf"(?m)^## \[{re.escape(version)}\].*$"
    changelog = re.sub(heading, f"## [{version}] - {date}", changelog, count=1)
    return with_version(pyproject, version), changelog, version


def reopen(
    pyproject: str, changelog: str, following: str | None = None
) -> tuple[str, str, str]:
    """Move to the next `.dev0` and open its entry; returns the new texts and the version."""
    current = declared(pyproject)
    number = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", current)
    if number is None:
        raise NotPublishable(f"{current} no es una versión publicada (X.Y.Z).")
    following = following or f"{number[1]}.{int(number[2]) + 1}.0"
    parts = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", following)
    if parts is None or [int(p) for p in parts.groups()] <= [int(p) for p in number.groups()]:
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
