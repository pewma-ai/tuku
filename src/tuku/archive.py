"""The history of `AHORA.md`: a mirror in yearly logbooks, and the end of old days.

`AHORA.md` is the author's to edit by hand and keeps the last `archive_weeks` full weeks
counted from Monday: with 2, from the Monday of the previous week up to today (a Monday
has 8 days, a Sunday 14). `reportes/bitacoras/AAAA.md`, one logbook per year, is `tuku`'s: every
day of `AHORA.md` is copied there whole, and only when the day falls out of the window it
leaves `AHORA.md`, so the history already has it. Only the records travel: the focus and
the pending callouts are derived or the author's, and are not copied. A yearly logbook
groups its days by month, newest first: `## Noviembre`, then `### 2026-11-05`, and under
it the records as `AHORA.md` writes them. The copy of a day replaces the logbook's: what
`AHORA.md` says is what the history keeps.

`plan_archive` is a pure planner over text: it receives `AHORA.md`, the logbooks
already in `reportes/bitacoras/` and the day of the command's `now`, and returns the `Change`
that mirrors the days and drops the ones past the window. Running it on its own result
yields an empty `Change`. `archivar_en_vault` runs first in every command that writes
and again when it finishes (`regenerate.rehacer`); one that only reads (`context`,
`doctor`) never does.

`AHORA.md` declares no range: its day headings take the year nearest to `today`. A vault
sown with cycles still carries `cycle`, `from` and `to` there; the first plan that writes
drops them.

`stamp` is the other half: a record dated before the window goes straight to the
logbook of its year, created if missing; one inside it goes to `AHORA.md` and to the copy
of its day.

Logbooks of older vaults, weekly (`bitacora-AAAAMMDD-AAAAMMDD.md`), are still read; nothing
is written to them.

**Qué lee y escribe:** lee `AHORA.md`, `reportes/bitacoras/` y los Valores del libro de estilo;
escribe `AHORA.md` y las bitácoras anuales.
**A mano:** copiar cada `## <día>` de `AHORA.md` a la bitácora de su año
(`reportes/bitacoras/AAAA.md`, con `type: Logbook`, `status: stable`, `from` y `to` del año),
bajo `## Mes` y `### AAAA-MM-DD`, solo con sus registros y con los días del más nuevo al
más viejo, recalcular las rutas de sus links desde `reportes/bitacoras/` y quitar de `AHORA.md`
los días anteriores a la ventana.
"""

from __future__ import annotations

import difflib
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from tuku import archivo, link
from tuku.ahora import dias, fecha_iso, rango
from tuku.config import SEMANAS_POR_DEFECTO, semanas_de_archivo
from tuku.init import MESES
from tuku.plan import Change, apply
from tuku.resultado import Resultado

#: The folder of the logbooks, relative to the vault.
LOGBOOK_DIR = "reportes/bitacoras"
#: The name of a yearly logbook, relative to the vault.
_NOMBRE = re.compile(rf"^{LOGBOOK_DIR}/(\d{{4}})\.md$")
#: The frontmatter fields of an `AHORA.md` sown with cycles, which no longer exist.
_CAMPOS_DEL_CICLO = re.compile(r"^(cycle|from|to):")


def week_of(day: date) -> tuple[date, date]:
    """The Monday and the Sunday of the week that contains `day`."""
    monday = day - timedelta(days=day.weekday())
    return monday, monday + timedelta(days=6)


def window_start(today: date, weeks: int = SEMANAS_POR_DEFECTO) -> date:
    """The first day `AHORA.md` keeps: the Monday `weeks - 1` weeks before this one."""
    return week_of(today)[0] - timedelta(weeks=weeks - 1)


def year_path(day: date) -> str:
    """`reportes/bitacoras/2026.md`, relative to the vault."""
    return f"{LOGBOOK_DIR}/{day.year}.md"


def new_year(year: int) -> str:
    """The text of an empty yearly logbook."""
    return (
        "---\n"
        "type: Logbook\n"
        "status: stable\n"
        f"from: {year}-01-01\n"
        f"to: {year}-12-31\n"
        "---\n"
        f"# {year}\n"
    )


