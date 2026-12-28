"""Lo determinista de la simulación, sin modelo."""

from __future__ import annotations

import json
import sys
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
    "palabra_vetada": "salud",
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


def test_a_whole_run_with_a_fake_claude_reports_the_missing_vault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("tempfile.mkdtemp", lambda prefix: str(tmp_path))
    monkeypatch.setattr(
        simular, "prepare", lambda root, vault, published: vault.mkdir(parents=True)
    )

    def fake(message: str, **kwargs: Any) -> str:
        if message.startswith("Inventa"):
            return json.dumps(LIFE)
        if message.startswith("Evalúa"):
            return '[{"criterio": "1", "veredicto": "CUMPLE", "motivo": "ok"}]'
        return "[FIN]" if kwargs.get("system") else "Hola"

    code = simular.run(seed=1, profile="jubilada", published=False, ask=fake)

    out = capsys.readouterr().out
    assert code == 2
    assert "ERROR: el vault quedó instalado" in out and "CUMPLE: 1: ok" in out
    assert (tmp_path / "home" / "Documentos" / "tuku-rosa").is_dir()
