"""`tuku fix` sin tema: el ciclo de un cron (arreglar, revisar, dejar lo que pide un agente)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from tuku import fix, init

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
AHORA = datetime(2026, 8, 10, 9, 0)


def _vault(tmp_path: Path) -> Path:
    """A fresh vault whose author already wrote `El autor`."""
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    libro = v / "LIBRO-DE-ESTILO.md"
    libro.write_text(
        libro.read_text(encoding="utf-8").replace("#todo: personalizar este capítulo\n\n", ""),
        encoding="utf-8",
    )
    return v


def test_un_vault_sano_es_una_linea_y_exito(tmp_path: Path) -> None:
    r = fix.ciclo(_vault(tmp_path), now=AHORA)
    assert r.ok and r.mensaje == "doctor: el vault está sano."


def test_lo_que_tuku_repara_se_nombra_y_no_queda_para_el_agente(tmp_path: Path) -> None:
    v = _vault(tmp_path)
    with (v / "AHORA.md").open("a", encoding="utf-8") as f:
        f.write("- [[personal]]: (09:30) Pagué la luz.\n")
    r = fix.ciclo(v, now=AHORA)
    assert r.ok
    assert r.mensaje.startswith("tuku fix: reparó AHORA.md.")
    assert "[[" not in (v / "AHORA.md").read_text(encoding="utf-8")
    assert fix.ciclo(v, now=AHORA).mensaje == "doctor: el vault está sano."


def test_lo_que_tuku_no_decide_sale_para_el_agente_con_codigo_de_rechazo(
    tmp_path: Path,
) -> None:
    v = _vault(tmp_path)
    with (v / "AHORA.md").open("a", encoding="utf-8") as f:
        f.write("- [personal](ambitos/personal/personal.md): (09:30) Ver [x](notas/x.md).\n")
    r = fix.ciclo(v, now=AHORA)
    assert not r.ok and not r.error, "un lint informa por stdout"
    assert "notas/x.md" in r.mensaje and "doctor:" in r.mensaje


def test_fix_todo_quita_la_apertura_de_un_pendiente_cerrado_el_mismo_dia(
    tmp_path: Path,
) -> None:
    v = _vault(tmp_path)
    ambito = "[personal](ambitos/personal/personal.md)"
    with (v / "AHORA.md").open("a", encoding="utf-8") as f:
        f.write(f"- {ambito}: (09:10) **Pendiente:** llamar a Gloria\n")
        f.write(f"- {ambito}: (09:20) **Pendiente:** ~~llamar a Gloria~~ ya hablamos\n")
    # La tabla no lleva la fila: abrir y cerrar el mismo día no deja fila.
    fix.corregir(v, "todo", now=AHORA)
    texto = (v / "AHORA.md").read_text(encoding="utf-8")
    assert "llamar a Gloria\n" not in texto and "~~llamar a Gloria~~ ya hablamos" in texto
    assert fix.corregir(v, "todo", now=AHORA).mensaje == "fix todo: nada que reparar."