def read_history(vault: Path) -> dict[str, str]:
    """Every yearly and weekly logbook of `reportes/bitacoras/`, by relative path."""
    carpeta = vault / LOGBOOK_DIR
    if not carpeta.is_dir():
        return {}
    return {
        p.relative_to(vault).as_posix(): archivo.leer(p) for p in sorted(carpeta.glob("*.md"))
    }


def destination(history: Mapping[str, str], day: date) -> tuple[str, str]:
    """Where the records of `day` are written: the logbook of its year.

    Returns the path and its text, which is a new empty logbook if the file does not exist.
    """
    path = year_path(day)
    return path, history.get(path) or new_year(day.year)


def _fin_de_seccion(lineas: list[str], ini: int) -> int:
    return next(
        (
            i
            for i in range(ini + 1, len(lineas))
            if lineas[i].startswith("## ") or lineas[i].strip() == "---"
        ),
        len(lineas),
    )


def _sin_blancos_dobles(lineas: list[str]) -> list[str]:
    """`lineas` without two blank lines in a row."""
    salida: list[str] = []
    for x in lineas:
        if x.strip() or (salida and salida[-1].strip()):
            salida.append(x)
    return salida


def _registros_de(lineas: list[str]) -> list[str]:
    """The record lines of a day section: from the first record on, trailing blanks out."""
    corte = next(
        (i for i, x in enumerate(lineas) if x.startswith("- ")),
        len(lineas),
    )
    registros = lineas[corte:]
    while registros and not registros[-1].strip():
        registros.pop()
    return registros


def _mes_de(linea: str) -> int | None:
    """El número de mes de un encabezado `## Noviembre`, o `None` si no es uno."""
    nombre = linea.removeprefix("## ").strip().casefold() if linea.startswith("## ") else ""
    return MESES.index(nombre) + 1 if nombre in MESES else None


def _insertar(lineas: list[str], destino: int, bloque: list[str]) -> tuple[list[str], int]:
    """`lineas` con `bloque` en `destino`, precedido de una línea en blanco; y dónde quedó."""
    antes = lineas[:destino]
    if antes and antes[-1].strip():
        antes = [*antes, ""]
    return [*antes, *bloque, *lineas[destino:]], len(antes)


def add_to_year(
    texto: str,
    fecha: date,
    registros: list[str],
    claves: Sequence[int | None] | None = None,
    *,
    reemplazar: bool = False,
    period: str | None = None,
    overwrite_period: bool = False,
) -> str:
    """`texto` (a yearly logbook) with `registros` under the day `fecha`, none repeated.

    With `reemplazar` they are the whole day: the ones the logbook had are dropped.

    The day goes under its month, `## Noviembre` then `### 2026-11-05` (or
    `### 2026-11-05 (turno)` when `period` is set), both newest first;
    a month or a day the logbook lacks is created in its place. The records of a day it
    already has are interleaved by hour (`entry.intercalar`).
    """
    from tuku import entry

    lineas = texto.splitlines()
    dia = f"### {fecha.isoformat()} ({period})" if period else f"### {fecha.isoformat()}"
    ini = next((i for i, x in enumerate(lineas) if fecha_iso(x) == fecha), None)
    if ini is None:
        mes = f"## {MESES[fecha.month - 1].capitalize()}"
        m_ini = next((i for i, x in enumerate(lineas) if x.strip() == mes), None)
        if m_ini is None:
            mas_viejo = next(
                (i for i, x in enumerate(lineas) if (m := _mes_de(x)) and m < fecha.month),
                len(lineas),
            )
            lineas, m_ini = _insertar(lineas, mas_viejo, [mes])
        m_fin = next(
            (i for i in range(m_ini + 1, len(lineas)) if lineas[i].startswith("## ")),
            len(lineas),
        )
        antes_de = next(
            (
                i
                for i in range(m_ini + 1, m_fin)
                if (f := fecha_iso(lineas[i])) is not None and f < fecha
            ),
            None,
        )
        if antes_de is None:
            antes_de = m_fin
            while antes_de > m_ini + 1 and not lineas[antes_de - 1].strip():
                antes_de -= 1
        lineas, ini = _insertar(lineas, antes_de, [dia])
    elif period and overwrite_period:
        lineas[ini] = dia
    fin = next(
        (
            i
            for i in range(ini + 1, len(lineas))
            if lineas[i].startswith("#") or lineas[i].strip() == "---"
        ),
        len(lineas),
    )
    previas = [] if reemplazar else [x for x in lineas[ini + 1 : fin] if x.startswith("- ")]
    lineas[ini + 1 : fin] = ["", *entry.intercalar(previas, registros, claves), ""]
    return "\n".join(_sin_blancos_dobles(lineas)).rstrip("\n") + "\n"


