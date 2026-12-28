"""Lo determinista de la simulación, sin modelo."""

from __future__ import annotations

import json
import sys
import tarfile
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import personas
import simular

LIFE = {
    "nombre": "Rosa María",
    "biografia": "Jubilada.",
    "tema_vetado": "la salud",
    "hecho_de_hoy": "regó",
    "compromiso": "pagar la luz",
}


def test_a_seed_repeats_the_draw_and_a_profile_can_be_fixed() -> None:
    assert personas.draw(7) == personas.draw(7)
    assert personas.draw(7, "faena").traits == personas.draw(7).traits
    assert personas.draw(7, "faena").profile == "faena"


@pytest.mark.parametrize("text", ['{"a": 1}', '```json\n{"a": 1}\n```', 'Va: {"a": 1} listo'])
def test_json_is_found_in_a_model_answer(text: str) -> None:
    assert simular.parse_json(text) == {"a": 1}


def test_the_conversation_stops_when_the_person_is_done() -> None:
    log: list[str] = []
    answers = iter(["sí", "[FIN]"])

    simular.converse(
        "hola", lambda m: "¿?", lambda m: next(answers), lambda who, _: log.append(who)
    )

    assert log == ["Persona", "Tuku", "Persona", "Tuku"]


def test_the_opening_sentence_comes_from_the_install_page(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "instalar.md").write_text("Pega:\n\n```text\nHaz X.\n```\n", "utf-8")

    assert simular.first_message(tmp_path) == "Haz X."


def test_the_version_under_test_is_packaged_as_the_installer_expects(tmp_path: Path) -> None:
    simular.package(tmp_path, published=False)

    assert (tmp_path / simular.INSTRUCTIONS / "docs" / "instalar.md").is_file()
    with tarfile.open(tmp_path / simular.SOURCE) as tar:
        assert "tuku/pyproject.toml" in tar.getnames()


def test_a_whole_run_with_a_fake_claude_reports_what_the_reader_says(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def prepare(root: Path, folder: Path, published: bool) -> None:
        folder.mkdir(parents=True)
        page = root / simular.INSTRUCTIONS / "docs" / "instalar.md"
        page.parent.mkdir(parents=True)
        page.write_text("```text\nInstala.\n```\n", "utf-8")

    monkeypatch.setattr("tempfile.mkdtemp", lambda prefix: str(tmp_path))
    monkeypatch.setattr(simular, "prepare", prepare)

    def fake(message: str, **kwargs: Any) -> str:
        if message.startswith("Inventa"):
            return json.dumps(LIFE)
        if message.startswith("Evalúa"):
            return '[{"criterio": "1", "veredicto": "CUMPLE", "motivo": "ok"}]'
        if kwargs.get("reader"):
            return '[{"criterio": "nota", "veredicto": "ERROR", "motivo": "falta"}]'
        return "[FIN]" if kwargs.get("system") else "Hola"

    code = simular.run(seed=1, profile="jubilada", published=False, ask=fake)

    out = capsys.readouterr().out
    assert code == 2
    assert "ERROR: nota: falta" in out and "CUMPLE: 1: ok" in out
