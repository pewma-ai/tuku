"""Actualizar: original anterior, vault y original nuevo."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from tuku import _dist, install, launcher, update
from tuku.update import Action

NOW = datetime(2026, 8, 10, 7, 50)


@pytest.mark.parametrize(
    ("old", "mine", "new", "expected"),
    [
        (b"a", b"a", b"b", Action.REPLACE),
        (b"a", b"mio", b"a", Action.KEEP),
        (b"a", b"mio", b"b", Action.MERGE),
        (b"a", b"a", None, Action.REMOVE),
        (b"a", b"mio", None, Action.MERGE),
        (b"a", None, b"b", Action.MERGE),
        (None, None, b"b", Action.ADD),
        (None, b"mio", b"b", Action.MERGE),
        (b"a", b"b", b"b", None),
    ],
)
def test_classify(
    old: bytes | None, mine: bytes | None, new: bytes | None, expected: Action | None
) -> None:
    assert update.classify("tuku/docs/x.md", old, mine, new) == expected


def test_a_modified_doctor_is_restored() -> None:
    assert update.classify(update.DOCTOR, b"a", b"mio", b"a") is Action.REPLACE


def test_user_origin_skill_is_always_kept(tmp_path: Path) -> None:
    skill = "tuku/agents/asistente/skills/registrar/SKILL.md"
    user_skill = b'---\nname: "registrar"\nx-tuku-origin: "user"\n---\n# Mia\n'
    tuku_v1 = b'---\nname: "registrar"\nx-tuku-origin: "tuku"\n---\n# v1\n'
    tuku_v2 = b'---\nname: "registrar"\nx-tuku-origin: "tuku"\n---\n# v2\n'

    assert update.classify(skill, user_skill, user_skill, tuku_v2) is Action.KEEP
    assert update.classify(skill, tuku_v1, user_skill, None) is Action.KEEP
    assert update.classify(skill, tuku_v1, user_skill, tuku_v2) is Action.KEEP
    assert update.classify(skill, None, user_skill, tuku_v2) is Action.KEEP
    assert update.classify(skill, user_skill, user_skill, user_skill) is None
    assert update.classify(skill, tuku_v1, tuku_v1, tuku_v2) is Action.REPLACE

    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    install.install(vault, package=old, now=NOW)
    (vault / skill).write_bytes(user_skill)
    (new / skill).write_bytes(tuku_v2)

    text, backup = update.update(vault, write=True, now=NOW, package=new)

    assert backup is not None
    assert f"conserva   {skill}" in text
    assert "0 por fusionar" in text
    assert (vault / skill).read_bytes() == user_skill


def _append(path: Path, line: str) -> None:
    path.write_text(path.read_text("utf-8") + line, encoding="utf-8")


def test_update_replaces_keeps_and_leaves_the_clash_to_merge(tmp_path: Path) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    install.install(vault, package=old, now=NOW)
    _append(vault / "LIBRO-DE-ESTILO.md", "regla del autor\n")
    _append(vault / "AGENTS.md", "del autor\n")
    _append(vault / "tuku" / "agents" / "PIZARRA.md", "aviso del autor\n")
    for rel in ("AGENTS.md", "tuku/docs/brief.md", "tuku/agents/PIZARRA.md"):
        _append(new / rel, "de Tuku 2.0\n")

    text, backup = update.update(vault, write=True, now=NOW, package=new)

    assert backup is not None and "1 por fusionar" in text
    assert "de Tuku 2.0" in (vault / "tuku" / "docs" / "brief.md").read_text("utf-8")
    assert "regla del autor" in (vault / "LIBRO-DE-ESTILO.md").read_text("utf-8")
    assert (vault / "AGENTS.md").read_text("utf-8").endswith("del autor\n")
    assert "de Tuku 2.0" in (backup / "conflictos" / "AGENTS.md.nuevo").read_text("utf-8")
    assert (backup / "conflictos" / "AGENTS.md.original").is_file()
    assert "de Tuku 2.0" not in (vault / "tuku" / "agents" / "PIZARRA.md").read_text("utf-8")
    assert 'version = "2.0"' in (vault / "tuku" / "pyproject.toml").read_text("utf-8")


def test_without_apply_the_vault_stays_as_it_is(tmp_path: Path) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    install.install(vault, package=old, now=NOW)

    _, backup = update.update(vault, write=False, now=NOW, package=new)

    assert backup is None
    assert 'version = "1.0"' in (vault / "tuku" / "pyproject.toml").read_text("utf-8")


def test_update_keeps_auto_toml_ignores_runs_and_preserves_exec_mode(tmp_path: Path) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    install.install(vault, package=old, now=NOW)
    (vault / "tuku" / "agents" / "auto.toml").write_text("enabled = true\n", encoding="utf-8")
    (vault / "tuku" / ".runs").mkdir()
    (vault / "tuku" / ".runs" / "state.json").write_text("{}\n", encoding="utf-8")
    (new / "tuku" / "hooks" / "pulse.sh").write_text("#!/bin/sh\necho v2\n", encoding="utf-8")
    (new / "tuku" / "hooks" / "pulse.sh").chmod(0o755)

    text, _ = update.update(vault, write=True, now=NOW, package=new)

    assert ".runs" not in text
    assert (vault / "tuku" / "agents" / "auto.toml").read_text("utf-8") == "enabled = true\n"
    assert (vault / "tuku" / "hooks" / "pulse.sh").stat().st_mode & 0o111


def test_clean_keeps_recent_backups_and_environments_of_living_vaults(tmp_path: Path) -> None:
    home = tmp_path / "home"
    for day in range(1, 8):
        (home / "respaldos" / "v" / f"2026-12-0{day}_000000").mkdir(parents=True)
    launcher.remember_vault(home / "entornos" / "alive", tmp_path)
    launcher.remember_vault(home / "entornos" / "dead", tmp_path / "no-existe")
    (home / "entornos" / "unknown").mkdir()

    said = update.clean(home, "v")

    assert said and "2 respaldo(s)" in said and "1 entorno(s)" in said
    assert sorted(p.name[:10] for p in (home / "respaldos" / "v").iterdir())[0] == "2026-12-03"
    assert sorted(p.name for p in (home / "entornos").iterdir()) == ["alive", "unknown"]
    assert update.clean(home, "v") is None


def test_a_renamed_agent_leaves_no_empty_folder_and_the_new_one_has_its_logbook(
    tmp_path: Path,
) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    agents = new / "tuku" / "agents"
    (agents / "escribiente").rename(agents / "amanuense")
    install.install(vault, package=old, now=NOW)
    mine = vault / "tuku" / "agents" / "reportero" / "bitacora" / "mia.md"
    mine.write_text("mía", "utf-8")
    (agents / "reportero").rename(agents / "cronista")

    update.update(vault, write=True, now=NOW, package=new)

    now_there = vault / "tuku" / "agents"
    assert not (now_there / "escribiente" / "skills").exists()
    assert (now_there / "amanuense" / "bitacora").is_dir()
    assert not (now_there / "escribiente").exists()
    assert "tuku update: " in (now_there / "BITACORA.md").read_text("utf-8")
    assert mine.read_text("utf-8") == "mía"
    assert not (now_there / "reportero" / "skills").exists()


def test_update_carries_the_authors_files_over_a_renamed_agent(tmp_path: Path) -> None:
    vault = tmp_path / "v"
    old = _dist.build(tmp_path / "old", version="1.0", lock=False)
    new = _dist.build(tmp_path / "new", version="2.0", lock=False)
    (old / "tuku" / "agents" / "reportero").rename(old / "tuku" / "agents" / "contralor")
    install.install(vault, package=old, now=NOW)
    agents = vault / "tuku" / "agents"
    (agents / "contralor" / "bitacora" / "mia.md").write_text("mía", "utf-8")
    _append(agents / "TAREAS.md", "| abierta | 2026-08-13 | contralor | 0 |  | consumo |\n")
    _append(agents / "BITACORA.md", "- [b](contralor/bitacora/mia.md)\n")

    text, backup = update.update(vault, write=True, now=NOW, package=new)

    assert "contralor → reportero" in text and "0 por fusionar" in text
    assert not (agents / "contralor").exists()
    assert (agents / "reportero" / "bitacora" / "mia.md").read_text("utf-8") == "mía"
    assert "| reportero | 0 |" in (agents / "TAREAS.md").read_text("utf-8")
    assert "(reportero/bitacora/mia.md)" in (agents / "BITACORA.md").read_text("utf-8")
    assert backup is not None
    assert (backup / "antes" / "tuku" / "agents" / "TAREAS.md").is_file()


@pytest.mark.parametrize("flag", ["--apply", "--aplicar"])
def test_both_names_of_the_flag_write(
    flag: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A vault installed before `--apply` calls the new package with `--aplicar`."""
    asked: list[bool] = []

    def fake_update(vault: Path, *, write: bool, now: datetime) -> tuple[str, None]:
        asked.append(write)
        return "", None

    monkeypatch.setattr(update, "update", fake_update)

    assert update.main([str(tmp_path), flag]) == 0
    assert asked == [True]
