"""tuku note create / tuku doctor note: el zettelkasten, en su versión mínima.

Versión mínima: crear una nota a petición y
enlazarla. Las notas tipadas con plantilla y el destilado del histórico no
entran acá (`spec/notas.md`).

Crear una nota **es un hecho de la vida del autor**, que la pidió, así que deja
constancia en la bitácora. Mover un pendiente de escalón es un hecho del
sistema y no la deja. Esa es la línea, y no es arbitraria: lo que el autor hizo
se registra, lo que el sistema hizo por su cuenta no.

`lint` comprueba lo que se puede comprobar sin juicio: que cada enlace de
`## Ver además` (sección opcional) lleve texto de motivo detrás. Si el motivo es
pertinente o es relleno lo evalúa quien lee.

**Qué lee y escribe:** crea archivos en `notas/`. `lint` solo lee.
**A mano:** escribir el archivo en `notas/` con su frontmatter, y anotar en la
bitácora que se creó.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from tuku import archive, archivo, link
from tuku.config import SEMANAS_POR_DEFECTO, leer_preferencias, semanas_de_archivo
from tuku.plan import Change, apply
from tuku.resultado import Resultado
from tuku.scope_tree import ARCHIVED, Tree, read_tree, resolve_scope

VER_ADEMAS = "## Ver además"

#: El frontmatter de una nota: lo que va entre los dos primeros `---`.
_FRONTMATTER = re.compile(r"\A---\n(?P<cuerpo>.*?)\n---\n", re.S)


def aliases(nota: str) -> list[str]:
    """Los otros nombres de la nota: `aliases: [a, b]`, o la lista YAML en bloque.

    Es el campo que Obsidian usa para lo mismo; `tuku` lo lee sin Obsidian
    .
    """
    m = _FRONTMATTER.match(nota)
    if m is None:
        return []
    lineas = m.group("cuerpo").splitlines()
    for i, linea in enumerate(lineas):
        if not linea.startswith("aliases:"):
            continue
        resto = linea.removeprefix("aliases:").strip()
        if resto.startswith("["):
            valores = resto.strip("[]").split(",")
        else:
            valores = []
            for siguiente in lineas[i + 1 :]:
                if not siguiente.lstrip().startswith("- "):
                    break
                valores.append(siguiente.lstrip().removeprefix("- "))
        return [v.strip().strip("\"'") for v in valores if v.strip().strip("\"'")]
    return []


def con_updated(nota: str, hoy: date) -> str:
    """La nota con `updated: hoy` en su frontmatter, que se crea si falta.

    Va tras `created` si está, y si no, al final del frontmatter. Una nota sin
    frontmatter queda igual: no se inventa uno.
    """
    m = _FRONTMATTER.match(nota)
    if m is None:
        return nota
    lineas = [x for x in m.group("cuerpo").splitlines() if not x.startswith("updated:")]
    marca = f"updated: {hoy.isoformat()}"
    pos = next((i + 1 for i, x in enumerate(lineas) if x.startswith("created:")), len(lineas))
    lineas.insert(pos, marca)
    return "---\n" + "\n".join(lineas) + "\n---\n" + nota[m.end() :]


def titulo(nota: str, ruta: Path) -> str:
    """El `# Título` de la nota, o el nombre del archivo si no lo tiene."""
    for linea in nota.splitlines():
        if linea.startswith("# "):
            return linea.removeprefix("# ").strip()
    return ruta.stem


#: Un enlace de la sección "Ver además": markdown o wikilink, y lo que sigue.
_ENLACE = re.compile(rf"^\s*[*-]\s+{link.ENLACE}(?P<motivo>.*)$")


def slug(titulo: str) -> str:
    """El nombre de archivo de una nota, a partir de su título."""
    plano = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", plano.lower())).strip("-")


def compose(
    *,
    title: str,
    body: str,
    scope: str | None = None,
    today: date,
    rutas: Mapping[str, str] | None = None,
    aliases: Sequence[str] = (),
    autor: str | None = None,
    agent: str | None = None,
    why: str = "",
) -> str:
    """The text of a new note.

    El frontmatter lleva `type: Note`, que OKF 0.3 exige en cualquier archivo que
    guarde conocimiento, y `aliases`, `scope` y `author` si los hay. Una nota sin
    ámbito no lleva `scope`: el ámbito por defecto no se le impone. Also writes
    `generated` (`agent:<agent>` when `agent` is set, else `tuku`), and
    `x-tuku-authors` when `agent` is set.

    `## Ver además` conecta lo que el texto no dice por sí solo. `tuku` solo escribe
    el enlace al ámbito, y solo si quien escribe da el motivo (`why`): sin motivo
    el ámbito ya consta en `scope` y la sección no se escribe.
    """
    ver_ademas = ""
    if scope is not None and why.strip():
        enlace = link.enlace_ambito(scope, f"notas/{slug(title)}.md", rutas)
        if VER_ADEMAS in body.splitlines():
            # El cuerpo ya trae su `## Ver además` (con enlaces a otras notas): el
            # enlace al ámbito se suma a esa misma sección, que va al final.
            body = f"{body.rstrip()}\n* {enlace}: {why.strip()}"
        else:
            ver_ademas = f"\n{VER_ADEMAS}\n\n* {enlace}: {why.strip()}\n"

    def _q(item: str) -> str:
        return '"' + item.replace("\\", "\\\\").replace('"', '\\"') + '"'

    marca_aliases = f"aliases: [{', '.join(_q(a) for a in aliases)}]\n" if aliases else ""
    marca_scope = f"scope: {_q(scope)}\n" if scope else ""
    marca_autor = f"author: {_q(autor)}\n" if autor else ""
    creada = today.isoformat()
    by = f"agent:{agent}" if agent else "tuku"
    marca_generated = f'generated: {{ by: "{by}", at: {creada} }}\n'
    marca_authors = f'x-tuku-authors: ["agent:{agent}"]\n' if agent else ""
    return (
        f'---\ntype: "Note"\n{marca_aliases}{marca_scope}{marca_autor}'
        f"created: {creada}\nupdated: {creada}\n{marca_generated}{marca_authors}---\n\n"
        f"# {title}\n\n{body.strip()}\n{ver_ademas}"
    )


def registro_de_constancia(
    nota: Path,
    *,
    hour: str,
    scope: str | None = None,
    rutas: Mapping[str, str] | None = None,
) -> str:
    """La línea de bitácora que deja constancia de la nota creada.

    Va en `AHORA.md`, así que los dos links son relativos a ese archivo.
    """
    prefijo = f"{link.enlace_ambito(scope, 'AHORA.md', rutas)}: " if scope else ""
    nota_link = link.enlace(nota.stem, "AHORA.md", f"notas/{nota.name}")
    return f"- {prefijo}({hour}) Escribí la nota {nota_link}"


def lint(nota: str) -> list[str]:
    """Hallazgos de una nota. Solo lo verificable sin juicio."""
    lineas = nota.splitlines()
    if VER_ADEMAS not in lineas:
        return []
    hallazgos = []
    ini = lineas.index(VER_ADEMAS)
    for n, linea in enumerate(lineas[ini + 1 :], start=ini + 2):
        m = _ENLACE.match(linea)
        if m is None:
            continue
        if not m.group("motivo").strip(" :—-\t"):
            hallazgos.append(
                f"línea {n}: error: el enlace no dice para qué conecta. "
                f"Agrega el motivo después del enlace, en una frase."
            )
    return hallazgos


@dataclass(frozen=True)
class NoteState:
    """What `plan_create` reads: the scopes, `AHORA.md` if the vault has one, and `notas/`."""

    tree: Tree
    logbook: str | None
    notes: frozenset[str]
    history: Mapping[str, str] = field(default_factory=dict)
    weeks: int = SEMANAS_POR_DEFECTO
    autor: str | None = None


def plan_create(
    state: NoteState,
    *,
    title: str,
    body: str,
    scope: str | None,
    day: date | None,
    hour: str | None,
    record: bool,
    aliases: Sequence[str] = (),
    agent: str | None = None,
    why: str = "",
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku note create`: the note and its record in `AHORA.md`, or a rejection.

    **Nada se escribe hasta que todo cabe.** La constancia se compone y se prueba
    contra `AHORA.md` en memoria antes de tocar el disco, porque si el día es
    futuro la operación se rechaza entera. Escribir la nota primero dejaba el
    vault a medias, con una nota que nada registra, y el rechazo salía como
    traceback. La constancia de un día anterior a la ventana va a la bitácora
    semanal que le corresponde.
    """
    if not slug(title):
        return Resultado.rechazo(
            f"{title!r} no sirve de título: sin letras ni números no hay nombre de archivo."
        )
    if scope:
        resolved = resolve_scope(state.tree, scope)
        if isinstance(resolved, Resultado):
            return resolved
        scope = resolved

    hoy = day or now.date()
    hora = hour or now.strftime("%H:%M")
    nombre = f"{slug(title)}.md"
    ruta = f"notas/{nombre}"
    files: dict[str, str] = {}
    if nombre not in state.notes:
        files[ruta] = compose(
            title=title,
            body=body,
            scope=scope,
            today=hoy,
            rutas=state.tree.paths,
            aliases=aliases,
            autor=state.autor,
            agent=agent,
            why=why,
        )
    pages: tuple[str, ...] = ()
    if record and state.logbook is not None:
        constancia = registro_de_constancia(
            Path(nombre), hour=hora, scope=scope, rutas=state.tree.paths
        )
        donde = archive.text_for(
            state.logbook, state.history, day=hoy, today=now.date(), weeks=state.weeks
        )
        if constancia not in donde:
            placed = archive.stamp(
                state.logbook,
                state.history,
                [constancia],
                day=hoy,
                today=now.date(),
                weeks=state.weeks,
            )
            if isinstance(placed, Resultado):
                return placed
            if placed.logbook != state.logbook:
                files["AHORA.md"] = placed.logbook
            files.update(placed.extra)
            pages = (scope,) if scope else ()
    return Change(
        files,
        f"nota creada en {state.tree.vault / ruta}.",
        regenerate=(f"{archive.LOGBOOK_DIR}/",)
        if any(k.startswith(f"{archive.LOGBOOK_DIR}/") for k in files)
        else (),
        pages=pages,
    )


