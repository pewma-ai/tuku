"""The core of `learn`: what the assistant inferred about the author, as text.

Pure functions from text to text: they read no disk and no clock. `assistant` holds the use
cases that read the vault (`devel/borradores/asistente.md`, «Fase 5»).

`asistente/APRENDIDO.md` has one `##` section per inference. The heading is the rule, in one
line; under it the `Estado:` (`propuesta`, `ofrecida`, `aceptada` or `descartada`), an optional
`Tema:` and the `Evidencia:` list, one `- AAAA-MM-DD: registro` per record that holds it up:

```text
## Revisa el plan de la semana el lunes temprano

Estado: propuesta
Tema: planes

Evidencia:
- 2026-10-12: Revisé el plan a las 7 de la mañana.
- 2026-10-19: Dejé el plan listo antes de abrir el negocio.
```

An inference without evidence is rejected: each one carries its data, because a wrong one that
piles up is the known risk. Offering one to the author is a question in his next conversation
(the log carries it as `- [ ]`), and only his yes moves it into the chapter `El autor` of the
style book. **By hand:** write the section, or change its `Estado:`.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime

from tuku import todo_core
from tuku.assistant_core import LOG_FILE, LogLine, add_log_lines
from tuku.plan import Change
from tuku.resultado import Resultado

LEARNED_FILE = "asistente/APRENDIDO.md"

STATUSES = ("propuesta", "ofrecida", "aceptada", "descartada")

#: The statuses `learn mark` sets: a new inference is always `propuesta`.
MARKS = STATUSES[1:]

#: The file as `tuku init` seeds it; `template/vanilla/asistente/` holds the same text.
EMPTY_LEARNED = (
    "---\n"
    "type: Learned\n"
    'description: "Lo que el asistente infirió del autor, '
    'con los registros que lo sostienen."\n'
    "---\n"
    "\n"
    "Una sección por inferencia: la regla en el título, su `Estado:` y su `Evidencia:`. "
    "Se lee cuando hace falta (`tuku context learned`), no en cada sesión.\n"
)

_EVIDENCE = re.compile(r"^- (?P<d>\d{4}-\d{2}-\d{2}): (?P<t>\S.*)$")
_FIELD = re.compile(r"^(?P<k>Estado|Tema|Evidencia):\s*(?P<v>.*?)\s*$")


@dataclass(frozen=True)
class Evidence:
    """A record that holds an inference up: the day it is from and what it says."""

    day: date
    text: str

    def line(self) -> str:
        return f"- {self.day.isoformat()}: {self.text}"


@dataclass(frozen=True)
class Inference:
    """A section of `APRENDIDO.md`; `evidence` holds only the well-formed lines."""

    text: str
    status: str
    topic: str
    evidence: tuple[Evidence, ...]

    def render(self) -> list[str]:
        head = [f"## {self.text}", "", f"Estado: {self.status}"]
        if self.topic:
            head.append(f"Tema: {self.topic}")
        return [*head, "", "Evidencia:", *(e.line() for e in self.evidence)]


def parse_evidence(raw: str) -> Evidence | Resultado:
    """`2026-10-12: Revisé el plan a las 7` as evidence, or the rejection with the form."""
    day, sep, text = raw.partition(":")
    try:
        found = date.fromisoformat(day.strip())
    except ValueError:
        found = None
    if found is None or not sep or not text.strip():
        return Resultado.rechazo(
            f"la evidencia «{raw}» no tiene la forma `AAAA-MM-DD: registro`: "
            "la fecha del registro, dos puntos y lo que dice."
        )
    return Evidence(found, " ".join(text.split()))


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
            elif m := _EVIDENCE.match(line):
                try:
                    evidence.append(Evidence(date.fromisoformat(m["d"]), m["t"]))
                except ValueError:
                    continue
        found.append(Inference(chapter[0], status, topic, tuple(evidence)))
    return found


def _sections(text: str) -> list[tuple[str, list[str]]]:
    """`(heading, body lines)` of every `##` section, outside code fences."""
    from tuku import capitulos

    return [(c.nombre, list(c.cuerpo)) for c in capitulos.separar(text)]


def _same(a: str, b: str) -> bool:
    return todo_core.clave(a).lower() == todo_core.clave(b).lower()


def _span(lines: list[str], heading: str) -> tuple[int, int] | None:
    """`[start, end)` of the section whose heading is `heading`, or `None`."""
    start = next((i for i, x in enumerate(lines) if x == f"## {heading}"), None)
    if start is None:
        return None
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines)
    )
    return start, end


def _joined(lines: list[str]) -> str:
    return "\n".join(lines).rstrip("\n") + "\n"


def plan_learn(
    learned: str,
    log: str,
    *,
    body: str,
    evidence: Sequence[str],
    topic: str | None,
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku assistant learn`: a section for the inference, and the log.

    Without evidence it is rejected. Idempotent by text: the same inference again adds only
    the evidence it did not have, and with none new changes nothing.
    """
    if not evidence:
        return Resultado.rechazo(
            "una inferencia sin evidencia no se anota: agrega al menos un "
            '`--evidence "AAAA-MM-DD: registro"` con el registro que la sostiene.'
        )
    parsed: list[Evidence] = []
    for raw in evidence:
        item = parse_evidence(raw)
        if isinstance(item, Resultado):
            return item
        if item not in parsed:
            parsed.append(item)
    lines = learned.splitlines()
    existing = next((i for i in parse(learned) if _same(i.text, body)), None)
    if existing is None:
        new = Inference(body.strip(), "propuesta", (topic or "").strip(), tuple(parsed))
        sep = [""] if lines and lines[-1].strip() else []
        text = _joined([*lines, *sep, *new.render()]) if lines else _joined(new.render())
        what = f"inferencia anotada: «{new.text}» ({_count(len(parsed))})."
        files = {LEARNED_FILE: text}
        log_line = what
    else:
        fresh = [e for e in parsed if e not in existing.evidence]
        if not fresh:
            return Change({}, f"la inferencia ya estaba anotada: «{existing.text}».")
        span = _span(lines, existing.text)
        assert span is not None
        last = max((i for i in range(*span) if _EVIDENCE.match(lines[i])), default=span[1] - 1)
        lines[last + 1 : last + 1] = [e.line() for e in fresh]
        files = {LEARNED_FILE: _joined(lines)}
        what = f"evidencia agregada a «{existing.text}» ({_count(len(fresh))})."
        log_line = what
    new_log = add_log_lines(log, now.date(), [LogLine(log_line)], at=now.time())
    files[LOG_FILE] = new_log
    return Change(files, what)