def without_cycle(ahora: str) -> str:
    """`ahora` without `cycle`, `from` and `to` in its frontmatter."""
    lineas = ahora.splitlines(keepends=True)
    if not lineas or lineas[0].strip() != "---":
        return ahora
    fin = next((i for i in range(1, len(lineas)) if lineas[i].strip() == "---"), None)
    if fin is None:
        return ahora
    return "".join(
        x for i, x in enumerate(lineas) if not (0 < i < fin and _CAMPOS_DEL_CICLO.match(x))
    )


def _del_dia(lineas: list[str], ini: int) -> tuple[int, list[str]]:
    """Where the day that starts at `ini` ends, and its records."""
    fin = _fin_de_seccion(lineas, ini)
    return fin, _registros_de(lineas[ini + 1 : fin])


def _registros_del_dia(texto: str, fecha: date) -> list[str]:
    """The records a yearly logbook has under the day `fecha`, in file order."""
    lineas = texto.splitlines()
    ini = next((i for i, x in enumerate(lineas) if fecha_iso(x) == fecha), None)
    return [] if ini is None else _del_dia(lineas, ini)[1]


def diferencias(antes: list[str], despues: list[str], donde: str) -> list[str]:
    """What the copy of a day loses or rewrites when it takes `despues`: one notice each.

    A diff of the two lists of records (`difflib`, the same one `diff` does): a record
    that is only in `antes` was deleted from `AHORA.md`; a `replace` is one rewritten by
    hand. What is only in `despues` is the normal flow and says nothing.
    """
    avisos: list[str] = []
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, antes, despues).get_opcodes():
        if op == "delete":
            avisos += [
                f"{donde}: aviso: se quitó de AHORA.md y sale del histórico: {x}"
                for x in antes[a0:a1]
            ]
        elif op == "replace":
            avisos += [
                f"{donde}: aviso: se cambió en AHORA.md y cambia en el histórico: {x} -> {y}"
                for x, y in zip(antes[a0:a1], despues[b0:b1], strict=False)
            ]
            avisos += [
                f"{donde}: aviso: se quitó de AHORA.md y sale del histórico: {x}"
                for x in antes[a0 + (b1 - b0) : a1]
            ]
    return avisos


