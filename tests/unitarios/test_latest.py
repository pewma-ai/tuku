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
    pulse, context = (
        applied.mensaje.index(f"`tuku {c}`") for c in ("agents pulse --check", "context")
    )
    assert pulse < context
    assert str(download / latest.GUIDE) in compared.mensaje
    assert "tuku update --apply" in compared.mensaje
    (first, env), (second, _) = runs
    assert str(download) in first and "--apply" not in first
    assert second[-1] == "--apply"
    assert "PYTHONPATH" not in env


def test_update_that_cannot_download_runs_nothing(tmp_path: Path, runs: Runs) -> None:
    said = latest.update(tmp_path, apply=False, source="file:///no/existe.tar.gz")

    assert not said.ok and "no se pudo bajar" in said.mensaje
    assert not runs


def _book(vault: Path, values: str) -> Path:
    vault.mkdir(parents=True, exist_ok=True)
    book = f"## Valores\n\n```yaml\n{values}\n```\n"
    (vault / "LIBRO-DE-ESTILO.md").write_text(book, "utf-8")
    return vault


@pytest.mark.parametrize(
    ("values", "origin_env", "branch"),
    [
        ("window_days: 7", None, "main"),
        ("update_channel: devel", None, "devel"),
        ("update_channel: devel", "file:///elsewhere.tar.gz", None),
    ],
)
def test_the_origin_is_tuku_origen_or_the_channel_of_the_book(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    runs: Runs,
    values: str,
    origin_env: str | None,
    branch: str | None,
) -> None:
    monkeypatch.delenv("TUKU_ORIGEN", raising=False)
    if origin_env:
        monkeypatch.setenv("TUKU_ORIGEN", origin_env)
    asked: list[str] = []
    monkeypatch.setattr(latest, "download", lambda origin, target: asked.append(origin))
    tuku_home().mkdir(parents=True, exist_ok=True)

    latest.update(_book(tmp_path / "vault", values), apply=False)

    assert asked == [latest.BRANCH.format(branch) if branch else origin_env]


def test_a_misspelled_channel_downloads_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, runs: Runs
) -> None:
    monkeypatch.delenv("TUKU_ORIGEN", raising=False)

    said = latest.update(_book(tmp_path / "vault", "update_channel: dvel"), apply=False)

    assert not said.ok and "`update_channel` debe ser" in said.mensaje
    assert not runs


def test_apply_refuses_the_download_compared_for_another_vault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, runs: Runs
) -> None:
    monkeypatch.setenv("TUKU_ORIGEN", _tarball(tmp_path))
    latest.update(tmp_path / "one", apply=False)

    said = latest.update(tmp_path / "two", apply=True)

    assert not said.ok and str((tmp_path / "one").resolve()) in said.mensaje
    assert len(runs) == 1
