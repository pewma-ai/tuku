"""tuku doctor entry: revisa los registros de `AHORA.md` y reporta. Nunca escribe.

Las dos ontologías de
`spec/bitacora.md` se tratan distinto en la misma zona de la línea:

- **Cerrada, de TUKU** (`**pendiente**`, `(Hecho)`, `**cadencia**`): estricta.
  Una marca que solo difiere en mayúsculas o en una letra es un error, porque
  ningún comando la va a reconocer y el autor cree que sí.
- **Abierta, del autor**: permisiva. Un tipo que no está en el libro de estilo
  se reporta como pregunta para formalizarlo después, nunca como error. Un lint
  que rechaza vocabulario nuevo impide que la organización emerja.

**Qué lee y escribe:** lee `AHORA.md` y las clasificaciones del libro de estilo. **No escribe.**
Verificar y corregir son operaciones distintas (`spec/cli.md`).
**A mano:** leer los registros comparando las marcas contra el libro
de estilo.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from tuku import ahora as _ahora
from tuku import link

#: La ontología cerrada, tal como `spec/bitacora.md` la fija. Crece solo cuando
#: TUKU incorpora una consecuencia nueva, nunca por uso del autor.
CERRADA = ("**Pendiente:**", "**cadencia**")

#: La marca tachada en vez del cuerpo, que ya no es válida: se reporta con su corrección.
TACHADA = "~~(Hecho)~~"

_HORA = re.compile(rf"^- (?:{link.ENLACE}: )?\((\d{{2}}):(\d{{2}})\) ")
_MARCA = re.compile(r"\*\*[^*\n]+\*\*|~~\([^)\n]+\)~~")

#: `(Hecho)` no lleva delimitadores, así que su mala escritura se busca en la
#: posición de la marca: tras la hora y el link del ámbito.
_CIERRE = re.compile(
    rf"^- (?:{link.ENLACE}: )?(?:\(\d{{2}}:\d{{2}}\) )?\((?P<texto>hecho)\)", re.IGNORECASE
)

ERROR = "error"
PREGUNTA = "pregunta"


@dataclass(frozen=True)
class Hallazgo:
    """Un hallazgo del lint. `correccion` no es opcional: `spec/cli.md` exige
    que toda salida nombre el defecto y qué hacer con él."""

    linea: int
    grado: str
    defecto: str
    correccion: str

    def __str__(self) -> str:
        marca = "error" if self.grado == ERROR else "pregunta"
        return f"AHORA.md:{self.linea}: {marca}: {self.defecto}. {self.correccion}"


def _normalizar(termino: str) -> str:
    """A term without case and without its closing colon: `señal`, `Señal:`."""
    return termino.casefold().rstrip(":").strip()


def clasificaciones_del_libro(libro: str) -> list[str]:
    """Las clasificaciones que el libro de estilo nombra: cada `**Término:**` del texto."""
    return list(dict.fromkeys(m.strip("*") for m in re.findall(r"\*\*[^*\n]+:\*\*", libro)))


def lint(ahora: str, *, abiertos: list[str]) -> list[Hallazgo]:
    """Los hallazgos de `AHORA.md`, en orden de aparición. No modifica nada."""
    hallazgos: list[Hallazgo] = []
    cerrada_plegada = {marca.casefold(): marca for marca in CERRADA}
    cerrada_plegada[TACHADA.casefold()] = "(Hecho)"
    abiertos_plegados = {termino.casefold() for termino in abiertos}
    abiertos_normalizados = {_normalizar(t): t for t in abiertos if t.endswith(":")}
    en_dia = False

    for n, linea in enumerate(ahora.splitlines(), start=1):
        if linea.startswith("#"):
            en_dia = _ahora.es_dia(linea)
        if linea.startswith("## "):
            continue

        # Un registro sin hora es válido en un día pasado (`spec/bitacora.md`).
        if not (_HORA.match(linea) or (en_dia and linea.startswith("- "))):
            continue

        cierre = _CIERRE.match(linea)
        if cierre is not None and cierre.group("texto") != "Hecho":
            hallazgos.append(
                Hallazgo(
                    n,
                    ERROR,
                    f"({cierre.group('texto')}) no es una marca de la ontología cerrada",
                    "Escríbela exactamente (Hecho), o ningún comando la reconoce.",
                )
            )

        for marca in _MARCA.findall(linea):
            if marca in CERRADA:
                continue
            canonica = cerrada_plegada.get(marca.casefold())
            if canonica is not None:
                hallazgos.append(
                    Hallazgo(
                        n,
                        ERROR,
                        f"{marca} no es una marca de la ontología cerrada",
                        f"Escríbela exactamente {canonica}, o ningún comando la reconoce.",
                    )
                )
                continue
            termino = marca.strip("*")
            parecida = abiertos_normalizados.get(_normalizar(termino))
            if termino not in abiertos and parecida is not None:
                hallazgos.append(
                    Hallazgo(
                        n,
                        ERROR,
                        f"{marca} está mal escrita",
                        f"Escríbela exactamente **{parecida}**, como en el libro de estilo.",
                    )
                )
                continue
            if termino.casefold() not in abiertos_plegados:
                hallazgos.append(
                    Hallazgo(
                        n,
                        PREGUNTA,
                        f"{marca} no está en el libro de estilo",
                        "Se acepta igual. Agrégalo al libro de estilo cuando sepas "
                        "qué significa.",
                    )
                )

    return hallazgos


def formatear(hallazgos: list[Hallazgo]) -> str:
    """El reporte, para persona y para agente. Es el mismo texto para los dos."""
    if not hallazgos:
        return "entry lint: sin hallazgos."
    errores = sum(1 for h in hallazgos if h.grado == ERROR)
    preguntas = len(hallazgos) - errores
    resumen = f"entry lint: {errores} error(es), {preguntas} pregunta(s)."
    return "\n".join([*(str(h) for h in hallazgos), resumen])
