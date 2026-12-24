"""The core of `tuku/agents/APRENDIDO.md`: what the team inferred about the author, as text.

Pure functions from text to text: they read no disk and no clock. The file is written by
hand (the agents edit it directly); `tuku context learned` prints it and `tuku doctor`
checks it.

`tuku/agents/APRENDIDO.md` has one `##` section per inference. The heading is the rule, in one
line; under it a single paragraph `[AGENTE:] Evidencia: cita. sorpresa/aprendizaje/nota`.
The `AGENTE:` prefix is optional and the word `Evidencia:` is inline:

```text
## Delegar el código a subagentes con un modelo más caro

🛠️ CUÑADO: Evidencia: «usa subagentes para codificar». Me sorprendió que prefiriera delegar.
```

The older form still reads: an optional `Estado:` (`propuesta`, `ofrecida`, `aceptada` or
`descartada`), an optional `Tema:` and the `Evidencia:` list, one `- AAAA-MM-DD: registro`
per record that holds it up:

```text
## Revisa el plan de la semana el lunes temprano

Estado: propuesta
Tema: planes

Evidencia:
- 2026-10-12: Revisé el plan a las 7 de la mañana.
- 2026-10-19: Dejé el plan listo antes de abrir el negocio.
```

An inference without evidence is a problem for `tuku doctor`: each one carries its data,
because a wrong one that piles up is the known risk. Only the author's yes moves one into
the chapter `El autor` of the style book.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

LEARNED_FILE = "tuku/agents/APRENDIDO.md"

STATUSES = ("propuesta", "ofrecida", "aceptada", "descartada")

_EVIDENCE = re.compile(r"^- (?P<d>\d{4}-\d{2}-\d{2}): (?P<t>\S.*)$")
_FIELD = re.compile(r"^(?P<k>Estado|Tema|Evidencia):\s*(?P<v>.*?)\s*$")
_INLINE_EVIDENCE = re.compile(r"Evidencia:\s*(?P<t>\S.*)$")


@dataclass(frozen=True)
class Evidence:
    """A record that holds an inference up: the day it is from, if it has one, and its text."""

    day: date | None
    text: str

    def line(self) -> str:
        if self.day is None:
            return f"- {self.text}"
        return f"- {self.day.isoformat()}: {self.text}"


@dataclass(frozen=True)
class Inference:
    """A section of `APRENDIDO.md`; `evidence` holds only the well-formed lines."""

    text: str
    status: str
    topic: str
    evidence: tuple[Evidence, ...]


def parse(text: str) -> list[Inference]:
    """The inferences of the file, in order."""
    found: list[Inference] = []
    for chapter in _sections(text):
        status, topic, evidence = "", "", []
        for line in chapter[1]:
            if m := _FIELD.match(line):
                if m["k"] == "Estado":
                    status = m["v"]
                elif m["k"] == "Tema":
                    topic = m["v"]
                elif m["k"] == "Evidencia" and m["v"]:
                    evidence.append(Evidence(None, m["v"]))
            elif m := _EVIDENCE.match(line):
                try:
                    evidence.append(Evidence(date.fromisoformat(m["d"]), m["t"]))
                except ValueError:
                    continue
            elif m := _INLINE_EVIDENCE.search(line):
                evidence.append(Evidence(None, m["t"]))
        found.append(Inference(chapter[0], status, topic, tuple(evidence)))
    return found


def _sections(text: str) -> list[tuple[str, list[str]]]:
    """`(heading, body lines)` of every `##` section, outside code fences."""
    from tuku import capitulos

    return [(c.nombre, list(c.cuerpo)) for c in capitulos.separar(text)]


def render_context(learned: str | None) -> str:
    """What `tuku context learned` prints: every inference with its status and evidence."""
    found = parse(learned or "")
    if not found:
        return "sin inferencias anotadas."
    out: list[str] = []
    for i in found:
        topic = f"; tema: {i.topic}" if i.topic else ""
        out += [
            f"## {i.text}",
            "",
            f"estado: {i.status or 'sin estado'}{topic}",
            "",
            "evidencia:",
        ]
        out += [e.line() for e in i.evidence] or ["- ninguna"]
        out.append("")
    return "\n".join(out).rstrip("\n")


def problems(learned: str | None) -> list[str]:
    """What `tuku doctor` finds in the file, one sentence each with how it is right."""
    if learned is None:
        return []
    from tuku.doctor import tipo_declarado

    found: list[str] = []
    if tipo_declarado(learned) is None:
        found.append(
            f"{LEARNED_FILE}: error: no declara `type` en su frontmatter. "
            "Agrega `type: Learned`."
        )
    for i in parse(learned):
        if not i.evidence:
            found.append(
                f"{LEARNED_FILE}: error: la inferencia «{i.text}» no tiene evidencia. "
                "Agrega una `Evidencia:` con el texto que la sostiene (o un "
                "`- AAAA-MM-DD: registro` bajo `Evidencia:`), "
                "o bórrala: una inferencia sin datos no se conserva."
            )
        if i.status and i.status not in STATUSES:
            hay = ", ".join(f"`{s}`" for s in STATUSES)
            found.append(
                f"{LEARNED_FILE}: error: la inferencia «{i.text}» tiene `Estado: {i.status}`. "
                f"Usa uno de {hay}."
            )
    return found
