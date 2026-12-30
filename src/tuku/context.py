"""tuku context: lo que el agente necesita para decidir, sin abrir archivos.

Solo lee. Sin tema van `style`, `user`, `entry` y `scope`, en ese orden:

| Tema | Qué trae | De dónde |
| --- | --- | --- |
| `style` | Sin tema, `El autor`, `Capacidad` y el período; con el tema, el libro | libro |
| `user` | El modelo de usuario; se omite mientras esté sin escribir | `tuku/agents/` |
| `entry` | Cabecera y registros desde `--since` | `AHORA.md`, `reportes/bitacoras/` |
| `scope` | Cada ámbito con sus keywords; sin tema, todos | `ambitos/` |
| `todo` | Pendientes abiertos (`--late`: solo atrasados; solo con el tema) | `PENDIENTES.md` |
| `note` | Nada todavía: las notas no están en el libro (solo con el tema) | — |
| `cadence` | Cadencias vivas y su origen (solo con el tema) | `ambitos/` |
| `learned` | Inferencias del asistente con su evidencia (solo con el tema) | `tuku/agents/` |

Sin tema, mientras `Quién soy`, `Mi ritmo` o `Cuánto intervienen` sigan como `(falta: …)`
en el libro, el contexto parte con un aviso que lleva a la skill `entrevista`.

Sin tema va compacto: los pendientes y los registros se agrupan por día y ámbito, los
registros sin la hora, y no hay negritas, cursivas ni backticks. Tampoco pasa de `LIMITE`
caracteres: si no cabe, se van las keywords de los ámbitos, cada registro se corta y salen
los registros más antiguos y los pendientes más lejanos; los capítulos del libro y el modelo
de usuario quedan enteros.

`--since` es un número de días o una fecha (`AAAA-MM-DD`); sin él, los
`context_since_days` de `Valores` (2 por defecto).

**A mano:** leer `El autor` y `Capacidad y restricciones` del libro, `MODELO-DE-USUARIO.md`,
los últimos días de `AHORA.md`, las `keywords` de cada página de `ambitos/` y la tabla de
`PENDIENTES.md`.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from datetime import date, datetime, timedelta
from itertools import groupby
from pathlib import Path, PurePosixPath

from tuku import archivo, capitulos, link, period
from tuku.archive import LOGBOOK_DIR
from tuku.resultado import Resultado

TEMAS = ("entry", "scope", "todo", "style", "user", "note", "cadence", "learned")

#: Temas sin argumento; `todo`, `note`, `cadence` y `learned` entran solo si se piden.
EN_TODOS = ("style", "user", "entry", "scope")

USER_MODEL_FILE = "tuku/agents/MODELO-DE-USUARIO.md"

#: Días hacia atrás que lee `entry` sin `--since` ni `context_since_days` en el libro.
DESDE_POR_DEFECTO = 2

#: Lo entrega el hook, y Claude Code corta lo que un hook dice a los 10.000 caracteres.
LIMITE = 9000

#: Largo de cada registro cuando el contexto no cabe.
REGISTRO_CORTO = 160

_RECORTADO = (
    "\n\nRecortado para que quepa. Lo que falta: `tuku context entry`, `tuku context todo` y "
    "`tuku context scope`."
)


def desde(valor: str | None, hoy: date, por_defecto: int = DESDE_POR_DEFECTO) -> date:
    """`--since`: un número de días hacia atrás desde `hoy`, o una fecha `AAAA-MM-DD`."""
    if valor is None:
        return hoy - timedelta(days=por_defecto)
    texto = valor.strip()
    if texto.isdigit():
        return hoy - timedelta(days=int(texto))
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise ValueError(
            f"--since {valor!r} no es un número de días ni una fecha AAAA-MM-DD: "
            "pasa --since 7 o --since 2026-08-01"
        ) from None


def _archivos_de_registros(vault: Path) -> list[Path]:
    """Las bitácoras y `AHORA.md`, de la más antigua a la más reciente."""
    cerradas = (
        sorted((vault / LOGBOOK_DIR).glob("*.md")) if (vault / LOGBOOK_DIR).is_dir() else []
    )
    return [*cerradas, vault / "AHORA.md"]


def _recorrer(
    vault: Path, inicio: date, hoy: date | None
) -> Iterator[tuple[date, str, str, str]]:
    """Cada registro desde `inicio` como `(fecha, día, línea, archivo)`, en el orden de lectura.

    `archivo` es la ruta, relativa al vault, del archivo de la línea: sus links parten de él.
    """
    from tuku.ahora import dias, fecha_del_dia, limites_de, rango
    from tuku.entry import registros

    ahora = vault / "AHORA.md"
    # `AHORA.md` manda sobre sus días: la bitácora los copia, y no se cuentan dos veces.
    en_ahora = (
        {f for _, _, f in dias(archivo.leer(ahora), hoy) if f is not None}
        if ahora.is_file()
        else set()
    )
    for ruta in _archivos_de_registros(vault):
        if not ruta.is_file():
            continue
        texto = archivo.leer(ruta)
        limites = limites_de(texto, hoy)
        propio = rango(texto)
        if limites is None or (propio is not None and propio[1] < inicio):
            continue
        lineas = texto.splitlines()
        for r in registros(texto):
            fecha = fecha_del_dia(f"## {r.dia}", *limites)
            if fecha is None or fecha < inicio or (ruta != ahora and fecha in en_ahora):
                continue
            yield fecha, r.dia, lineas[r.linea], ruta.relative_to(vault).as_posix()


def registros_desde(
    vault: Path, inicio: date, hoy: date | None = None
) -> list[tuple[date, str, list[str]]]:
    """Los días desde `inicio` con sus líneas de registro, del más nuevo al más viejo.

    `hoy` fecha los días de `AHORA.md`, que no declara rango.
    """
    dias: list[tuple[date, str, list[str]]] = []
    for fecha, dia, linea, _ in _recorrer(vault, inicio, hoy):
        if not dias or dias[-1][1] != dia:
            dias.append((fecha, dia, []))
        dias[-1][2].append(linea)
    # Del más nuevo al más viejo, como `AHORA.md`.
    dias.sort(key=lambda d: d[0], reverse=True)
    return dias


def _ahora_header(vault: Path) -> str:
    """Return the live preamble of `AHORA.md` up to the first `## ` heading."""
    ahora_path = vault / "AHORA.md"
    if not ahora_path.is_file():
        return ""
    lines = capitulos.sin_frontmatter(archivo.leer(ahora_path)).splitlines()
    start = next(
        (i + 1 for i, line in enumerate(lines) if line.strip() == "# Actividad diaria"),
        None,
    )
    if start is None:
        return ""
    end = next(
        (i for i in range(start, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    utiles = [line for line in lines[start:end] if not _COMENTARIO.fullmatch(line)]
    return "\n".join(utiles).strip()


_COMENTARIO = re.compile(r">?\s*<!--.*-->\s*")
_ENLACE_MD = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")


def _compactar_enlaces(texto: str) -> str:
    """Compact local `ambitos/` and `notas/` Markdown links to save tokens."""

    def _reemplazar(match: re.Match[str]) -> str:
        destino = match.group(1)
        rel = destino
        while rel.startswith("../"):
            rel = rel[3:]
        if not rel.endswith(".md"):
            return match.group(0)
        if rel.startswith("ambitos/"):
            partes = PurePosixPath(rel).parts
            if len(partes) < 3:
                return match.group(0)
            nombre = PurePosixPath(rel).stem
            if partes[1] == "ARCHIVADOS":
                return f"(ARCHIVADOS/{nombre})"
            if partes[-2] == nombre:
                return f"({nombre})"
            return match.group(0)
        if rel.startswith("notas/"):
            return f"[nota: {rel.removeprefix('notas/')}]"
        return match.group(0)

    return _ENLACE_MD.sub(_reemplazar, texto)


def _parse_day(valor: str, hoy: date) -> date:
    limpio = valor.strip().lower()
    if limpio == "hoy":
        return hoy
    if limpio == "ayer":
        return hoy - timedelta(days=1)
    try:
        return date.fromisoformat(limpio)
    except ValueError as e:
        raise ValueError(
            f"--day {valor!r} no es un día válido: usa AAAA-MM-DD, «ayer» o «hoy»."
        ) from e


def _entry(vault: Path, inicio: date, hoy: date) -> str:
    header = _ahora_header(vault)
    dias = registros_desde(vault, inicio, hoy)
    days_text = (
        "\n\n".join(f"## {dia}\n" + "\n".join(lineas) for _, dia, lineas in dias)
        if dias
        else f"sin registros desde el {inicio.isoformat()}."
    )
    salida = f"{header}\n\n{days_text}" if header else days_text
    return _compactar_enlaces(salida)


_CON_FECHA = re.compile(r"> - \*\((?P<dia>[^)]*?)(?: (?P<hora>\d{2}:\d{2}))?\)\* (?P<resto>.*)")


_CON_AMBITO = re.compile(r"(?P<ambito>\([^()]+\)): (?P<cuerpo>.*)")


def _por_ambito(textos: list[str]) -> list[str]:
    """Las viñetas de un día, juntas las de un ámbito; el que tiene una sola va en su línea."""
    grupos: dict[str, list[str]] = {}
    for n, texto in enumerate(textos):
        if m := _CON_AMBITO.fullmatch(texto):
            grupos.setdefault(m["ambito"], []).append(m["cuerpo"])
        else:
            grupos[f"{n}"] = [texto]
    lineas = []
    for ambito, cuerpos in grupos.items():
        if not ambito.startswith("("):
            lineas.append(f"  - {cuerpos[0]}")
        elif len(cuerpos) == 1:
            lineas.append(f"  - {ambito}: {cuerpos[0]}")
        else:
            lineas += [f"  - {ambito}", *(f"    - {c}" for c in cuerpos)]
    return lineas


def _hora_adentro(m: re.Match[str]) -> str:
    """`(salud): (10:00) ir al dentista`: la hora del pendiente, como la de un registro."""
    if not m["hora"]:
        return str(m["resto"])
    if con := _CON_AMBITO.fullmatch(m["resto"]):
        return f"{con['ambito']}: ({m['hora']}) {con['cuerpo']}"
    return f"({m['hora']}) {m['resto']}"


def _por_dia(vault: Path, inicio: date, hoy: date) -> tuple[list[str], list[str]]:
    """La cabecera y los registros, anidados por día y ámbito; los registros, sin la hora."""
    cabecera = []
    lineas = _compactar_enlaces(_ahora_header(vault)).splitlines()
    for dia, grupo in groupby(lineas, lambda x: (m := _CON_FECHA.match(x)) and m["dia"]):
        textos = [link.sin_formato(_CON_FECHA.sub(_hora_adentro, x)) for x in grupo]
        if dia is None:
            cabecera += textos
        else:
            cabecera += [f"> - {dia}", *(f"> {x}" for x in _por_ambito(textos))]
    registros = []
    for _, nombre, del_dia in registros_desde(vault, inicio, hoy):
        textos = []
        for linea in del_dia:
            m = link.REGISTRO.match(linea)
            assert m is not None, linea
            ambito = f"{m['ambito']}: " if m["ambito"] else ""
            textos.append(link.sin_formato(_compactar_enlaces(ambito + m["cuerpo"])))
        registros += [f"- {nombre}", *_por_ambito(textos)]
    return cabecera, registros or [f"sin registros desde el {inicio.isoformat()}."]


def _entry_sin_tema(vault: Path, inicio: date, hoy: date, sala: int | None = None) -> str:
    """Los pendientes y los registros por día; con `sala`, los que caben en ese largo.

    Quedan los registros más nuevos y los pendientes más próximos. Se reparten el espacio
    por mitades, y a cada uno le toca además lo que al otro le sobra.
    """
    cabecera, registros = _por_dia(vault, inicio, hoy)
    pendientes, dias = "\n".join(cabecera), "\n".join(registros)
    if sala is not None and len(pendientes) + len(dias) + 2 > sala:
        cortos = [
            f"{r[: REGISTRO_CORTO - 1]}…" if len(r) > REGISTRO_CORTO else r for r in registros
        ]
        dias = _hasta(cortos, max(sala // 2, sala - len(pendientes) - 2))
        pendientes = _hasta(cabecera, sala - len(dias) - 2)
    return f"{pendientes}\n\n{dias}".strip()


def _sangria(linea: str) -> int:
    sin_cita = linea.removeprefix("> ")
    return len(sin_cita) - len(sin_cita.lstrip())


def _hasta(lineas: list[str], largo: int) -> str:
    """Las primeras `lineas` que caben en `largo` caracteres."""
    caben: list[str] = []
    usado = 0
    for linea in lineas:
        usado += len(linea) + 1
        if usado > largo:
            while caben and _sangria(caben[-1]) < _sangria(linea):
                caben.pop()  # un día o un ámbito sin nada debajo se leería como vacío
            break
        caben.append(linea)
    return "\n".join(caben).strip()


def _entry_day(vault: Path, dia_obj: date, hoy: date) -> str:
    dias = [d for d in registros_desde(vault, dia_obj, hoy) if d[0] == dia_obj]
    if not dias:
        return f"sin registros el {dia_obj.isoformat()}."
    salida = "\n\n".join(f"## {dia}\n" + "\n".join(lineas) for _, dia, lineas in dias)
    return _compactar_enlaces(salida)


def _scope(vault: Path, *, keywords: bool = True) -> str:
    """El árbol de ámbitos con sus keywords."""
    from tuku import scope_tree

    lineas = []
    for a in scope_tree.leer(vault):
        nivel = len(a.directorio.relative_to(vault / "ambitos").parts) - 1
        palabras = f": {', '.join(a.keywords)}" if keywords and a.keywords else ""
        lineas.append(f"{'  ' * nivel}- {a.nombre}{palabras}")
    return "\n".join(lineas) or "sin ámbitos."


def _todo(vault: Path, hoy: date, late: bool = False) -> str:
    """Los pendientes abiertos; con `late`, solo los atrasados (`todo_core.atrasada`)."""
    from tuku import config, todo_core

    ruta = vault / "PENDIENTES.md"
    if not ruta.is_file():
        return "sin PENDIENTES.md."
    lineas = []
    escalera = config.escalera(vault)
    for f in todo_core.filas(archivo.leer(ruta)):
        vencido = todo_core.atrasada(f, hoy, escalera)
        if late and not vencido:
            continue
        vence = f", vence {f.vence}" if f.vence else ""
        atrasado = ", atrasado" if vencido else ""
        ambito = f" ({f.ambito})" if f.ambito else ""
        lineas.append(f"- {f.horizonte}{vence}{atrasado}: {f.cuerpo}{ambito}")
    return "\n".join(lineas) or (
        "sin pendientes atrasados." if late else "sin pendientes abiertos."
    )


CAPITULOS_DEL_AUTOR = ("El autor", "Capacidad y restricciones")


def _style(vault: Path) -> str:
    """Sin tema: `El autor` y `Capacidad y restricciones` del libro."""
    from tuku.config import LIBRO

    ruta = vault / LIBRO
    libro = capitulos.sin_frontmatter(archivo.leer(ruta)) if ruta.is_file() else ""
    partes = []
    for nombre in CAPITULOS_DEL_AUTOR:
        cap = capitulos.capitulo(libro, nombre)
        cuerpo = "\n".join(cap.cuerpo).strip() if cap is not None else ""
        if cuerpo:
            partes.append(f"## {nombre}\n\n{cuerpo}")
    cuerpo = "\n\n".join(partes) or "el libro no tiene el capítulo «El autor»."
    ahora = vault / "AHORA.md"
    periodo = period.read(archivo.leer(ahora)) if ahora.is_file() else None
    return f"{cuerpo}\n\nPeríodo en curso: {periodo}." if periodo else cuerpo


def _user_model(vault: Path) -> str:
    """The body of the user model, without its title and regeneration callout."""
    ruta = vault / USER_MODEL_FILE
    if not ruta.is_file():
        return ""
    lines = capitulos.sin_frontmatter(archivo.leer(ruta)).splitlines()
    kept = [line for line in lines if not line.startswith(("# ", ">"))]
    return "\n".join(kept).strip()


def _libro(vault: Path, capitulo: str | None) -> Resultado:
    """El libro de estilo tal cual, o uno solo de sus capítulos."""
    from tuku.config import LIBRO, archivo_vault

    libro = capitulos.sin_frontmatter(archivo.leer(archivo_vault(vault, LIBRO)))
    if capitulo is not None:
        encontrado = capitulos.capitulo(libro, capitulo)
        if encontrado is None:
            hay = ", ".join(f"«{c.nombre}»" for c in capitulos.separar(libro))
            return Resultado.rechazo(
                f"el libro de estilo no tiene el capítulo «{capitulo}». Los que tiene: {hay}."
            )
        libro = "\n".join([f"## {encontrado.nombre}", *encontrado.cuerpo])
    return Resultado.hecho(libro.strip("\n"))


def _cadence(vault: Path) -> str:
    """Las cadencias vivas, cada una con el `CADENCIAS.md` de donde viene.

    Las del asistente van primero y después las de los ámbitos, de lo más general a lo más
    hondo. Se acumulan en cascada: cada cadencia dice su
    origen y su alcance, que es la carpeta de su archivo. Un ámbito archivado en
    `ambitos/ARCHIVADOS/` ya no aporta las suyas.
    """
    from tuku import cadence

    bloques = []
    for ruta in cadence.files(vault):
        origen = ruta.relative_to(vault)
        caps = capitulos.separar(archivo.leer(ruta))
        if not caps:
            continue
        secciones = [f"# {origen.parent.as_posix()} (origen: {origen.as_posix()})"]
        for cap in caps:
            cuerpo = "\n".join(cap.cuerpo).strip("\n")
            secciones.append(f"## {cap.nombre}\n{cuerpo}")
        bloques.append("\n\n".join(secciones))
    return "\n\n".join(bloques) or "sin cadencias declaradas."


def _learned(vault: Path) -> str:
    """Lo aprendido: cada inferencia del asistente con su estado y su evidencia."""
    from tuku import learned_core

    ruta = vault / learned_core.LEARNED_FILE
    return learned_core.render_context(archivo.leer(ruta) if ruta.is_file() else None)


def _note(vault: Path) -> str:
    """Las notas todavía no están en el libro: no hay tipos de nota que listar."""
    return "sin tipos de nota: las notas todavía no están en el libro de estilo."


#: What the first conversation asks. The rest is asked when some task needs it.
_FIRST_QUESTIONS = re.compile(
    r"^- \*\*(Quién soy|Mi ritmo|Cuánto intervienen):\*\* \(falta:", re.MULTILINE
)
INTERVIEW_SKILL = "tuku/agents/asistente/skills/entrevista/SKILL.md"


def _interview(vault: Path) -> str | None:
    """The notice of the first conversation, while one of its questions is `(falta: …)`.

    A postponed answer is written `(más adelante, …)`, so it is not announced again.
    """
    missing = [m.group(1) for m in _FIRST_QUESTIONS.finditer(_style(vault))]
    if not missing:
        return None
    return "\n".join(
        [
            "# Primera conversación",
            "",
            f"Falta conocer al usuario: {', '.join(missing)}. Si eres el ASISTENTE y conversas",
            "con él, haz primero lo que pida y después sigue esta skill:",
            f"`{INTERVIEW_SKILL}`.",
        ]
    )


def del_vault(
    vault: Path,
    tema: str | None = None,
    since: str | None = None,
    *,
    now: datetime,
    late: bool = False,
    chapter: str | None = None,
    day: str | None = None,
) -> Resultado:
    """El contexto del `tema`, o de todos, como texto para leer de una vez.

    `chapter`, solo con `style`, deja un capítulo del libro de estilo.
    `day`, solo con `entry`, deja únicamente los registros de ese día.
    """
    hoy = now.date()
    from tuku.config import leer_preferencias

    if day is not None:
        try:
            dia_obj = _parse_day(day, hoy)
        except ValueError as e:
            return Resultado.rechazo(str(e))
        return Resultado.hecho(_entry_day(vault, dia_obj, hoy))

    try:
        inicio = desde(since, hoy, leer_preferencias(vault).context_since_days)
    except ValueError as e:
        return Resultado.rechazo(str(e))
    secciones: dict[str, tuple[str, Callable[[], str]]] = {
        "entry": (
            f"AHORA.md hasta el {inicio.isoformat()} (inclusive)",
            lambda: _entry(vault, inicio, hoy),
        ),
        "scope": ("Ámbitos y sus keywords", lambda: _scope(vault)),
        "todo": (
            "Pendientes atrasados" if late else "Pendientes abiertos",
            lambda: _todo(vault, hoy, late),
        ),
        "style": ("El autor y capacidad", lambda: _style(vault)),
        "user": ("Modelo del usuario", lambda: _user_model(vault) or "sin modelo de usuario."),
        "note": ("Notas enlazables", lambda: _note(vault)),
        "cadence": ("Cadencias", lambda: _cadence(vault)),
        "learned": ("Lo aprendido", lambda: _learned(vault)),
    }
    if tema == "style":
        return _libro(vault, chapter)
    temas = [tema] if tema else list(EN_TODOS)
    if tema is None and not _user_model(vault):
        temas.remove("user")
    if len(temas) == 1:
        return Resultado.hecho(secciones[temas[0]][1]())
    partes = {t: "" if t == "entry" else secciones[t][1]() for t in temas}
    partes = {t: link.sin_formato(texto) for t, texto in partes.items()}
    partes["entry"] = _entry_sin_tema(vault, inicio, hoy)

    def armar() -> str:
        return "\n\n".join(f"# {secciones[t][0]}\n\n{texto}" for t, texto in partes.items())

    antes = f"{interview}\n\n" if (interview := _interview(vault)) is not None else ""
    despues = _volver(vault, now)
    if len(antes) + len(armar()) + len(despues) > LIMITE:
        despues = _RECORTADO + despues
        sala = LIMITE - len(antes) - len(despues)
        partes |= {"scope": _scope(vault, keywords=False), "entry": ""}
        partes["entry"] = _entry_sin_tema(vault, inicio, hoy, max(0, sala - len(armar())))
        return Resultado.hecho(antes + armar()[:sala] + despues)
    return Resultado.hecho(antes + armar() + despues)


def _volver(vault: Path, now: datetime) -> str:
    """Sin hook, la instrucción de volver a correrlo: con hook lo recarga `pulse`."""
    from tuku.auto import load_config

    try:
        if load_config(vault).hook:
            return ""
    except ValueError:
        pass  # un `auto.toml` mal escrito tampoco deja correr el hook
    vuelta = (now + timedelta(hours=1)).strftime("%H:%M")
    return (
        f"\n\nINSTRUCCIÓN AL AGENTE: si la sesión sigue activa pasadas las {vuelta}, "
        "vuelve a ejecutar tuku context antes de responder"
    )
