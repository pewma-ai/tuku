"""La instalación: original, vault, lanzador y el entorno fuera del vault."""

from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import pytest

from tuku import _dist, archivo, install, launcher
from tuku.init import DestinoNoVacio, original_dir, tuku_home

NOW = datetime(2026, 8, 10, 7, 50)


def _package(tmp_path: Path, version: str, *, lock: bool = False) -> Path:
    return _dist.build(tmp_path / f"pkg-{version}", version=version, lock=lock)


def test_install_keeps_original_creates_vault_and_launcher(tmp_path: Path) -> None:
    folder = install.install(tmp_path / "v", package=_package(tmp_path, "1.0"), now=NOW)

    assert "Instalé Tuku." in (tmp_path / "v" / "AHORA.md").read_text("utf-8")
    assert "Instalé Tuku." not in (original_dir("1.0") / "AHORA.md").read_text("utf-8")
    assert (original_dir("1.0") / "tuku" / "src" / "tuku" / "doctor.py").is_file()
    assert folder == tuku_home().resolve() / "bin"
    assert os.access(folder / "tuku", os.X_OK)
    assert (folder / "tuku.py").is_file() and (folder / "tuku.cmd").is_file()


def test_a_used_vault_is_not_an_original(tmp_path: Path) -> None:
    install.install(tmp_path / "v", package=_package(tmp_path, "1.0"), now=NOW)
    shutil.rmtree(original_dir("1.0"))

    with pytest.raises(install.PaqueteInvalido):
        install.keep_original(tmp_path / "v")


def test_launcher_finds_the_vault_from_inside(tmp_path: Path) -> None:
    (tmp_path / "v" / "tuku" / "src" / "tuku").mkdir(parents=True)
    (tmp_path / "v" / "notas").mkdir()

    assert launcher.find_vault(tmp_path / "v" / "notas") == (tmp_path / "v").resolve()
    assert launcher.find_vault(tmp_path) is None
    assert launcher.vault_argument(["doctor", "--vault=x"]) == "x"
    env = launcher.environment(tmp_path / "v", tmp_path / "home")
    for key in ("UV_PROJECT_ENVIRONMENT", "PYTHONPYCACHEPREFIX"):
        assert Path(env[key]).is_relative_to(tmp_path / "home" / "entornos")


@pytest.mark.lento
def test_two_versions_run_side_by_side_without_environment_files(tmp_path: Path) -> None:
    vaults = {}
    packages = {"1.0": _package(tmp_path, "1.0", lock=True), "2.0": _package(tmp_path, "2.0")}
    # The second lock differs only in the version of `tuku-vault`: one resolution is enough.
    lock = (packages["1.0"] / "tuku" / "uv.lock").read_text("utf-8")
    own = 'name = "tuku-vault"\nversion = "1.0"'
    assert own in lock
    (packages["2.0"] / "tuku" / "uv.lock").write_text(
        lock.replace(own, own.replace("1.0", "2.0")), "utf-8"
    )
    for version, package in packages.items():
        folder = install.install(tmp_path / f"v{version}", package=package, now=NOW)
        vaults[version] = tmp_path / f"v{version}"
    for version, vault in vaults.items():
        run = subprocess.run(
            [str(folder / "tuku"), "doctor"], cwd=vault, capture_output=True, text=True
        )
        assert run.returncode == 0, run.stdout + run.stderr
        assert f'version = "{version}"' in (vault / "tuku" / "pyproject.toml").read_text()
        junk = [p for p in vault.rglob("*") if p.name in (".venv", "__pycache__")]
        assert not junk, junk
    assert len(list((tuku_home() / "entornos").iterdir())) == 2


def test_install_into_the_folder_that_holds_the_installer(tmp_path: Path) -> None:
    dest = tmp_path / "v"
    installer = dest / "tuku-instalador"
    shutil.copytree(_package(tmp_path, "1.0"), installer)
    (installer / "sin-frontmatter.md").write_text("x", "utf-8")
    (dest / ".claude").mkdir()
    (dest / ".claude" / "settings.local.json").write_text("{}", "utf-8")

    install.install(dest, package=installer, now=NOW)

    assert (dest / "AHORA.md").is_file() and installer.is_dir()
    assert (dest / ".claude" / "settings.local.json").read_text("utf-8") == "{}"
    assert installer not in {p.parent for p in archivo.vault_markdown(dest)}


@pytest.mark.parametrize("existing", ["AGENTS.md", ".claude/settings.json", "notas"])
def test_install_rejects_a_folder_with_something_to_lose(tmp_path: Path, existing: str) -> None:
    file = tmp_path / "v" / existing
    file.parent.mkdir(parents=True)
    file.write_text("mío", "utf-8")

    with pytest.raises(DestinoNoVacio):
        install.install(tmp_path / "v", package=_package(tmp_path, "1.0"), now=NOW)

    assert file.read_text("utf-8") == "mío"


def test_install_keeps_the_files_the_folder_already_has(tmp_path: Path) -> None:
    file = tmp_path / "v" / "apuntes.md"
    file.parent.mkdir(parents=True)
    file.write_text("mío", "utf-8")

    install.install(tmp_path / "v", package=_package(tmp_path, "1.0"), now=NOW)

    assert file.read_text("utf-8") == "mío"
    assert (tmp_path / "v" / "AHORA.md").is_file()


@pytest.mark.parametrize(
    ("declared", "expected"),
    [
        ("0.1.0", "0.1.0"),
        ("0.2.0.dev0", "0.2.0.dev0+h0b8ea179"),
        ("0.2.0.dev0+hanterior", "0.2.0.dev0+h0b8ea179"),
    ],
)
def test_only_a_development_version_carries_the_fingerprint(
    declared: str, expected: str
) -> None:
    assert install.installed_version(declared, "0b8ea179ffff") == expected