def crear_con_constancia(
    vault: Path,
    *,
    title: str,
    body: str,
    scope: str | None = None,
    day: date | None = None,
    hour: str | None = None,
    record: bool = True,
    batch: bool = False,
    aliases: Sequence[str] = (),
    agent: str | None = None,
    why: str = "",
    now: datetime,
) -> Resultado:
    """Escribe la nota y deja constancia en la bitácora. Idempotente.

    Crear una nota es un hecho de la vida del autor, que la pidió, así que se
    registra; mover un pendiente de escalón es del sistema y no se registra. Esa
    es la línea, y por eso la constancia va acá y no en un comando aparte.

    Repetir la operación no duplica nada: la nota no se reescribe si ya existe, y
    la constancia solo se añade si no estaba. `record=False` la omite; `batch=True`
    omite además el archivado y la regeneración de vistas. La decisión es de
    `plan_create`.
    """
    from tuku import index

    if not batch:
        archive.archivar_en_vault(vault, now.date())
    dir_notas = vault / "notas"
    ahora_path = vault / "AHORA.md"
    state = NoteState(
        read_tree(vault),
        logbook=None if batch else (archivo.leer(ahora_path) if ahora_path.is_file() else None),
        notes=frozenset(
            p.name for p in dir_notas.glob("*.md") if p.name not in ("AGENTS.md", "index.md")
        )
        if dir_notas.is_dir()
        else frozenset(),
        history={} if batch else archive.read_history(vault),
        weeks=semanas_de_archivo(vault),
        autor=leer_preferencias(vault).autor,
    )
    plan = plan_create(
        state,
        title=title,
        body=body,
        scope=scope,
        day=day,
        hour=hour,
        record=record and not batch,
        aliases=aliases,
        agent=agent,
        why=why,
        now=now,
    )
    result = apply(vault, plan)
    if result.ok and not batch:
        index.regenerate(vault)
    return result


