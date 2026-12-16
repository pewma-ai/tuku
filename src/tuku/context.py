"""tuku context: lo que el agente necesita para decidir, sin abrir archivos.

Solo lee. Sin tema van `style`, `entry` y `scope`, en ese orden:

| Tema | Qué trae | De dónde |
| --- | --- | --- |
| `style` | Sin tema, `El autor`, `Capacidad` y el período; con el tema, el libro | libro |
| `entry` | Cabecera viva de `AHORA.md` y registros desde `--since` | `AHORA.md`, `bitacoras/` |
| `scope` | Cada ámbito con sus keywords; sin tema, solo los no mostrados | `ambitos/` |
| `todo` | Pendientes abiertos (`--late`: solo atrasados; solo con el tema) | `PENDIENTES.md` |
| `note` | Nada todavía: las notas no están en el libro (solo con el tema) | — |
| `cadence` | Las cadencias vivas y su origen (solo con el tema) | `agents/`, `ambitos/` |
| `learned` | Las inferencias del asistente con su evidencia (solo con el tema) | `agents/` |

Sin tema, si el libro de estilo tiene capítulos con una línea `#todo:` bajo el título,
`context` no trae el contexto: trae la entrevista que el agente debe hacerle al usuario
para resolverlos, y después se vuelve a leer.

`--since` es un número de días o una fecha (`AAAA-MM-DD`); sin él, los
`context_since_days` de `Valores` (2 por defecto).

**A mano:** leer `El autor` y `Capacidad y restricciones` del libro, los últimos días de
`AHORA.md`, las `keywords` de cada página de `ambitos/` y la tabla de `PENDIENTES.md`.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from datetime import date, datetime, timedelta
from pathlib import Path, PurePosixPath

from tuku import archivo, capitulos, period
from tuku.resultado import Resultado

TEMAS = ("entry", "scope", "todo", "style", "note", "cadence", "learned")

#: Temas sin argumento; `todo`, `note`, `cadence` y `learned` entran solo si se piden.
EN_TODOS = ("style", "entry", "scope")

#: Días hacia atrás que lee `entry` sin `--since` ni `context_since_days` en el libro.
DESDE_POR_DEFECTO = 2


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
        sorted((vault / "bitacoras").glob("*.md")) if (vault / "bitacoras").is_dir() else []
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


def registros_con_origen(
    vault: Path, inicio: date, hoy: date | None = None
) -> list[tuple[date, str, str, str]]:
    """Los registros desde `inicio` como `(fecha, día, línea, archivo)`, del más viejo al nuevo.

    La misma lectura que `registros_desde`, sin agrupar: el reporte necesita de qué archivo
    sale cada línea para reescribir sus links.
    """
    return sorted(_recorrer(vault, inicio, hoy), key=lambda r: r[0])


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
    return "\n".join(lines[start:end]).strip()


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
                return f"[ambito: ARCHIVADOS/{nombre}]"
            if partes[-2] == nombre:
                return f"[ambito: {nombre}]"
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


def _entry_day(vault: Path, dia_obj: date, hoy: date) -> str:
    dias = [d for d in registros_desde(vault, dia_obj, hoy) if d[0] == dia_obj]
    if not dias:
        return f"sin registros el {dia_obj.isoformat()}."
    salida = "\n\n".join(f"## {dia}\n" + "\n".join(lineas) for _, dia, lineas in dias)
    return _compactar_enlaces(salida)


_AMBITO_CITADO = re.compile(r"\[ambito: ([^\]/]+)\]")


def _scope(vault: Path, mostrados: frozenset[str] = frozenset()) -> str:
    """El árbol de ámbitos con sus keywords, sin los `mostrados` en los registros.

    Un ámbito mostrado se omite; si tiene hijos que no, queda solo con su nombre, para
    que el árbol se entienda.
    """
    from tuku import scope_tree

    todos = scope_tree.leer(vault)
    raiz = vault / "ambitos"
    rutas = [(a, a.directorio.relative_to(raiz).parts) for a in todos]
    lineas = []
    for a, partes in rutas:
        propio = a.nombre not in mostrados
        con_hijos = any(
            q.nombre not in mostrados and p[: len(partes)] == partes and len(p) > len(partes)
            for q, p in rutas
        )
        if not propio and not con_hijos:
            continue
        palabras = f": {', '.join(a.keywords)}" if a.keywords and propio else ""
        lineas.append(f"{'  ' * (len(partes) - 1)}- {a.nombre}{palabras}")
    if lineas:
        return "\n".join(lineas)
    return "todos los ámbitos aparecen en los registros." if todos else "sin ámbitos."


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
    hondo. Se acumulan en cascada (`devel/borradores/cadencias.md`): cada cadencia dice su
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


def _entrevista(vault: Path) -> str | None:
    """The install interview when the stylebook has `#todo:` chapters, or `None`."""
    from tuku.config import LIBRO, archivo_vault

    ruta = archivo_vault(vault, LIBRO)
    if not ruta.is_file():
        return None
    pendientes = capitulos.por_resolver(capitulos.sin_frontmatter(archivo.leer(ruta)))
    if not pendientes:
        return None
    lista = "\n\n".join(
        "\n".join([f"## {cap.nombre}", *cap.cuerpo]).strip("\n") for cap, _ in pendientes
    )
    return "\n".join(
        [
            "# Antes de trabajar: entrevista de instalación",
            "",
            f"El libro de estilo (`{LIBRO}`) tiene capítulos con una línea `#todo:` bajo su",
            "título. Esto es una ENTREVISTA al usuario: hazla ahora, antes de registrar o",
            "abrir cualquier cosa, y no leas más contexto hasta terminarla. Abajo va el",
            "texto completo de cada capítulo pendiente: sus instrucciones y sus preguntas",
            "son las que manda el libro.",
            "",
            lista,
            "",
            "Cómo entrevistar:",
            "1. Pregunta UNA pregunta por vez y espera la respuesta antes de hacer la",
            "   siguiente. Nunca una lista de preguntas juntas.",
            "2. Usa tus métodos nativos para preguntarle al usuario (la herramienta de",
            "   preguntas o de entrevista de tu entorno, con opciones de respuesta cuando",
            "   las haya), y si no tienes una, pregunta en el chat, de a una.",
            "3. No inventes ni infieras lo que no dijo: escribe lo que responde, con sus",
            f"   palabras y en su voz, en `{LIBRO}`, en lugar del texto guía del capítulo.",
            "4. Si no quiere responder algo, déjalo fuera del capítulo y pregúntale si quita",
            "   igualmente la línea `#todo:` o la deja para después.",
            "5. Al terminar, borra la línea `#todo:` de cada capítulo resuelto y corre",
            "   `tuku doctor stylebook`, que debe quedar sin avisos.",
            "6. Vuelve a leer `tuku context`: con el libro resuelto trae el contexto de",
            "   trabajo, y ahí empiezas. Si el usuario prefiere postergar la entrevista,",
            "   puedes leer `tuku context entry`, `tuku context scope` y `tuku context todo`",
            "   por separado.",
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
        "note": ("Notas enlazables", lambda: _note(vault)),
        "cadence": ("Cadencias", lambda: _cadence(vault)),
        "learned": ("Lo aprendido", lambda: _learned(vault)),
    }
    if tema == "style":
        return _libro(vault, chapter)
    if tema is None and (entrevista := _entrevista(vault)) is not None:
        return Resultado.hecho(entrevista)
    temas = [tema] if tema else list(EN_TODOS)
    if len(temas) == 1:
        return Resultado.hecho(secciones[temas[0]][1]())
    if tema is None:
        registros = _entry(vault, inicio, hoy)
        mostrados = frozenset(_AMBITO_CITADO.findall(registros))
        secciones["entry"] = (secciones["entry"][0], lambda: registros)
        secciones["scope"] = (
            "Otros ámbitos",
            lambda: _scope(vault, mostrados),
        )
    cuerpo = "\n\n".join(
        f"# {titulo}\n\n{hacer()}" for titulo, hacer in (secciones[t] for t in temas)
    )
    if tema is None:
        vuelta = (now + timedelta(hours=1)).strftime("%H:%M")
        cuerpo += (
            f"\n\nINSTRUCCIÓN AL AGENTE: si la sesión sigue activa pasadas las {vuelta}, "
            "vuelve a ejecutar tuku context antes de responder"
        )
    return Resultado.hecho(cuerpo)
