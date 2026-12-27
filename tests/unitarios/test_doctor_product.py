"""El doctor sobre el código que lleva el vault."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from tuku import _dist, doctor, install
from tuku.init import original_dir

NOW = datetime(2026, 8, 10, 7, 50)


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    package = _dist.build(tmp_path / "pkg", version="1.0", lock=False)
    install.install(tmp_path / "v", package=package, now=NOW)
    return tmp_path / "v"


def test_untouched_code_is_healthy(vault: Path) -> None:
    review = doctor.revisar_src(vault)
    assert review.sano and not review.aviso


def test_modified_code_is_reported_but_healthy(vault: Path) -> None:
    (vault / "tuku" / "src" / "tuku" / "note.py").write_text("x = 1\n", encoding="utf-8")
    (vault / "tuku" / "src" / "mine.py").write_text("x = 1\n", encoding="utf-8")

    review = doctor.revisar_src(vault)

    assert review.sano and review.aviso
    assert "tuku/src/tuku/note.py: aviso: modificado" in review.salida
    assert "tuku/src/mine.py: aviso: agregado" in review.salida


def test_modified_doctor_fails(vault: Path) -> None:
    with (vault / "tuku" / "src" / "tuku" / "doctor.py").open("a") as f:
        f.write("# x\n")

    review = doctor.revisar_src(vault)

    assert not review.sano and "el doctor no es el de la versión 1.0" in review.salida


def test_missing_original_names_the_version(vault: Path) -> None:
    original_dir("1.0").rename(original_dir("1.0").with_name("aside"))

    review = doctor.revisar_src(vault)

    assert not review.sano and "versión 1.0" in review.salida
    assert "--original-only" in review.salida


def test_failing_tests_make_the_vault_unhealthy(
    vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv(doctor.IN_TESTS, raising=False)
    tests = vault / "tuku" / "tests"
    for f in tests.glob("*.py"):
        f.unlink()
    assert not doctor.revisar_tests(vault).sano  # none to run

    (tests / "test_x.py").write_text("def test_x():\n    assert False\n", encoding="utf-8")
    review = doctor.revisar_tests(vault)
    assert not review.sano and "test_x" in review.salida

    (tests / "test_x.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    assert doctor.revisar_tests(vault).sano
    assert not list(vault.rglob("__pycache__"))


def test_a_vault_without_code_skips_both(vault: Path, tmp_path: Path) -> None:
    assert doctor._check_src(doctor._Check(tmp_path, None, None)) == []
    assert doctor._check_tests(doctor._Check(tmp_path, None, None)) == []


def test_the_whole_check_runs_the_tests_only_if_the_code_changed(
    vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ran: list[Path] = []

    def fake(v: Path) -> doctor.Revision:
        ran.append(v)
        return doctor.Revision("tests", "tests: en verde.", True)

    monkeypatch.setattr(doctor, "revisar_tests", fake)
    doctor.revisar_vault(vault)
    assert ran == []
    doctor.revisar_vault(vault, tema="tests")
    assert len(ran) == 1
    (vault / "tuku" / "tests" / "test_mine.py").write_text("x = 1\n", encoding="utf-8")
    doctor.revisar_vault(vault)
    assert len(ran) == 2