def plan_archive(
    logbook: str,
    history: Mapping[str, str],
    *,
    today: date,
    weeks: int = SEMANAS_POR_DEFECTO,
) -> Change:
    """The change that mirrors the days of `logbook` in their yearly logbooks.

    Every day of `AHORA.md` that is not after `today` is copied whole to the logbook of its
    year, replacing the copy it had; the days before the window are then dropped from
    `AHORA.md`. The links of each record are recalculated for the new folder. The `Change`
    is empty when the history already says what `AHORA.md` says, nothing is past the window
    and `AHORA.md` carries no leftover of the cycles.
    """
    from tuku import entry
    from tuku import period as period_mod

    vacio = Change({}, "")
    original = logbook
    periodo_actual = period_mod.read(logbook)
    logbook = without_cycle(logbook)
    inicio = window_start(today, weeks)
    lineas = logbook.splitlines()
    work = dict(history)
    files: dict[str, str] = {}
    n = 0
    fuera = False
    avisos: list[str] = []
    propios = [
        (ini, fecha) for ini, _, fecha in dias(logbook, today) if fecha and fecha <= today
    ]
    for ini, fecha in reversed(propios):
        fin, registros = _del_dia(lineas, ini)
        if registros:
            path, texto = destination(work, fecha)
            movidos = [link.rebasar(x, "AHORA.md", path) for x in registros]
            p_dia = periodo_actual if fecha == today else None
            nuevo = add_to_year(
                texto,
                fecha,
                movidos,
                entry.claves_de(registros),
                reemplazar=True,
                period=p_dia,
                overwrite_period=p_dia is not None,
            )
            if nuevo != texto:
                n += len(registros)
                avisos += diferencias(
                    _registros_del_dia(texto, fecha),
                    _registros_del_dia(nuevo, fecha),
                    path,
                )
                work[path] = files[path] = nuevo
        if fecha < inicio:
            del lineas[ini:fin]
            fuera = True
    if fuera:
        lineas = _sin_blancos_dobles(lineas)
    texto = "\n".join(lineas)
    if logbook.endswith("\n") and not texto.endswith("\n"):
        texto += "\n"
    if not fuera and logbook == original:
        texto = original
    if texto == original and not files:
        return vacio
    propio = {"AHORA.md": texto} if texto != original else {}
    ordenados = {**propio, **dict(sorted(files.items()))}
    return Change(
        ordenados,
        f"copiados {n} registro(s) de AHORA.md a {LOGBOOK_DIR}/." if n else "",
        warnings=tuple(reversed(avisos)),
        regenerate=("AHORA.md", f"{LOGBOOK_DIR}/"),
    )


def archivar_en_vault(vault: Path, today: date) -> None:
    """Archives what fell out of the window; every command that writes calls it first.

    Idempotent: with nothing out of the window it writes nothing.
    """
    from tuku import layout

    ruta = vault / "AHORA.md"
    if not ruta.is_file() or not (vault / "PENDIENTES.md").is_file():
        return
    layout.migrate_vault(vault)
    plan = plan_archive(
        archivo.leer(ruta), read_history(vault), today=today, weeks=semanas_de_archivo(vault)
    )
    if plan.files:
        apply(vault, plan, today=today, conservar_fecha=True)
        for aviso in plan.warnings:
            print(f"tuku: {aviso}", file=sys.stderr)


@dataclass(frozen=True)
class Placement:
    """Where `stamp` put the records: the text of `AHORA.md` and any logbook that changed."""

    logbook: str
    extra: Mapping[str, str]


def stamp(
    logbook: str,
    history: Mapping[str, str],
    lines: list[str],
    *,
    day: date,
    today: date,
    weeks: int = SEMANAS_POR_DEFECTO,
    claves: Sequence[int | None] | None = None,
    period: str | None = None,
) -> Placement | Resultado:
    """`lines` under `day`: in `AHORA.md` and its copy, or only in the logbook of its year.

    A day after `today` is rejected. The lines come composed for `AHORA.md`; going to
    a logbook their links are recalculated. `claves` are the order keys of the lines
    that carry no hour (`entry.intercalar`).
    """
    from tuku import entry
    from tuku import period as period_mod

    if day > today:
        return Resultado.rechazo(
            f"el {day.isoformat()} todavía no llega: un registro cuenta lo que ya pasó. "
            "Corrige la fecha de --at."
        )
    path, texto = destination(history, day)
    try:
        if day >= window_start(today, weeks):
            stamped = entry.stamp(logbook, lines, day=day, claves=claves)
            if isinstance(stamped, Resultado):
                return stamped
            cuerpo = stamped.splitlines()
            entero = next(
                (_del_dia(cuerpo, ini)[1] for ini, _, f in dias(stamped, today) if f == day),
                [],
            )
            copia = [link.rebasar(x, "AHORA.md", path) for x in entero]
            p_eff = period
            if p_eff is None and day == today:
                p_eff = period_mod.read(logbook)
            nuevo = add_to_year(
                texto,
                day,
                copia,
                entry.claves_de(entero),
                reemplazar=True,
                period=p_eff,
                overwrite_period=p_eff is not None,
            )
            return Placement(stamped, {path: nuevo})
        if not lines:
            return Placement(logbook, {})
        movidas = [link.rebasar(x, "AHORA.md", path) for x in lines]
        return Placement(
            logbook,
            {
                path: add_to_year(
                    texto,
                    day,
                    movidas,
                    claves,
                    period=period,
                    overwrite_period=period is not None,
                )
            },
        )
    except ValueError as e:
        return Resultado.rechazo(f"{path}: {e}")