def lint_del_vault(vault: Path, nota: Path | None = None) -> Resultado:
    """Revisa una nota, o todas las de `notas/` si no se nombra ninguna."""
    rutas = [nota] if nota is not None else []
    if nota is None:
        dir_notas = vault / "notas"
        if dir_notas.is_dir():
            # `AGENTS.md` e `index.md` (reservado OKF 0.3) no son notas.
            rutas = sorted(
                r for r in dir_notas.glob("*.md") if r.name not in ("AGENTS.md", "index.md")
            )
    if not rutas:
        return Resultado.hecho("sin notas que revisar.")

    hallazgos = [
        f"{ruta.name}: {error}" for ruta in rutas for error in lint(archivo.leer(ruta))
    ]
    if not hallazgos:
        return Resultado.hecho("sin hallazgos.")
    return Resultado.rechazo("\n".join(hallazgos), error=False)


def renombrar_en_vault(vault: Path, viejo: str, nuevo: str, *, now: datetime) -> Resultado:
    """Renombra una nota y arregla lo que la enlazaba.

    El caso de uso de `tuku note rename`. Una nota se nombra en tres lugares a
    la vez: el archivo, su `# título` y cada enlace que la menciona, entre
    ellos la constancia que dejó el día que se creó. Renombrar solo el archivo
    rompe los enlaces sin decirlo.

    `viejo` y `nuevo` son títulos: el archivo sale del `slug` de cada uno, igual
    que al crearla, así que el autor nombra la nota como la nombra siempre.
    """
    from tuku import index, rename

    archive.archivar_en_vault(vault, now.date())
    if not nuevo.strip():
        return Resultado.rechazo("falta el título nuevo. Pasa el nombre que quieres darle.")
    origen = vault / "notas" / f"{slug(viejo)}.md"
    destino = vault / "notas" / f"{slug(nuevo)}.md"
    if not origen.is_file():
        return Resultado.rechazo(
            f"no existe la nota {viejo!r} en notas/. Mira notas/ y confirma el título."
        )
    if origen == destino:
        return Resultado.hecho(f"la nota ya se llama {nuevo!r}: nada que hacer.")
    if destino.exists():
        return Resultado.rechazo(
            f"ya existe una nota {nuevo!r}. "
            f"Elige otro título, o funde las dos a mano y borra la que sobre."
        )

    origen.rename(destino)
    renombrada = rename.renombrar_titulo(archivo.leer(destino), nuevo.strip())
    archivo.escribir(destino, con_updated(renombrada, now.date()))

    # Los enlaces apuntan al nombre del archivo, no al título: `notas/<slug>.md`.
    enlaces = 0
    for ruta in archivo.vault_markdown(vault):
        texto = archivo.leer(ruta)
        salida, n = rename.renombrar_enlaces(texto, origen.stem, destino.stem)
        if n:
            enlaces += n
            archivo.escribir(ruta, salida)

    index.regenerate(vault)
    detalle = f" ({enlaces} enlace(s) actualizado(s))" if enlaces else ""
    return Resultado.hecho(f"nota {viejo!r} renombrada a {nuevo!r}{detalle}.")


