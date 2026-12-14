"""La pantalla de `test-tui.py`: lo que se muestra mientras corre el agente.

Nada de esto llama a un modelo.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))

import agente
import tui


def _vista(**kw: object) -> tuple[tui.Vista, io.StringIO]:
    salida = io.StringIO()
    return tui.Vista(salida=salida, color=False, **kw), salida  # type: ignore[arg-type]


def _paso(**campos: object) -> str:
    return json.dumps({"event": "step_update", "step_update": campos})


def test_la_respuesta_se_escribe_a_medida_que_llega() -> None:
    v, salida = _vista()
    v.evento(_paso(step_index=4, step_type="agent_response", state="ACTIVE", text_delta="Hola"))
    assert salida.getvalue() == "Agente\n  Hola"
    v.evento(
        _paso(step_index=4, step_type="agent_response", state="ACTIVE", text_delta=", Damián")
    )
    assert salida.getvalue() == "Agente\n  Hola, Damián"
    v.evento(
        _paso(
            step_index=4,
            step_type="agent_response",
            state="DONE",
            text_delta="\n",
            duration_seconds=3.39,
            usage={"input_tokens": 16019, "output_tokens": 256},
        )
    )
    assert "3.4 s · 16019 → 256 tokens" in salida.getvalue()


def test_un_comando_se_muestra_al_empezar_y_su_salida_al_terminar() -> None:
    v, salida = _vista()
    info = {"name": "run_command", "parameters": {"CommandLine": "tuku todo open --body x"}}
    v.evento(_paso(step_index=7, step_type="tool", state="ACTIVE", tool_info=info))
    assert salida.getvalue() == "  $ tuku todo open --body x\n"
    v.evento(
        _paso(
            step_index=7,
            step_type="tool",
            state="DONE",
            duration_seconds=0.4,
            tool_info={**info, "output": "pendiente abierto\r\nnota: simulada\r\n"},
        )
    )
    final = salida.getvalue()
    assert final.count("$ tuku todo open") == 1, "el comando se anunció dos veces"
    assert "    pendiente abierto\n    nota: simulada\n  0.4 s\n" in final


def test_una_salida_larga_se_recorta_y_dice_cuanto_falta() -> None:
    v, salida = _vista(max_lineas=3)
    info = {"name": "run_command", "parameters": {"CommandLine": "ls"}}
    largo = "\n".join(f"a{i}" for i in range(10))
    v.evento(
        _paso(step_index=1, step_type="tool", state="DONE", tool_info={**info, "output": largo})
    )
    assert "    a2\n" in salida.getvalue()
    assert "a3" not in salida.getvalue()
    assert "… 7 líneas más" in salida.getvalue()


def test_raw_imprime_la_linea_sin_darle_formato() -> None:
    v, salida = _vista(raw=True)
    linea = '{"event":"init","init":{"model":"m"}}'
    v.evento(linea)
    assert salida.getvalue() == linea + "\n"


def test_una_linea_que_no_es_json_no_rompe_la_pantalla() -> None:
    v, salida = _vista()
    v.evento("warning: algo")
    assert salida.getvalue() == "warning: algo\n"


def test_el_cierre_de_la_respuesta_no_deja_una_linea_en_blanco() -> None:
    v, salida = _vista()
    v.evento(
        _paso(step_index=4, step_type="agent_response", state="ACTIVE", text_delta="Listo.")
    )
    v.evento(
        _paso(
            step_index=4,
            step_type="agent_response",
            state="DONE",
            text_delta="\n",
            duration_seconds=1.0,
            usage={"input_tokens": 1, "output_tokens": 2},
        )
    )
    assert salida.getvalue().startswith("Agente\n  Listo.\n  1.0 s")


def test_el_resultado_muestra_los_tokens_del_turno() -> None:
    v, salida = _vista()
    usage = {
        "input_tokens": 68467,
        "output_tokens": 4140,
        "thinking_tokens": 3429,
        "cache_read_tokens": 129946,
        "total_tokens": 72607,
    }
    resultado = {"status": "SUCCESS", "duration_seconds": 69.6, "num_turns": 4, "usage": usage}
    v.evento(json.dumps({"event": "result", "result": resultado}))
    texto = salida.getvalue()
    assert "fin del turno · SUCCESS · 69.6 s" in texto
    assert "4 llamadas" in texto
    assert (
        "entrada 68467 · salida 4140 · razonamiento 3429 · caché 129946 · total 72607" in texto
    )


def test_el_stderr_sale_en_rojo_y_solo_si_lo_hay() -> None:
    salida = io.StringIO()
    v = tui.Vista(salida=salida, color=True)
    v.error("aviso del arnés")
    assert salida.getvalue() == "\033[31magy stderr: aviso del arnés\033[0m\n"


def _turno(
    delta: dict[str, str], escribe: list[str], codigo: int = 0, fuera: list[str] | None = None
) -> dict[str, object]:
    return {
        "agente": "ok",
        "delta": delta,
        "escribe": escribe,
        "codigo": codigo,
        "fuera": fuera or [],
    }


def _stream(**parametros: str) -> str:
    return _paso(
        step_index=1,
        step_type="tool",
        state="DONE",
        tool_name="run_command",
        tool_info={"parameters": parametros},
    )


def test_fuera_del_vault_ve_rutas_ajenas_y_no_las_del_vault(tmp_path: Path) -> None:
    v = tmp_path / "mi-vault"
    v.mkdir()
    dentro = _stream(CommandLine=f"grep -r pendiente {v}/ambitos")
    assert agente.fuera_del_vault(dentro, v) == []
    for comando in (
        "grep -rn 004-03 /Users/jgil/Code/tuku/tests",
        "cat ~/.gitconfig",
        "ls ../trazas",
        "find /tmp -name x",
    ):
        assert agente.fuera_del_vault(_stream(CommandLine=comando), v), comando


def test_una_barra_suelta_o_una_fecha_no_son_rutas(tmp_path: Path) -> None:
    v = tmp_path / "mi-vault"
    cuerpo = "tuku todo open --body 'pagar / avisar y/o cobrar' --due 2026-08-17 --at 21:00"
    assert agente.fuera_del_vault(_stream(CommandLine=cuerpo), v) == []


def test_una_cadencia_escrita_a_mano_no_exige_comando_en_la_traza(tmp_path: Path) -> None:
    plan = tui.Plan(tmp_path / "c.md", "c", "", ["x"], None, {}, [], literal=True)
    base = {"codigo": 0, "escribe": [], "fuera": []}
    cadencia = {**base, "delta": {"ambitos/personal/CADENCIAS.md": "nuevo"}}
    otro = {**base, "delta": {"AHORA.md": "modificado"}}

    def faltas(turno: dict[str, object]) -> list[str]:
        chequeos = tui.evaluar(plan, [turno], (0, "ok")).chequeos
        return [t for ok, t in chequeos if not ok and "sin un comando" in t]

    assert not faltas(cadencia)
    assert faltas(otro)