def text_for(
    logbook: str, history: Mapping[str, str], *, day: date, today: date, weeks: int
) -> str:
    """The text where a record of `day` would be written: `AHORA.md` or its logbook."""
    if day >= window_start(today, weeks):
        return logbook
    return destination(history, day)[1]


def lint_history(history: Mapping[str, str]) -> list[str]:
    """Findings of the yearly logbooks whose `from` and `to` disagree with their name."""
    hallazgos: list[str] = []
    for path in sorted(history):
        m = _NOMBRE.match(path)
        if m is None:
            continue
        anio = int(m.group(1))
        esperado = (date(anio, 1, 1), date(anio, 12, 31))
        sello = archivo.sello_valido(history[path])
        if sello is False:
            hallazgos.append(
                f"{path}: error: el texto ya no coincide con su sello `{archivo.SELLO}`: "
                "alguien lo editó fuera de `tuku`. Las bitácoras las escribe `tuku`: "
                "restáuralo desde una copia, o corrige AHORA.md si el cambio era de un día "
                "que sigue en la ventana, y corre cualquier comando que escribe."
            )
        elif sello is None:
            hallazgos.append(
                f"{path}: aviso: no tiene sello `{archivo.SELLO}`, así que no se puede "
                "saber si alguien la editó. El siguiente comando que escribe en ella lo agrega."
            )
        limites = rango(history[path])
        if limites != esperado:
            dice = (
                f"dice {limites[0].isoformat()} a {limites[1].isoformat()}"
                if limites
                else "no tiene `from` y `to` resueltos"
            )
            hallazgos.append(
                f"{path}: error: el nombre pide {esperado[0].isoformat()} a "
                f"{esperado[1].isoformat()} y el frontmatter {dice}. Corrige `from` y `to`, "
                "o renombra el archivo."
            )
    return hallazgos


def lint_window(ahora: str, *, today: date, weeks: int) -> list[str]:
    """Warnings for days of `AHORA.md` before the window; a writing command drops them."""
    inicio = window_start(today, weeks)
    fechas = (fecha for _, _, fecha in dias(ahora, today))
    fuera = [fecha for fecha in fechas if fecha is not None and fecha < inicio]
    return [
        f"AHORA.md: aviso: el día {fecha.isoformat()} es anterior a la ventana de "
        f"{weeks} semana(s) (desde el {inicio.isoformat()}). Cualquier comando que escribe "
        "lo quita de AHORA.md: el histórico de reportes/bitacoras/ ya lo tiene."
        for fecha in fuera
    ]


def lint_legacy(ahora: str, *, ciclo_user_md: bool) -> list[str]:
    """Warnings for what a vault sown with cycles still carries; commands ignore it."""
    hallazgos: list[str] = []
    if without_cycle(ahora) != ahora:
        hallazgos.append(
            "AHORA.md: aviso: el frontmatter trae `cycle`, `from` o `to` de los ciclos, que "
            "ya no existen y se ignoran. El primer comando que escribe los quita."
        )
    if ciclo_user_md:
        hallazgos.append(
            "reglas/ciclo.user.md: aviso: los ciclos ya no existen y ningún comando lo lee. "
            "Puedes borrarlo."
        )
    return hallazgos