def _with_archive_frontmatter(text: str, *, superseded_by: str | None = None) -> str:
    """Set `status: deprecated` (and optional `superseded_by`) in frontmatter."""
    m = _FRONTMATTER.match(text)
    if m is None:
        return text
    lines = m.group("cuerpo").splitlines()
    out: list[str] = []
    has_status = False
    has_superseded = False
    for line in lines:
        if re.match(r"^status\s*:", line):
            out.append("status: deprecated")
            has_status = True
        elif superseded_by is not None and re.match(r"^superseded_by\s*:", line):
            out.append(f"superseded_by: {superseded_by}")
            has_superseded = True
        else:
            out.append(line)
    if not has_status:
        out.append("status: deprecated")
    if superseded_by is not None and not has_superseded:
        out.append(f"superseded_by: {superseded_by}")
    return "---\n" + "\n".join(out) + "\n---\n" + text[m.end() :]


def _note_scope(text: str) -> str | None:
    """Read the scalar `scope:` value from a note's frontmatter, if any."""
    m = _FRONTMATTER.match(text)
    if m is None:
        return None
    for line in m.group("cuerpo").splitlines():
        key, sep, rest = line.partition(":")
        if sep and key.strip() == "scope":
            val = rest.strip().strip("\"'")
            return val or None
    return None


def _resolve_live_note(vault: Path, ref: str) -> Path | Resultado:
    """Resolve a note name, slug, or `notas/<slug>.md` path to a live file in `notas/`."""
    raw = ref.strip().replace("\\", "/")
    if not raw:
        return Resultado.rechazo("falta el nombre de la nota. Pasa su slug o ruta en notas/.")
    if raw.startswith("notas/"):
        raw = raw.removeprefix("notas/")
    if "/" in raw:
        return Resultado.rechazo(
            f"{ref!r} no es una nota viva en notas/. Pasa el slug o `notas/<slug>.md`."
        )
    stem = raw[:-3] if raw.endswith(".md") else raw
    dir_notas = vault / "notas"
    for candidate in (stem, slug(stem)):
        if not candidate or candidate in ("AGENTS", "index"):
            continue
        path = dir_notas / f"{candidate}.md"
        if path.is_file():
            return path
    return Resultado.rechazo(
        f"no existe la nota {ref!r} en notas/. Mira notas/ y confirma el nombre."
    )


