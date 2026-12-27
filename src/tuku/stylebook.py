"""Changes to the style book that the assistant makes, as text to text.

Every change the assistant makes to `LIBRO-DE-ESTILO.md` goes through here and, from the
outside, through `tuku agents stylebook …`, so that a hook can be hung on it later. The
book is the author's: a change keeps every line of `Valores` it does not touch, comments
included, and is checked as YAML before it is written.

The only change so far is `set_periods`, the vocabulary of periods and their weekly rhythm.

**What it reads and writes:** the text of the book it is given. **By hand:** edit the
YAML block of the chapter `## Valores` and write `periods: [a, b]` and, with a weekly rhythm,
`period_starts: {a: lunes, b: sábado}`.
"""

from __future__ import annotations

import re

from tuku import config, period
from tuku.resultado import Resultado

_PERIODS_LINE = re.compile(
    r"^periods:[ \t]*(?P<value>\[[^\]\n]*\])(?P<rest>[ \t]*#.*)?[ \t]*$", re.M
)
_KEY = re.compile(r"^periods:", re.M)
_STARTS_LINE = re.compile(r"^period_starts:.*\n?", re.M)


def set_periods(book: str, names: list[str]) -> str | Resultado:
    """`book` with `periods` in its `Valores` set to `names`, or the rejection.

    The key is replaced where it is (its trailing comment stays) or added at the end of the
    block. The names are trimmed, must be words and spaces or will be quoted, and cannot
    repeat. The result must still be valid `Valores`.

    A name may carry the weekday it starts, `semana laboral=lunes`: together they are the
    rhythm, `period_starts`. Without any, the rhythm of the book stays if its periods do, and
    goes with them if one is gone.
    """
    pairs = [n.partition("=") for n in names]
    clean = [name.strip() for name, _, _ in pairs]
    starts = {name.strip(): day.strip().lower() for name, eq, day in pairs if eq}
    if not clean or any(not n for n in clean):
        return Resultado.rechazo(
            "indica al menos un período, sin vacíos: `tuku agents stylebook set-periods "
            "turno descanso`."
        )
    if len({n.lower() for n in clean}) != len(clean):
        return Resultado.rechazo(f"hay períodos repetidos en {', '.join(clean)}.")
    m = config._VALORES.search(book)
    if m is None:
        return Resultado.rechazo(
            f"{config.LIBRO} no tiene el capítulo `## Valores` con su bloque yaml. "
            "Agrégalo y vuelve a correr el comando."
        )
    block = m.group("yaml")
    line = f"periods: {period.flow_list(clean)}"
    if _PERIODS_LINE.search(block):
        new_block = _PERIODS_LINE.sub(lambda x: line + (x.group("rest") or ""), block, count=1)
    elif _KEY.search(block):
        return Resultado.rechazo(
            "`periods` en `## Valores` no es una lista en una línea: déjalo "
            "como `periods: [turno, descanso]` y vuelve a correr el comando."
        )
    else:
        new_block = block if block.endswith("\n") or not block else block + "\n"
        new_block += line + "\n"
    if not starts:
        kept = config.leer_preferencias(texto=book).period_starts
        if set(kept.values()) <= set(clean):
            starts = {name: period.WEEKDAYS[day] for day, name in sorted(kept.items())}
    new_block = _STARTS_LINE.sub("", new_block)
    if starts:
        flow = ", ".join(f"{period.quote(name)}: {day}" for name, day in starts.items())
        new_block = _PERIODS_LINE.sub(
            lambda x: x.group(0) + f"\nperiod_starts: {{{flow}}}", new_block, count=1
        )
    new_book = book[: m.start("yaml")] + new_block + book[m.end("yaml") :]
    try:
        data = config.valores_del_libro(new_book)
    except config.ValoresInvalidos as e:
        return Resultado.rechazo(f"el cambio dejaría `## Valores` ilegible: {e}")
    if data.get("periods") != clean or config.problemas_de_valores(data):
        return Resultado.rechazo(
            "el cambio no deja `## Valores` bien: "
            f"{'; '.join(config.problemas_de_valores(data)) or clean}."
        )
    return new_book
