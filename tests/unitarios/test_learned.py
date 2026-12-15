"""Lo aprendido: las inferencias del asistente sobre el autor, cada una con su evidencia."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import assistant_core, init
from tuku import learned_core as lc
from tuku.cli import EXITO, RECHAZO, main
from tuku.plan import Change
from tuku.resultado import Resultado

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
TEMPLATE = RAIZ_REPO / "template" / "vanilla"
NOW = datetime(2026, 10, 26, 7, 0)
RULE = "Revisa el plan de la semana el lunes temprano"
E1 = "2026-10-12: Revisé el plan a las 7 de la mañana."
E2 = "2026-10-19: Dejé el plan listo antes de abrir el negocio."


def learn(
    text: str, *evidence: str, body: str = RULE, topic: str | None = None
) -> Change | Resultado:
    return lc.plan_learn(
        text, assistant_core.EMPTY_LOG, body=body, evidence=evidence, topic=topic, now=NOW
    )


def text_of(change: Change | Resultado) -> str:
    assert isinstance(change, Change)
    return change.files[lc.LEARNED_FILE]


def test_the_seed_of_the_file_is_the_template() -> None:
    assert (TEMPLATE / "asistente" / "APRENDIDO.md").read_text("utf-8") == lc.EMPTY_LEARNED
    assert lc.parse(lc.EMPTY_LEARNED) == []
    assert lc.problems(lc.EMPTY_LEARNED) == []


def test_an_inference_is_a_section_with_its_state_topic_and_evidence() -> None:
    text = text_of(learn(lc.EMPTY_LEARNED, E1, E2, topic="planes"))
    assert text.endswith(
        f"## {RULE}\n\nEstado: propuesta\nTema: planes\n\nEvidencia:\n- {E1}\n- {E2}\n"
    )
    (found,) = lc.parse(text)
    assert (found.text, found.status, found.topic) == (RULE, "propuesta", "planes")
    assert [e.day.isoformat() for e in found.evidence] == ["2026-10-12", "2026-10-19"]
    assert lc.problems(text) == []


def test_without_evidence_or_with_malformed_evidence_it_is_rejected() -> None:
    none = learn(lc.EMPTY_LEARNED)
    assert isinstance(none, Resultado) and "--evidence" in none.mensaje
    for raw in ("sin fecha", "2026-13-40: x", "2026-10-12:", "2026-10-12"):
        bad = learn(lc.EMPTY_LEARNED, raw)
        assert isinstance(bad, Resultado) and "AAAA-MM-DD: registro" in bad.mensaje


def test_the_same_inference_again_changes_nothing_and_new_evidence_is_added() -> None:
    first = text_of(learn(lc.EMPTY_LEARNED, E1))
    again = learn(first, E1)
    assert isinstance(again, Change) and again.files == {}
    assert "ya estaba anotada" in again.message
    more = text_of(learn(first, E1, E2, body=RULE.lower()))
    assert more.count("## ") == 1 and more.index(E1) < more.index(E2)
    assert [len(i.evidence) for i in lc.parse(more)] == [2]
    other = text_of(learn(more, E1, body="Cierra la caja los viernes"))
    assert [i.text for i in lc.parse(other)] == [RULE, "Cierra la caja los viernes"]


def test_learning_leaves_a_line_in_the_log() -> None:
    change = learn(lc.EMPTY_LEARNED, E1, E2)
    assert isinstance(change, Change)
    assert (
        f"inferencia anotada: «{RULE}» (2 evidencias)." in change.files[assistant_core.LOG_FILE]
    )


def test_mark_changes_the_state_by_text_or_by_a_fragment_and_is_idempotent() -> None:
    text = text_of(learn(lc.EMPTY_LEARNED, E1))
    both = text_of(learn(text, E2, body="Cierra la caja los viernes"))
    log = assistant_core.EMPTY_LOG
    done = lc.plan_mark(both, log, text="plan de la semana", status="aceptada", now=NOW)
    assert isinstance(done, Change)
    marked = done.files[lc.LEARNED_FILE]
    assert [i.status for i in lc.parse(marked)] == ["aceptada", "propuesta"]
    again = lc.plan_mark(marked, log, text=RULE, status="aceptada", now=NOW)
    assert isinstance(again, Change) and again.files == {}


def test_offering_an_inference_leaves_the_question_for_the_author_in_the_log() -> None:
    text = text_of(learn(lc.EMPTY_LEARNED, E1))
    done = lc.plan_mark(text, assistant_core.EMPTY_LOG, text=RULE, status="ofrecida", now=NOW)
    assert isinstance(done, Change)
    log = done.files[assistant_core.LOG_FILE]
    assert f"- [ ] (07:00) preguntar al autor si es así: «{RULE}»." in log
    accepted = lc.plan_mark(
        done.files[lc.LEARNED_FILE], log, text=RULE, status="aceptada", now=NOW
    )
    assert isinstance(accepted, Change)
    assert accepted.files[assistant_core.LOG_FILE].count("preguntar al autor") == 1


def test_mark_rejects_what_it_does_not_find_or_cannot_tell_apart() -> None:
    text = text_of(learn(lc.EMPTY_LEARNED, E1))
    both = text_of(learn(text, E1, body="Revisa el correo el lunes"))
    log = assistant_core.EMPTY_LOG
    missing = lc.plan_mark(both, log, text="otra cosa", status="aceptada", now=NOW)
    assert isinstance(missing, Resultado) and RULE in missing.mensaje
    vague = lc.plan_mark(both, log, text="el lunes", status="aceptada", now=NOW)
    assert isinstance(vague, Resultado) and "calza con 2" in vague.mensaje
    wrong = lc.plan_mark(both, log, text=RULE, status="propuesta", now=NOW)
    assert isinstance(wrong, Resultado) and "`ofrecida`" in wrong.mensaje


def test_list_and_context_show_the_state_and_the_evidence() -> None:
    text = text_of(learn(lc.EMPTY_LEARNED, E1, E2, topic="planes"))
    other = text_of(learn(text, E1, body="Cierra la caja los viernes"))
    marked = lc.plan_mark(
        other, assistant_core.EMPTY_LOG, text="caja", status="descartada", now=NOW
    )
    assert isinstance(marked, Change)
    final = marked.files[lc.LEARNED_FILE]
    listed = lc.plan_list(final, None).mensaje.splitlines()
    assert listed == [
        f"- propuesta: {RULE} (2 evidencias; tema planes)",
        "- descartada: Cierra la caja los viernes (1 evidencia)",
    ]
    assert lc.plan_list(final, "descartada").mensaje.count("\n") == 0
    assert lc.plan_list(final, "aceptada").mensaje == "sin inferencias con estado aceptada."
    shown = lc.render_context(final)
    assert (
        f"## {RULE}\n\nestado: propuesta; tema: planes\n\nevidencia:\n- {E1}\n- {E2}" in shown
    )
    assert lc.render_context(None) == "sin inferencias anotadas."
    assert lc.render_context(lc.EMPTY_LEARNED) == "sin inferencias anotadas."


def test_doctor_finds_a_file_without_type_and_an_inference_without_evidence() -> None:
    assert lc.problems(None) == []
    bare = f"# Aprendido\n\n## {RULE}\n\nEstado: propuesta\n"
    found = lc.problems(bare)
    assert any("no declara `type`" in x for x in found)
    assert any("no tiene evidencia" in x and RULE in x for x in found)
    odd = lc.EMPTY_LEARNED + f"\n## {RULE}\n\nEstado: quizás\n\nEvidencia:\n- {E1}\n"
    assert [x for x in lc.problems(odd) if "Estado: quizás" in x]


# ----------------------------------------------------------------- over a vault


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    return init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)


def run(vault: Path, *args: str) -> int:
    return main([*args, "--vault", str(vault)], now=NOW)


def snapshot(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text("utf-8") for p in vault.rglob("*.md")}


def test_the_vault_starts_with_the_file(vault: Path) -> None:
    assert (vault / lc.LEARNED_FILE).read_text("utf-8") == lc.EMPTY_LEARNED


def test_learn_over_a_vault_notes_it_lists_it_and_context_brings_it(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ("assistant", "learn", "--body", RULE, "--evidence", E1, "--evidence", E2)
    assert run(vault, *args, "--topic", "planes") == EXITO
    assert "inferencia anotada" in capsys.readouterr().out
    before = snapshot(vault)
    assert run(vault, *args, "--topic", "planes") == EXITO
    assert snapshot(vault) == before
    assert run(vault, "assistant", "learn", "list") == EXITO
    assert f"propuesta: {RULE} (2 evidencias; tema planes)" in capsys.readouterr().out
    assert run(vault, "assistant", "learn", "list", "--status", "aceptada") == EXITO
    assert "sin inferencias con estado aceptada" in capsys.readouterr().out
    assert run(vault, "context", "learned") == EXITO
    assert f"## {RULE}" in capsys.readouterr().out
    assert run(vault, "assistant", "learn", "mark", RULE, "--status", "ofrecida") == EXITO
    log = (vault / assistant_core.LOG_FILE).read_text("utf-8")
    assert "- [ ]" in log and "preguntar al autor si es así" in log
    assert main(["doctor", "--vault", str(vault)], now=NOW) == EXITO


def test_learn_without_evidence_or_body_is_rejected(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(vault, "assistant", "learn", "--body", RULE) == RECHAZO
    assert "--evidence" in capsys.readouterr().err
    assert run(vault, "assistant", "learn", "--evidence", E1) != EXITO
    assert "--body" in capsys.readouterr().err
    assert (vault / lc.LEARNED_FILE).read_text("utf-8") == lc.EMPTY_LEARNED


def test_context_learned_is_only_given_when_asked(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(vault, "assistant", "learn", "--body", RULE, "--evidence", E1) == EXITO
    capsys.readouterr()
    assert run(vault, "context") == EXITO
    assert RULE not in capsys.readouterr().out
    assert run(vault, "context", "learned") == EXITO
    assert E1 in capsys.readouterr().out


def test_doctor_learned_reports_an_inference_written_by_hand_without_evidence(
    vault: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = vault / lc.LEARNED_FILE
    path.write_text(lc.EMPTY_LEARNED + f"\n## {RULE}\n\nEstado: propuesta\n", encoding="utf-8")
    assert main(["doctor", "learned", "--vault", str(vault)], now=NOW) != EXITO
    out = capsys.readouterr().out
    assert "no tiene evidencia" in out