def archive_in_vault(
    vault: Path,
    ref: str,
    *,
    superseded_by: str | None = None,
    batch: bool = False,
    now: datetime,
) -> Resultado:
    """Archive a live note under `notas/ARCHIVADOS/<slug>.md` and update vault links.

    Rejects before touching disk if the note does not exist in `notas/` or already
    exists in `notas/ARCHIVADOS/`. Marks the archived note frontmatter with
    `status: deprecated` (and `superseded_by` when provided), rewrites incoming and
    outgoing Markdown links across the vault, records the decision in `AHORA.md`
    unless `batch` is set, and regenerates `index.md` and `notas/index.md`.
    """
    from tuku import index, scope
    from tuku.config import ambito_por_defecto

    if not batch:
        archive.archivar_en_vault(vault, now.date())

    resolved = _resolve_live_note(vault, ref)
    if isinstance(resolved, Resultado):
        return resolved
    origen = resolved

    destino = vault / "notas" / ARCHIVED / origen.name
    if destino.exists():
        return Resultado.rechazo(
            f"ya existe {destino.relative_to(vault).as_posix()}. "
            f"Resuelve el conflicto en notas/{ARCHIVED}/ antes de archivar {origen.stem!r}."
        )

    ahora_path = vault / "AHORA.md"
    when = now.date()
    hora = now.strftime("%H:%M")
    if not batch and ahora_path.is_file():
        fits = archive.stamp(archivo.leer(ahora_path), {}, [], day=when, today=now.date())
        if isinstance(fits, Resultado):
            return fits

    def rel(ruta: Path) -> str:
        return ruta.relative_to(vault).as_posix()

    viejo_rel, nuevo_rel = rel(origen), rel(destino)
    note_text = archivo.leer(origen)
    textos = {
        p: archivo.leer(p) for p in archivo.vault_markdown(vault) if rel(p) != "notas/index.md"
    }

    destino.parent.mkdir(parents=True, exist_ok=True)
    origen.rename(destino)

    cambiados = 0
    for ruta, texto in textos.items():
        antes = rel(ruta)
        despues = nuevo_rel if antes == viejo_rel else antes
        salida = link.reubicar(texto, antes, despues, {viejo_rel: nuevo_rel})
        if salida != texto:
            archivo.escribir(vault / despues, salida)
            cambiados += 1

    actual = archivo.leer(destino)
    sup = superseded_by.strip() if superseded_by and superseded_by.strip() else None
    deprecated = _with_archive_frontmatter(actual, superseded_by=sup)
    if deprecated != actual:
        archivo.escribir(destino, deprecated)

    if not batch and ahora_path.is_file():
        tree = read_tree(vault)
        raw_scope = _note_scope(note_text)
        record_scope: str | None = None
        if raw_scope and raw_scope in tree.paths:
            record_scope = raw_scope
        else:
            default_scope = ambito_por_defecto(vault)
            if default_scope and default_scope in tree.paths:
                record_scope = default_scope
        prefijo = (
            f"{link.enlace_ambito(record_scope, 'AHORA.md', tree.paths)}: "
            if record_scope
            else ""
        )
        nota_link = link.enlace(destino.stem, "AHORA.md", nuevo_rel)
        constancia = f"- {prefijo}({hora}) **Decisión:** archivé la nota {nota_link}"
        original = archivo.leer(ahora_path)
        placed = archive.stamp(
            original,
            archive.read_history(vault),
            [constancia],
            day=when,
            today=now.date(),
            weeks=semanas_de_archivo(vault),
        )
        if isinstance(placed, Resultado):
            return placed
        if placed.logbook != original:
            archivo.escribir(ahora_path, placed.logbook)
        for ruta_extra, contenido in placed.extra.items():
            (vault / ruta_extra).parent.mkdir(parents=True, exist_ok=True)
            archivo.escribir(vault / ruta_extra, contenido)
        if record_scope:
            scope.actualizar_pagina(vault, record_scope, now.date())

    index.regenerate(vault)

    detalle = f" ({cambiados} archivo(s) con links actualizados)" if cambiados else ""
    return Resultado.hecho(f"nota {origen.stem!r} archivada en {nuevo_rel}{detalle}.")