def _count(n: int) -> str:
    return f"{n} evidencia" if n == 1 else f"{n} evidencias"


def _filtered(learned: str, status: str | None) -> list[Inference]:
    return [i for i in parse(learned) if status is None or i.status == status]


def plan_list(learned: str, status: str | None) -> Resultado:
    """What `tuku assistant learn list` prints: one line per inference."""
    found = _filtered(learned, status)
    if not found:
        of = f" con estado {status}" if status else ""
        return Resultado.hecho(f"sin inferencias{of}.")
    return Resultado.hecho(
        "\n".join(
            f"- {i.status}: {i.text} ({_count(len(i.evidence))}"
            f"{f'; tema {i.topic}' if i.topic else ''})"
            for i in found
        )
    )


def plan_mark(
    learned: str, log: str, *, text: str, status: str, now: datetime
) -> Change | Resultado:
    """The change of `tuku assistant learn mark`: the `Estado:` of the inference changes.

    `text` is the whole rule or a fragment that only one inference has. Marking `ofrecida`
    leaves the question for the author in the log as `- [ ]`. Idempotent.
    """
    if status not in MARKS:
        return Resultado.rechazo(
            f"`{status}` no es un estado que se marque. "
            f"Usa uno de {', '.join(f'`{s}`' for s in MARKS)}."
        )
    every = parse(learned)
    wanted = todo_core.clave(text).lower()
    hits = [i for i in every if _same(i.text, text)] or [
        i for i in every if wanted and wanted in todo_core.clave(i.text).lower()
    ]
    if not hits:
        hay = "; ".join(i.text for i in every) or "ninguna"
        return Resultado.rechazo(
            f"no hay una inferencia que diga «{text}». Anotadas: {hay}. "
            "Repite su texto de `tuku assistant learn list`."
        )
    if len(hits) > 1:
        return Resultado.rechazo(
            f"«{text}» calza con {len(hits)} inferencias ({'; '.join(i.text for i in hits)}): "
            "escribe más de su texto."
        )
    hit = hits[0]
    if hit.status == status:
        return Change({}, f"la inferencia ya estaba {status}: «{hit.text}».")
    lines = learned.splitlines()
    span = _span(lines, hit.text)
    assert span is not None
    at = next(
        (i for i in range(*span) if _FIELD.match(lines[i]) and lines[i].startswith("Estado")),
        None,
    )
    if at is None:
        lines[span[0] + 1 : span[0] + 1] = ["", f"Estado: {status}"]
    else:
        lines[at] = f"Estado: {status}"
    note = [LogLine(f"inferencia «{hit.text}»: {status}.")]
    if status == "ofrecida":
        note.append(LogLine(f"preguntar al autor si es así: «{hit.text}».", needs_author=True))
    return Change(
        {
            LEARNED_FILE: _joined(lines),
            LOG_FILE: add_log_lines(log, now.date(), note, at=now.time()),
        },
        f"inferencia «{hit.text}»: {status}.",
    )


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
                "Agrega bajo `Evidencia:` al menos un `- AAAA-MM-DD: registro`, "
                "o bórrala: una inferencia sin datos no se conserva."
            )
        if i.status not in STATUSES:
            hay = ", ".join(f"`{s}`" for s in STATUSES)
            found.append(
                f"{LEARNED_FILE}: error: la inferencia «{i.text}» tiene `Estado: {i.status}`. "
                f"Usa uno de {hay}."
            )
    return found
