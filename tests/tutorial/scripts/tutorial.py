"""El tutorial de `docs/tutorial/` como prueba: sus pasos salen del propio capítulo.

Cada `> [!tip]` es lo que dicta el autor, tal cual, y cada `> [!check]` son las
afirmaciones sobre el vault que siguen al paso que lo precede. Los `> [!example]`
muestran el vault de Andrea y no son pasos: `estados.py` lo construye con `tuku`, y cada
capítulo parte de ahí, así que se puede correr uno suelto.

La parte que lee el capítulo (`leer_capitulo`) no llama a ningún modelo y se prueba
en `tests/tutorial/test_tutorial.py`. Correr el agente y juzgar los `check` es lo caro.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import conversar
import estados
import tui

import vault as banco

RAIZ_REPO = Path(__file__).resolve().parents[3]
TUTORIAL = RAIZ_REPO / "docs" / "tutorial"
ESCENARIO = "tutorial"

MINUTOS_POR_PASO = 10
APERTURA = "Buenos días."

_TIP = re.compile(r"^>\s*\[!tip\]\s*(.*)$")
_CHECK = re.compile(r"^>\s*\[!check\]")
_ENCABEZADO = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_NOMBRE = re.compile(r"^(\d{2})-(.+)\.md$")
_ALTERNATIVA = re.compile(r"^O\s", re.I)  #: «O dile a tu agente»: otra forma del paso anterior


class CapituloNoEncontrado(LookupError):
    """No hay un capítulo con ese número."""


@dataclass
class Paso:
    """Una frase que se le dice al agente, y lo que el capítulo afirma después."""

    texto: str
    seccion: str
    titulo: str = ""  #: el título del callout (`Dile a tu agente`)
    checks: list[str] = field(default_factory=list)


@dataclass
class Capitulo:
    numero: int
    slug: str
    titulo: str
    archivo: Path
    pasos: list[Paso]

    @property
    def id(self) -> str:
        """Cómo se llama su carpeta en `playground/`: `tutorial-02-registrar`."""
        return f"tutorial-{self.numero:02d}-{self.slug}"


def archivos() -> dict[int, Path]:
    """Los capítulos numerados de `docs/tutorial/`, sin el README."""
    salida: dict[int, Path] = {}
    for p in sorted(TUTORIAL.glob("*.md")):
        m = _NOMBRE.match(p.name)
        if m:
            salida[int(m.group(1))] = p
    return salida


def _cuerpo(lineas: list[str], i: int) -> tuple[list[str], int]:
    """Las líneas `>` que siguen a la apertura de un callout, sin el `>`."""
    cuerpo: list[str] = []
    i += 1
    while i < len(lineas) and lineas[i].startswith(">"):
        cuerpo.append(lineas[i][1:].strip())
        i += 1
    return cuerpo, i


def _frase(cuerpo: list[str]) -> str:
    """Los párrafos de un `tip` unidos por una línea en blanco."""
    return "\n\n".join(p for p in cuerpo if p)


def _afirmaciones(cuerpo: list[str]) -> list[str]:
    """Cada viñeta o fila de tabla de un `check`; la separación de tabla no cuenta."""
    salida: list[str] = []
    for linea in cuerpo:
        if not linea or re.fullmatch(r"\|[\s|:-]+\|", linea):
            continue
        salida.append(re.sub(r"^-\s+", "", linea))
    return salida


def leer_capitulo(numero: int, archivo: Path | None = None) -> Capitulo:
    """Los pasos de un capítulo, en el orden en que aparecen."""
    if archivo is None:
        hallados = archivos()
        if numero not in hallados:
            raise CapituloNoEncontrado(
                f"no hay capítulo {numero}; hay del {min(hallados)} al {max(hallados)}"
            )
        archivo = hallados[numero]
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    m = _NOMBRE.match(archivo.name)
    slug = m.group(2) if m else archivo.stem
    titulo = ""
    seccion = ""
    pasos: list[Paso] = []
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if enc := _ENCABEZADO.match(linea):
            if len(enc.group(1)) == 1:
                titulo = enc.group(2)
            else:
                seccion = enc.group(2)
            i += 1
        elif tip := _TIP.match(linea):
            cuerpo, i = _cuerpo(lineas, i)
            titulo_tip = tip.group(1).strip()
            if not _ALTERNATIVA.match(titulo_tip):
                pasos.append(Paso(_frase(cuerpo), seccion, titulo_tip))
        elif _CHECK.match(linea):
            cuerpo, i = _cuerpo(lineas, i)
            afirmaciones = _afirmaciones(cuerpo)
            if not pasos:
                pasos.append(Paso(APERTURA, seccion, "Abre la conversación"))
            pasos[-1].checks += afirmaciones
        else:
            i += 1
    return Capitulo(numero, slug, titulo, archivo, pasos)


def rango(texto: str, maximo: int) -> list[int]:
    """`6`, `3-6` o `1,4,7`: los capítulos que se piden. Vacío, todos."""
    if not texto:
        return list(range(1, maximo + 1))
    salida: set[int] = set()
    for trozo in texto.split(","):
        a, _, b = trozo.partition("-")
        if not a.strip().isdigit() or (b and not b.strip().isdigit()):
            raise CapituloNoEncontrado(f"no entiendo {trozo!r}; usa 6, 3-6 o 1,4,7")
        salida.update(range(int(a), int(b or a) + 1))
    return sorted(salida)


class Reloj:
    """El `TUKU_NOW` de cada paso: el comienzo del capítulo, y diez minutos más por paso."""

    def __init__(self, numero: int) -> None:
        self.momento = datetime.fromisoformat(estados.INICIO[numero])

    def ahora(self) -> str:
        self.momento += timedelta(minutes=MINUTOS_POR_PASO)
        return f"{self.momento:%Y-%m-%d %H:%M}"


def sembrar(cap: Capitulo) -> Path:
    """El directorio de trabajo, con el vault de Andrea al empezar el capítulo."""
    banco.exigir_banco_limpio()
    trabajo = banco.BANCO / cap.id / ESCENARIO
    if trabajo.exists():
        shutil.rmtree(trabajo)
    trabajo.mkdir(parents=True)
    estados.construir(cap.numero, trabajo / "mi-vault")
    return trabajo


_LIMITE_ARCHIVO = 3000
_LIMITE_VAULT = 6000


def _texto(ruta: Path, limite: int) -> str:
    try:
        t = ruta.read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return "(no se puede leer)"
    return t if len(t) <= limite else t[:limite] + "\n… (recortado)"


def prompt_del_juez(cap: Capitulo, paso: Paso, registro: dict[str, Any], v: Path) -> str:
    """Lo que ve el juez: el paso, lo que hizo el agente, lo que cambió y el estado actual."""
    cambios = "\n".join(f"- {r}: {c}" for r, c in registro["delta"].items()) or "(nada)"
    archivos_ = "\n\n".join(
        f"### {r}\n{_texto(v / r, _LIMITE_ARCHIVO)}"
        for r, c in registro["delta"].items()
        if c != "borrado" and (v / r).is_file()
    )
    escribe = "\n".join(f"- {c}" for c in registro["escribe"]) or "(ninguno)"
    arbol = "\n".join(sorted(banco.instantanea(v)))
    afirmaciones = "\n".join(f"{n}. {a}" for n, a in enumerate(paso.checks, 1))
    return (
        f"Eres el juez de una prueba del tutorial de Tuku, capítulo {cap.numero} "
        f"«{cap.titulo}». Un autor le dijo algo a su agente y el vault cambió. "
        "Decide si cada afirmación numerada es cierta sobre el vault tal como quedó.\n\n"
        f"## Paso\n{paso.texto}\n\n"
        f"## Lo que respondió el agente\n{registro['agente'] or '(nada)'}\n\n"
        f"## Comandos tuku que escribieron\n{escribe}\n\n"
        f"## Archivos que cambiaron\n{cambios}\n\n{archivos_}\n\n"
        f"## Todos los archivos del vault\n{arbol}\n\n"
        f"## AHORA.md\n{_texto(v / 'AHORA.md', _LIMITE_VAULT)}\n\n"
        f"## PENDIENTES.md\n{_texto(v / 'PENDIENTES.md', _LIMITE_VAULT)}\n\n"
        f"## Afirmaciones\n{afirmaciones}\n\n"
        "Responde una línea por afirmación, sin nada más, con esta forma:\n"
        "`N. CUMPLE` o `N. NO CUMPLE: motivo en una frase, con la cita del archivo`.\n"
        "Una palabra distinta que dice lo mismo cumple. Una cifra, una fecha o un archivo "
        "que falta no cumple. Lo que se refiere a la conversación (qué dijo o preguntó el "
        "agente) se juzga con «Lo que respondió el agente»."
    )


_VEREDICTO = re.compile(r"^\s*(\d+)[.)]?\s*(NO CUMPLE|CUMPLE)\b[: \t]*(.*)$", re.M)


def leer_veredicto(salida: str, total: int) -> list[tuple[bool, str]]:
    """Un `(ok, motivo)` por afirmación. Lo que el juez no contestó cuenta como falla."""
    por_numero = {
        int(m.group(1)): (m.group(2) == "CUMPLE", m.group(3).strip())
        for m in _VEREDICTO.finditer(salida)
    }
    return [
        por_numero.get(n, (False, "el juez no contestó esta afirmación"))
        for n in range(1, total + 1)
    ]


def consultar(prompt: str, modelo: str = "sonnet") -> str:
    """Lo que contesta Claude, sin herramientas ni configuración. El prompt va por `stdin`."""
    p = subprocess.run(
        [
            "claude",
            "-p",
            "--model",
            modelo,
            "--effort",
            "low",
            "--setting-sources",
            "",
            "--strict-mcp-config",
            "--tools",
            "",
        ],
        input=prompt,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError(f"Claude no contestó como juez: {p.stderr.strip() or p.returncode}")
    return p.stdout


def juzgar(prompt: str, total: int, modelo: str = "sonnet") -> list[tuple[bool, str]]:
    return leer_veredicto(consultar(prompt, modelo), total)


@dataclass
class Resultado:
    capitulo: Capitulo
    ok: bool
    chequeos: list[tuple[bool, str]]
    archivo: Path | None
    grado: str = "CUMPLE"


#: La escala de lo que mide el tutorial: un chequeo o un capítulo CUMPLE, cumple PARCIAL
#: (el evaluador lo dio por DISCUTIBLE: se aparta de lo esperado sin dañar el vault)
#: o es un ERROR. Solo un ERROR hace fallar el comando.
CUMPLE, PARCIAL, ERROR = "CUMPLE", "PARCIAL", "ERROR"
_MARCA = {CUMPLE: ("✓", "verde"), PARCIAL: ("~", "amarillo"), ERROR: ("✗", "rojo")}


def grado_de(ok: bool, texto: str) -> str:
    """El grado de un chequeo: ERROR si falló, PARCIAL si pasó por DISCUTIBLE, o CUMPLE."""
    if not ok:
        return ERROR
    return PARCIAL if "→ DISCUTIBLE:" in texto else CUMPLE


def grado_del_capitulo(chequeos: list[tuple[bool, str]]) -> str:
    """El peor grado de sus chequeos."""
    grados = {grado_de(ok, texto) for ok, texto in chequeos}
    return ERROR if ERROR in grados else PARCIAL if PARCIAL in grados else CUMPLE


Juez = Callable[[str, int], list[tuple[bool, str]]]


_AFIRMACIONES = re.compile(r"^## Afirmaciones\n(.*?)\n\nResponde", re.M | re.S)


def con_criterio(juez: Juez, modelo: str = "sonnet") -> Juez:
    """Un juez que, ante cada afirmación que da por no cumplida, pide el criterio del evaluador.

    CUMPLE y NO CUMPLE no distinguen un defecto de un camino equivalente, o de un texto
    del tutorial mal escrito. Lo que el juez rechaza pasa por `criterio.py`: RAZONABLE y
    DISCUTIBLE pasan (con su razón a la vista) e INACEPTABLE falla.
    """
    import criterio

    def juzgar_con_criterio(prompt: str, total: int) -> list[tuple[bool, str]]:
        veredicto = juez(prompt, total)
        if not criterio.activo():
            return veredicto
        bloque = _AFIRMACIONES.search(prompt)
        afirmaciones = re.findall(r"^\d+\. (.*)$", bloque.group(1), re.M) if bloque else []
        salida: list[tuple[bool, str]] = []
        for n, (ok, motivo) in enumerate(veredicto):
            if ok or n >= len(afirmaciones):
                salida.append((ok, motivo))
                continue
            try:
                # Sin las instrucciones de formato del juez: el evaluador las obedecía
                # (`1. CUMPLE`) en vez de contestar con su `NIVEL:`.
                contexto = prompt.split("\n\nResponde una línea por afirmación")[0]
                v = criterio.juzgar(
                    f"Un paso del tutorial de Tuku. Afirmación esperada: {afirmaciones[n]}",
                    f"El juez la dio por no cumplida: {motivo}",
                    contexto,
                    modelo,
                )
            except RuntimeError:
                salida.append((ok, motivo))
                continue
            salida.append((v.pasa, f"{v.nivel}: {v.razon}"))
        return salida

    return juzgar_con_criterio


def correr_capitulo(
    cap: Capitulo,
    vista: tui.Vista,
    *,
    juez: Juez | None,
    turnos: int | None = None,
) -> Resultado:
    """Un capítulo en pantalla: sus pasos, el juicio de cada `check` y lo general."""
    trabajo = sembrar(cap)
    v = trabajo / "mi-vault"
    reloj = Reloj(cap.numero)
    vista.nota(f"{cap.archivo.name} · {cap.titulo}")
    vista.nota(f"vault en {v}")
    chequeos: list[tuple[bool, str]] = []
    a_mano: list[str] = []
    agentes: list[dict[str, Any]] = []
    frases: list[str] = []
    ahora = ""
    for n, paso in enumerate(cap.pasos, 1):
        if turnos is not None and len(agentes) >= turnos:
            break
        ahora = reloj.ahora()
        vista.turno(n, len(cap.pasos), ahora)
        vista.damian(paso.texto, quien="Autor")
        registro = conversar.turno(
            v, paso.texto, ahora, en_vivo=vista.evento, en_error=vista.error
        )
        agentes.append(registro)
        frases.append(paso.texto)
        vista.cierre(registro)
        if juez is None:
            a_mano += [f"{paso.titulo or paso.texto}: {c}" for c in paso.checks]
        elif paso.checks:
            veredicto = juez(prompt_del_juez(cap, paso, registro, v), len(paso.checks))
            for afirmacion, (ok, motivo) in zip(paso.checks, veredicto, strict=True):
                chequeos.append(
                    (ok, f"Paso {n}: {afirmacion}" + (f" → {motivo}" if motivo else ""))
                )
    destino = conversar.cerrar(v, cap.id, f"Tutorial · capítulo {cap.numero} · {cap.titulo}")
    archivado = destino / ESCENARIO / "mi-vault" if destino else v
    plan = tui.Plan(cap.archivo, cap.titulo, "", frases, None, {}, [], literal=True)
    general = tui.evaluar(plan, agentes, tui.correr_doctor(archivado, ahora))
    chequeos = [*general.chequeos, *chequeos]
    grado = grado_del_capitulo(chequeos)
    ok = grado != ERROR
    vista._linea()
    vista._linea(f"━━ Capítulo {cap.numero}: {cap.titulo} ━━", "negrita")
    for bien, texto in chequeos:
        marca, color = _MARCA[grado_de(bien, texto)]
        vista._linea(f"  {marca} {texto}", color)
    if a_mano:
        vista._linea("Queda por leer a mano (no se verifica solo):", "tenue")
        for texto in a_mano:
            vista._linea(f"  - {texto}", "tenue")
    vista._linea(grado, _MARCA[grado][1], "negrita")
    return Resultado(cap, ok, chequeos, archivado, grado)
