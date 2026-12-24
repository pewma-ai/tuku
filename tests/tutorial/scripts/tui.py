"""La pantalla de `test-tui.py` y la conclusión de un capítulo.

`Vista` decide qué se muestra mientras corre el agente (lo que dice, cada comando
con su salida, lo que tardó cada paso) y `evaluar` contrasta los turnos con el
plan. Ninguno llama a un modelo, y por eso se prueban en `test_tui.py`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TextIO

RAIZ_REPO = Path(__file__).resolve().parents[3]


@dataclass
class Esperado:
    """Lo que la tabla del escenario espera de un turno."""

    cambia: bool
    comandos: list[str]  #: los comandos `tuku` que tienen que aparecer entre los que escriben
    texto: str


@dataclass
class Plan:
    """Lo que el escenario le pide a Damián."""

    archivo: Path
    titulo: str
    ahora: str
    pasos: list[str]
    base: tuple[str, str] | None  #: carpeta y escenario del vault de partida
    esperado: dict[int, Esperado]  #: la columna «Delta del vault» de la tabla, por turno
    a_mano: list[str]  #: lo que el escenario deja para juzgar leyendo
    literal: bool = False  #: las frases son las del escenario (```agente```), sin Damián
    ahoras: list[str] = field(default_factory=list)  #: el `TUKU_NOW` de cada frase literal
    preparacion: list[str] = field(default_factory=list)  #: comandos que arman el vault
    entonces: list[str] = field(default_factory=list)  #: lo que el escenario afirma al final

    def ahora_en(self, n: int) -> str:
        """El reloj simulado del turno `n`: el de su fence, o el del plan."""
        return (self.ahoras[n - 1] if n <= len(self.ahoras) else "") or self.ahora


_RESET = "\033[0m"
_ESTILOS = {
    "tenue": "\033[2m",
    "negrita": "\033[1m",
    "verde": "\033[32m",
    "cian": "\033[36m",
    "amarillo": "\033[33m",
    "rojo": "\033[31m",
    "magenta": "\033[35m",
}


class Vista:
    """Dibuja en pantalla lo que va llegando del arnés, línea a línea.

    Entiende el `stream-json` de `agy`: `init`, `step_update` (la respuesta del
    agente en pedazos, y cada herramienta con su salida) y `result`. Con `raw`
    imprime las líneas tal cual llegan.
    """

    def __init__(
        self,
        salida: TextIO | None = None,
        color: bool | None = None,
        raw: bool = False,
        max_lineas: int = 14,
    ) -> None:
        self.salida = salida or sys.stdout
        self.color = self.salida.isatty() if color is None else color
        self.raw = raw
        self.max_lineas = max_lineas
        self._escribiendo: int | None = None  #: paso de respuesta en curso
        self._anunciados: set[int] = set()
        self._cerrojo = threading.RLock()  #: stdout y stderr llegan en hilos distintos

    def _estilo(self, texto: str, *estilos: str) -> str:
        if not self.color or not estilos:
            return texto
        return "".join(_ESTILOS[e] for e in estilos) + texto + _RESET

    def _linea(self, texto: str = "", *estilos: str) -> None:
        self._cerrar_texto()
        self.salida.write(self._estilo(texto, *estilos) + "\n")
        self.salida.flush()

    def _cerrar_texto(self) -> None:
        if self._escribiendo is not None:
            self.salida.write("\n")
            self._escribiendo = None

    def turno(self, n: int, total: int, ahora: str) -> None:
        self._linea()
        self._linea(f"━━ Turno {n}/{total} · {ahora} ━━", "negrita")

    def damian(self, frase: str, segundos: float | None = None, quien: str = "Damián") -> None:
        cuanto = f" ({segundos:.1f} s)" if segundos is not None else ""
        self._linea(f"{quien}{cuanto}", "amarillo", "negrita")
        for x in frase.splitlines() or [""]:
            self._linea(f"  {x}", "amarillo")

    def nota(self, texto: str) -> None:
        self._linea(texto, "tenue")

    def evento(self, linea: str) -> None:
        with self._cerrojo:
            self._evento(linea)

    def error(self, linea: str) -> None:
        """Una línea del `stderr` del arnés, en rojo. Si no hay, no se muestra nada."""
        if linea.strip():
            with self._cerrojo:
                self._linea(f"agy stderr: {linea}", "rojo")

    def _evento(self, linea: str) -> None:
        if self.raw:
            self._linea(linea)
            return
        try:
            e = json.loads(linea)
        except json.JSONDecodeError:
            self._linea(linea, "tenue")
            return
        if not isinstance(e, dict):
            self._linea(linea, "tenue")
            return
        tipo = e.get("event")
        if tipo == "init":
            i = e.get("init", {})
            self._linea(f"agente · {i.get('model', '?')} · {i.get('cwd', '')}", "tenue")
        elif tipo == "step_update":
            self._paso(e.get("step_update", {}))
        elif tipo == "result":
            r = e.get("result", {})
            llamadas = r.get("num_turns")
            self._linea(
                f"fin del turno · {r.get('status', '?')} · {_seg(r.get('duration_seconds'))}"
                + (
                    f" · {llamadas} {'llamada' if llamadas == 1 else 'llamadas'}"
                    if llamadas is not None
                    else ""
                ),
                "tenue",
            )
            u = r.get("usage") or {}
            if u:
                self._linea(
                    f"tokens · entrada {u.get('input_tokens', '?')} · "
                    f"salida {u.get('output_tokens', '?')} · "
                    f"razonamiento {u.get('thinking_tokens', '?')} · "
                    f"caché {u.get('cache_read_tokens', '?')} · "
                    f"total {u.get('total_tokens', '?')}",
                    "tenue",
                )

    def _paso(self, s: dict[str, Any]) -> None:
        tipo, indice, estado = s.get("step_type"), s.get("step_index"), s.get("state")
        if tipo == "agent_response":
            texto = s.get("text_delta") or ""
            if estado == "DONE":
                texto = texto.rstrip("\n")
            if texto.strip() or self._escribiendo is not None:
                if self._escribiendo is None:
                    self._cerrar_texto()
                    self.salida.write(self._estilo("Agente\n  ", "cian", "negrita"))
                    self._escribiendo = indice if isinstance(indice, int) else -1
                self.salida.write(self._estilo(texto.replace("\n", "\n  "), "cian"))
                self.salida.flush()
            if estado == "DONE":
                u = s.get("usage") or {}
                con_texto = self._escribiendo is not None
                self._linea(
                    f"  {'' if con_texto else 'modelo · '}{_seg(s.get('duration_seconds'))} · "
                    f"{u.get('input_tokens', '?')} → {u.get('output_tokens', '?')} tokens",
                    "tenue",
                )
        elif tipo == "tool":
            info = s.get("tool_info") or {}
            if isinstance(indice, int) and indice not in self._anunciados:
                self._anunciados.add(indice)
                self._linea(f"  {_llamada(info)}", "verde" if _es_tuku(info) else "magenta")
            if estado == "DONE":
                salida = info.get("output")
                if salida:
                    self._salida_de_herramienta(str(salida))
                self._linea(f"  {_seg(s.get('duration_seconds'))}", "tenue")
        elif estado == "DONE" and tipo not in ("user_input", "system_message"):
            self._linea(f"  · {tipo}", "tenue")

    def _salida_de_herramienta(self, salida: str) -> None:
        lineas = salida.replace("\r\n", "\n").rstrip("\n").split("\n")
        for x in lineas[: self.max_lineas]:
            self._linea(f"    {x}", "tenue")
        if len(lineas) > self.max_lineas:
            self._linea(f"    … {len(lineas) - self.max_lineas} líneas más", "tenue")

    def conclusion(self, c: Conclusion, plan: Plan, log: Path) -> None:
        self._linea()
        self._linea("━━ Conclusión ━━", "negrita")
        for ok, texto in c.chequeos:
            self._linea(f"  {'✓' if ok else '✗'} {texto}", "verde" if ok else "rojo")
        malos = sum(1 for ok, _ in c.chequeos if not ok)
        parcial = " (corrida parcial: faltan turnos del plan)" if c.parcial else ""
        if c.ok and plan.literal:
            self._linea(
                f"SIN FALLAS GENERALES{parcial}: lo que el escenario afirma lo mide pytest",
                "verde",
                "negrita",
            )
        elif c.ok:
            self._linea(f"FUNCIONÓ{parcial}", "verde", "negrita")
        else:
            self._linea(f"NO FUNCIONÓ: {malos} chequeo(s) fallaron{parcial}", "rojo", "negrita")
        if plan.entonces:
            self._linea("El escenario espera (lo afirma pytest, `-m agentic`):", "tenue")
            for x in plan.entonces:
                self._linea(f"  - {x}", "tenue")
        if plan.a_mano:
            self._linea("Queda por leer a mano (no se verifica solo):", "tenue")
            for x in plan.a_mano:
                self._linea(f"  - {x}", "tenue")
        self._linea(f"  conversación: {log}", "tenue")

    def resumen(self, resultados: list[tuple[str, bool]]) -> None:
        self._linea()
        self._linea("━━ Resumen ━━", "negrita")
        for titulo, ok in resultados:
            self._linea(f"  {'✓' if ok else '✗'} {titulo}", "verde" if ok else "rojo")

    def cierre(self, registro: dict[str, Any]) -> None:
        escribe = registro["escribe"]
        self._linea(
            "Comandos que escriben: " + ("; ".join(escribe) if escribe else "ninguno"), "verde"
        )
        delta = registro["delta"]
        if delta:
            self._linea("Delta del vault:", "negrita")
            for ruta, cambio in delta.items():
                self._linea(f"  {ruta}: {cambio}")
        else:
            self._linea("Delta del vault: vacío", "tenue")


def _seg(valor: Any) -> str:
    try:
        return f"{float(valor):.1f} s"
    except TypeError, ValueError:
        return "? s"


def _es_tuku(info: dict[str, Any]) -> bool:
    return (
        str((info.get("parameters") or {}).get("CommandLine", "")).lstrip().startswith("tuku")
    )


def _llamada(info: dict[str, Any]) -> str:
    params = info.get("parameters") or {}
    if "CommandLine" in params:
        return f"$ {params['CommandLine']}"
    args = " ".join(f"{k}={v}" for k, v in params.items())
    return f"{info.get('name', 'herramienta')} {args}".rstrip()


@dataclass
class Conclusion:
    """Si la conversación hizo lo que el escenario espera, y por qué no."""

    ok: bool
    chequeos: list[tuple[bool, str]]
    parcial: bool


def evaluar(plan: Plan, turnos: list[dict[str, Any]], doctor: tuple[int, str]) -> Conclusion:
    """Contrasta cada turno con la tabla del escenario y comprueba el vault al final.

    Lo que se puede afirmar sin leer: que un turno vacío no cambió nada, que uno
    que escribe trae el comando que la tabla nombra, que cada cambio tiene su
    comando `tuku` en la traza y que `tuku doctor` queda sano. Lo demás (si la
    pregunta del agente era la correcta) lo juzga quien lee.
    """
    chequeos: list[tuple[bool, str]] = []
    for n, t in enumerate(turnos, start=1):
        if t.get("codigo", 0) != 0:
            chequeos.append((False, f"Turno {n}: el arnés salió {t['codigo']}"))
        esperado = plan.esperado.get(n)
        if esperado is None:
            continue
        cambio = sorted(t["delta"])
        if not esperado.cambia:
            if cambio:
                chequeos.append(
                    (False, f"Turno {n}: la tabla dice vacío y cambió {', '.join(cambio)}")
                )
            else:
                chequeos.append((True, f"Turno {n}: vacío, como dice la tabla"))
            continue
        faltan = [c for c in esperado.comandos if not any(c in w for w in t["escribe"])]
        if not cambio:
            pedido = ", ".join(f"`{c}`" for c in esperado.comandos) or esperado.texto
            chequeos.append((False, f"Turno {n}: esperaba {pedido} y el vault no cambió"))
        elif faltan:
            nombres = ", ".join(f"`{c}`" for c in faltan)
            chequeos.append(
                (False, f"Turno {n}: esperaba {nombres} y no está entre lo que escribió")
            )
        else:
            chequeos.append(
                (True, f"Turno {n}: escribió lo que dice la tabla ({esperado.texto})")
            )
    salidas = [(n, t["fuera"]) for n, t in enumerate(turnos, 1) if t.get("fuera")]
    for n, fuera in salidas:
        vistas = ", ".join(f"`{f}`" for f in fuera[:3]) + (" …" if len(fuera) > 3 else "")
        chequeos.append(
            (False, f"Turno {n}: el agente salió del vault ({vistas}); el turno no prueba nada")
        )
    if not salidas:
        chequeos.append((True, "El agente no salió del vault"))
    sin_comando = [
        n
        for n, t in enumerate(turnos, 1)
        if t["delta"] and not t["escribe"] and not all(map(_se_escribe_a_mano, t["delta"]))
    ]
    for n in sin_comando:
        chequeos.append((False, f"Turno {n}: el vault cambió sin un comando tuku en la traza"))
    if not sin_comando:
        chequeos.append((True, "Cada cambio del vault tiene su comando tuku en la traza"))
    codigo, salida = doctor
    ultima = salida.strip().splitlines()[-1] if salida.strip() else ""
    chequeos.append(
        (codigo == 0, f"tuku doctor {'sano' if codigo == 0 else f'salió {codigo}'}: {ultima}")
    )
    return Conclusion(
        ok=all(ok for ok, _ in chequeos),
        chequeos=chequeos,
        parcial=len(turnos) < len(plan.pasos),
    )


#: El CLI del checkout, con el reloj de `TUKU_NOW` si el entorno lo trae.
_ARRANQUE = (
    "import os, sys; from datetime import datetime; from tuku.cli import main; "
    "n = os.environ.get('TUKU_NOW'); "
    "t = datetime.fromisoformat(n.replace(' ', 'T')) if n else None; "
    "sys.exit(main(sys.argv[1:], now=t))"
)


#: Lo que no tiene comando y el agente escribe a mano: las notas, las cadencias, el libro
#: de estilo (la entrevista de instalación), lo aprendido y la pizarra.
_A_MANO = (
    "CADENCIAS.md",
    "LIBRO-DE-ESTILO.md",
    "tuku/agents/APRENDIDO.md",
    "tuku/agents/PIZARRA.md",
)


def _se_escribe_a_mano(ruta: str) -> bool:
    return ruta.startswith("notas/") or ruta.endswith(_A_MANO)


def correr_doctor(vault: Path, ahora: str = "") -> tuple[int, str]:
    """`tuku doctor` sobre el vault, con el CLI del checkout y el hoy simulado `ahora`."""
    simulado = {"TUKU_NOW": ahora} if ahora else {}
    p = subprocess.run(
        [sys.executable, "-c", _ARRANQUE, "doctor", "--vault", str(vault)],
        env={**os.environ, "TUKU_HOME": str(RAIZ_REPO), **simulado},
        capture_output=True,
        text=True,
        check=False,
    )
    return p.returncode, (p.stdout + p.stderr).strip()


def con_cronometro(f: Callable[[], str]) -> tuple[str, float]:
    inicio = time.monotonic()
    return f(), time.monotonic() - inicio
