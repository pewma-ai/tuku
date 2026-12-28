"""`tuku update`: the download and what is run with it."""

from __future__ import annotations

import subprocess
import tarfile
from pathlib import Path

import pytest

from tuku import latest
from tuku.init import tuku_home


def _tarball(tmp_path: Path) -> str:
    tree = tmp_path / "tree" / "tuku-devel"
    (tree / "docs").mkdir(parents=True)
    (tree / "docs" / "guide.md").write_text("nueva", "utf-8")
    with tarfile.open(tmp_path / "tuku.tar.gz", "w:gz") as tar:
        tar.add(tree, arcname="tuku-devel")
    return (tmp_path / "tuku.tar.gz").as_uri()


Runs = list[tuple[list[str], dict[str, str]]]


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> Runs:
    seen: Runs = []

    def run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        seen.append((command, dict(kwargs["env"])))  # type: ignore[call-overload]
        return subprocess.CompletedProcess(command, 0, "De la versión 1 a la 2:", "")

    monkeypatch.setattr(subprocess, "run", run)
    return seen


def test_update_runs_the_downloaded_code_and_apply_reuses_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, runs: Runs
) -> None:
    monkeypatch.setenv("TUKU_ORIGEN", _tarball(tmp_path))
    monkeypatch.setenv("PYTHONPATH", "old/src")
    download = tuku_home() / "descarga"

    compared = latest.update(tmp_path, apply=False)
    monkeypatch.setenv("TUKU_ORIGEN", "file:///no/existe.tar.gz")
    assert (download / "docs" / "guide.md").read_text("utf-8") == "nueva"
    applied = latest.update(tmp_path, apply=True)

    assert compared.ok and applied.ok
    assert not download.exists()
    assert str(tmp_path / "tuku" / latest.GUIDE) in applied.mensaje
    assert "sesión nueva" in applied.mensaje
    assert str(download / latest.GUIDE) in compared.mensaje
    assert "tuku update --apply" in compared.mensaje
    (first, env), (second, _) = runs
    assert str(download) in first and "--aplicar" not in first
    assert second[-1] == "--aplicar"
    assert "PYTHONPATH" not in env


def test_update_that_cannot_download_runs_nothing(tmp_path: Path, runs: Runs) -> None:
    said = latest.update(tmp_path, apply=False, source="file:///no/existe.tar.gz")

    assert not said.ok and "no se pudo bajar" in said.mensaje
    assert not runs
