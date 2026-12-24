"""El árbol que se entrega a un vault: plantilla más `tuku/`."""

from __future__ import annotations

import tomllib
from pathlib import Path

from tuku import _dist


def test_build_delivers_template_and_tuku(tmp_path: Path) -> None:
    out = _dist.build(tmp_path / "pkg", version="1.2.3", lock=False)

    for rel in ("AGENTS.md", ".gitignore", "tuku/agents/TAREAS.md", "tuku/docs/brief.md"):
        assert (out / rel).is_file(), rel
    assert (out / "tuku" / "src" / "tuku" / "doctor.py").is_file()
    assert (out / "tuku" / "tests").is_dir()
    for absent in ("corpus", "devel", "spec"):
        assert not (out / "tuku" / absent).exists()
    assert not list(out.rglob("__pycache__"))
    assert not (out / "tuku" / "src" / "tuku" / "_dist.py").exists()

    project = tomllib.loads((out / "tuku" / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["version"] == "1.2.3"
    assert [d for d in project["project"]["dependencies"] if d.startswith("PyYAML")]
