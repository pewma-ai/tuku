"""Lo aprendido: `agents/APRENDIDO.md`, lo que `context learned` imprime y `doctor` revisa."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import init
from tuku import learned_core as lc
from tuku.cli import EXITO, main

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"
SEED = (TEMPLATE / "agents" / "APRENDIDO.md").read_text("utf-8")
NOW = datetime(2026, 10, 26, 7, 0)
RULE = "Revisa el plan de la semana el lunes temprano"
E1 = "2026-10-12: Revisé el plan a las 7 de la mañana."
E2 = "2026-10-19: Dejé el plan listo antes de abrir el negocio."
SECTION = f"\n## {RULE}\n\nEstado: propuesta\nTema: planes\n\nEvidencia:\n- {E1}\n- {E2}\n"


def test_the_seed_of_the_file_is_valid_and_empty() -> None:
    assert lc.parse(SEED) == []
    assert lc.problems(SEED) == []
    assert lc.render_context(SEED) == "sin inferencias anotadas."
    assert lc.render_context(None) == "sin inferencias anotadas."


def test_an_inference_is_a_section_with_its_state_topic_and_evidence() -> None:
    (found,) = lc.parse(SEED + SECTION)
    assert (found.text, found.status, found.topic) == (RULE, "propuesta", "planes")
    assert [e.day.isoformat() if e.day else None for e in found.evidence] == [
        "2026-10-12",
        "2026-10-19",
    ]
    assert lc.problems(SEED + SECTION) == []


def test_context_shows_the_state_and_the_evidence() -> None:
    other = f"\n## Cierra la caja los viernes\n\nEstado: descartada\n\nEvidencia:\n- {E1}\n"
    shown = lc.render_context(SEED + SECTION + other)
    head = f"## {RULE}\n\nestado: propuesta; tema: planes\n\nevidencia:\n"
    assert f"{head}- {E1}\n- {E2}" in shown
    assert "## Cierra la caja los viernes\n\nestado: descartada\n\nevidencia:\n- " in shown


def test_doctor_finds_a_file_without_type_and_an_inference_without_evidence() -> None:
    assert lc.problems(None) == []
    bare = f"# Aprendido\n\n## {RULE}\n\nEstado: propuesta\n"
    found = lc.problems(bare)
    assert any("no declara `type`" in x for x in found)
    assert any("no tiene evidencia" in x and RULE in x for x in found)
    odd = SEED + f"\n## {RULE}\n\nEstado: quizás\n\nEvidencia:\n- {E1}\n"
    assert [x for x in lc.problems(odd) if "Estado: quizás" in x]


NEW_RULE = "Delegar el código a subagentes con un modelo más caro"
NEW_BODY = (
    "🛠️ CUÑADO: Evidencia: «usa subagentes para codificar». "
    "Me sorprendió que prefiriera delegar la implementación."
)


def test_new_format_inline_evidence_counts_as_evidence() -> None:
    section = f"\n## {NEW_RULE}\n\n{NEW_BODY}\n"
    (found,) = lc.parse(SEED + section)
    assert (found.text, found.status) == (NEW_RULE, "")
    assert len(found.evidence) == 1
    assert found.evidence[0].day is None
    assert "usa subagentes" in found.evidence[0].text
    assert lc.problems(SEED + section) == []


def test_new_format_inline_evidence_without_agent_prefix() -> None:
    section = "\n## Una regla\n\nEvidencia: un registro tal cual.\n"
    (found,) = lc.parse(SEED + section)
    assert found.status == ""
    assert [e.text for e in found.evidence] == ["un registro tal cual."]
    assert lc.problems(SEED + section) == []


def test_new_format_without_evidence_is_still_an_error() -> None:
    bare = f"# Aprendido\n\n## {NEW_RULE}\n\n🛠️ CUÑADO: Evidencia:\n"
    assert any("no tiene evidencia" in x for x in lc.problems(bare))


# ----------------------------------------------------------------- over a vault


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    return init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)


def run(vault: Path, *args: str) -> int:
    return main([*args, "--vault", str(vault)], now=NOW)


def test_the_vault_starts_with_the_file(vault: Path) -> None:
    assert (vault / lc.LEARNED_FILE).read_text("utf-8") == SEED


def test_context_learned_is_only_given_when_asked(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (vault / lc.LEARNED_FILE).write_text(SEED + SECTION, encoding="utf-8")
    assert run(vault, "context") == EXITO
    assert RULE not in capsys.readouterr().out
    assert run(vault, "context", "learned") == EXITO
    assert E1 in capsys.readouterr().out
    assert main(["doctor", "--vault", str(vault)], now=NOW) == EXITO


def test_doctor_learned_reports_an_inference_written_by_hand_without_evidence(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (vault / lc.LEARNED_FILE).write_text(SEED + f"\n## {RULE}\n\nEstado: propuesta\n", "utf-8")
    assert main(["doctor", "learned", "--vault", str(vault)], now=NOW) != EXITO
    assert "no tiene evidencia" in capsys.readouterr().out
