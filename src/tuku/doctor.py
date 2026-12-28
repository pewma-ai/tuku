"""tuku doctor: ¿está sano el vault? Corre todos los lint y revisa las tablas.

Es la única entrada de revisión: cada tema (`TEMAS`) es el nombre de una revisión,
y sin tema corre todas. Junta los lint de cada archivo y agrega lo que ninguno
cubre: que las tablas de contrato existan y estén bien formadas. Es el comando de
quien vuelve al vault después de un mes y no se acuerda de qué revisar.

El libro de estilo es la única referencia: un hallazgo dice qué está mal y cómo
queda bien según el libro, para que una persona o un agente lo arregle con esa
salida y el libro, sin más contexto. El doctor nunca escribe: verificar y
corregir son operaciones distintas, y el conjunto canónico no se sobreescribe
sin que el autor lo apruebe (principio 3).

En un vault que lleva su código (`tuku/src/`) además lo compara con el original de su
versión en `~/.tuku/` (tema `src`) y corre sus tests (tema `tests`).

**Qué lee y escribe:** lee todo lo anterior. **No escribe.**
**A mano:** revisar cada archivo contra los ejemplos del libro, y que `Valores` sea YAML.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

from tuku import archivo, capitulos
from tuku.resultado import Resultado

#: Los `type` sin los cuales un vault no se puede describir entero.
#: El capítulo del libro de estilo que declara los `type` de Tuku.
TIPOS_DE_TUKU = "Formato OKF"

_FILA = re.compile(r"^\|\s*`([^`]+)`\s*\|")

#: Lo que en un documento del vault se lee como una invocación: algo entre
#: backticks que empieza por `tuku`. Se mira el archivo entero y no solo la
#: tabla, porque la prosa que rodea la tabla también nombra comandos.
_INVOCACION = re.compile(r"(?:`|^)tuku ([a-z]+(?: [a-z]+)?)(?=[` ]|$)", re.MULTILINE)

#: El `type` del frontmatter. Solo se mira el bloque de arriba del archivo.
_TYPE = re.compile(r"^type:\s*(.+?)\s*$", re.MULTILINE)

#: Los archivos sin los cuales el vault no opera.
ARCHIVOS_REQUERIDOS = (
    "AHORA.md",
    "PENDIENTES.md",
    "LIBRO-DE-ESTILO.md",
    "AGENTS.md",
)

#: Sin `type` a propósito: reglas de operación (`AGENTS.md`, `SKILL.md`) y los
#: archivos reservados de OKF 0.3 (`index.md`, `log.md`), que nunca son conceptos.
SIN_FRONTMATTER = ("AGENTS.md", "SKILL.md", "index.md", "log.md")

#: Allowed values for `x-tuku-origin` in a `SKILL.md` frontmatter.
SKILL_ORIGINS = frozenset({"tuku", "user"})


@dataclass(frozen=True)
class Revision:
    """El resultado de una de las revisiones que corre el doctor."""

    nombre: str
    salida: str
    sano: bool
    #: Una revisión sana con algo que el autor debería leer (una pregunta del
    #: lint, un vault sembrado con otra versión). Sin `--verbose` se muestra.
    aviso: bool = False


def tipos_declarados(types_md: str) -> list[str]:
    """Los `type` que declara una tabla de tipos (`| `Logbook` | ... |`), en orden.

    Cuenta desde la fila separadora, porque el encabezado de la tabla también
    lleva `type` entre backticks y si no se descarta se cuenta como un tipo más.
    Los callouts se saltan: son prosa dirigida al autor, no datos.
    """
    tipos: list[str] = []
    en_tabla = False
    for linea in types_md.splitlines():
        recortada = linea.strip()
        if recortada.startswith(">"):
            # Un callout es prosa para el autor. La tabla es lo único que se lee.
            continue
        if recortada.startswith("|") and set(recortada) <= set("| -: "):
            en_tabla = True
            continue
        if not recortada.startswith("|"):
            en_tabla = False
            continue
        if en_tabla and (m := _FILA.match(recortada)):
            tipos.append(m.group(1))
    return tipos


def tipos_de_tuku(libro: str) -> list[str]:
    """Los `type` de Tuku: la tabla del capítulo «Formato OKF» del libro de estilo."""
    cap = capitulos.capitulo(libro, TIPOS_DE_TUKU)
    return tipos_declarados("\n".join(cap.cuerpo)) if cap else []


def comandos_de_despacho(agents_md: str) -> list[str]:
    """Los comandos que el `AGENTS.md` del vault nombra, sin repetir y en orden."""
    vistos: list[str] = []
    for m in _INVOCACION.finditer(agents_md):
        if m.group(1) not in vistos:
            vistos.append(m.group(1))
    return vistos


def inexistentes(nombrados: list[str], comandos: frozenset[str]) -> list[str]:
    """Los nombrados que no son un comando del CLI.

    `context scope` o `doctor todo` existen: son un comando sin verbos seguido
    de su TEMA. Un prefijo de comando (`scope`, `assistant task`, `assistant
    stylebook`) también: nombra la familia de sus subcomandos.
    """
    prefijos = {
        " ".join(partes[:i])
        for c in comandos
        for partes in (c.split(),)
        for i in range(1, len(partes))
    }
    return [
        c
        for c in nombrados
        if c not in comandos and c.split()[0] not in comandos and c not in prefijos
    ]


def revisar_despacho(
    agents_md: str | None,
    comandos: frozenset[str],
    *,
    extra_files: dict[str, str] | None = None,
) -> Revision:
    """Verify that AGENTS.md and agent SKILL.md files only name real CLI commands.

    Root `AGENTS.md` is always required. When `extra_files` is provided (such as
    `tuku/agents/**/AGENTS.md` and `tuku/agents/**/SKILL.md`), commands named across all
    of them are checked and any unknown command is reported against its file.
    """
    if agents_md is None:
        return Revision(
            "dispatch",
            "AGENTS.md: error: falta el archivo. Es lo que le dice a un agente a "
            "dónde va cada cosa; sin él, cada arnés opera el vault a su manera.",
            False,
        )

    files: list[tuple[str, str]] = [("AGENTS.md", agents_md)]
    if extra_files:
        files.extend(sorted(extra_files.items()))

    vistos: list[str] = []
    problemas: list[str] = []
    for ruta, texto in files:
        nombrados = comandos_de_despacho(texto)
        for cmd in nombrados:
            if cmd not in vistos:
                vistos.append(cmd)
        faltan = inexistentes(nombrados, comandos)
        if faltan:
            lista = ", ".join(f"`tuku {c}`" for c in faltan)
            problemas.append(
                f"{ruta}: error: nombra comandos que no existen: {lista}. "
                f"Corrige el archivo, o agrega el comando al CLI si es el que falta."
            )

    if problemas:
        return Revision("dispatch", "\n".join(problemas), False)

    if not vistos:
        return Revision(
            "dispatch",
            "AGENTS.md: error: no nombra ningún comando. La tabla de despacho es "
            "lo que traduce lo que el autor dice a una invocación de `tuku`.",
            False,
        )

    return Revision("dispatch", f"dispatch: {len(vistos)} comandos, todos existen.", True)


def tipo_declarado(texto: str) -> str | None:
    """El `type` del frontmatter de un archivo, o `None` si no lo tiene.

    Se mira solo el bloque de arriba: un `type:` en el cuerpo es prosa, no
    metadato, y confundirlos daría por bueno un archivo sin frontmatter.
    """
    if not texto.startswith("---\n"):
        return None
    fin = texto.find("\n---", 4)
    if fin == -1:
        return None
    m = _TYPE.search(texto[4:fin])
    if not m:
        return None
    val = m.group(1)
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        return val[1:-1]
    return val


def ausente(nombre: str, falta: str) -> Revision:
    """La revisión que no se pudo correr porque su archivo no está."""
    return Revision(nombre, f"{nombre}: no se pudo revisar, falta {falta}.", False)


def revisar_archivos(vault: Path) -> Revision:
    """Verifica que estén los archivos sin los cuales el vault no opera."""
    faltan = [r for r in ARCHIVOS_REQUERIDOS if not (vault / r).is_file()]
    if faltan:
        return Revision(
            "files",
            "\n".join(f"{r}: error: falta el archivo." for r in faltan),
            False,
        )
    salida = f"files: los {len(ARCHIVOS_REQUERIDOS)} requeridos están."
    return Revision("files", salida, True)


def _skill_origin_error(path: str, text: str) -> str | None:
    """Return an error message if a `SKILL.md` declares an invalid `x-tuku-origin`."""
    normalized = text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        return None
    end = normalized.find("\n---", 4)
    if end == -1:
        return None
    try:
        meta = yaml.safe_load(normalized[4:end])
    except yaml.YAMLError:
        return None
    if not isinstance(meta, dict) or "x-tuku-origin" not in meta:
        return None
    origin = meta["x-tuku-origin"]
    if isinstance(origin, str) and origin in SKILL_ORIGINS:
        return None
    shown = '""' if origin is None else origin
    return (
        f"{path}: error: `x-tuku-origin: {shown}` no es válido en una skill. "
        'Usa `"tuku"` (de plantilla) o `"user"` (propia del vault).'
    )


def revisar_frontmatter(vault: Path, *, tipos_validos: list[str]) -> Revision:
    """Revisa que cada archivo del vault declare un `type` que la tabla conozca.

    Recorre el vault entero. No exige un `type` concreto por carpeta: exige que
    exista y, si el libro declara una tabla de tipos, que esté en ella. Es lo que
    hace legible el archivo para cualquier cosa que hable OKF.

    Los `AGENTS.md` y los `SKILL.md` quedan fuera del chequeo de `type`: son reglas
    de operación, no conocimiento. En `SKILL.md`, si declara `x-tuku-origin`, se
    valida que sea `"tuku"` o `"user"`.
    """
    problemas: list[str] = []
    revisados = 0

    for ruta in archivos_md(vault):
        md = vault / ruta
        if md.name == "SKILL.md":
            if err := _skill_origin_error(ruta, archivo.leer(md)):
                problemas.append(err)
            continue
        if md.name in SIN_FRONTMATTER:
            continue
        revisados += 1
        tipo = tipo_declarado(archivo.leer(md))
        if tipo is None:
            problemas.append(
                f"{ruta}: error: no declara `type` en su frontmatter. "
                "Agrégalo con uno de los del libro de estilo."
            )
        elif tipos_validos and tipo not in tipos_validos:
            problemas.append(
                f"{ruta}: error: `type: {tipo}` no está en el libro de estilo. "
                "Usa uno de su tabla, o agrégalo a ella."
            )

    if problemas:
        return Revision("frontmatter", "\n".join(problemas), False)
    return Revision("frontmatter", f"frontmatter: {revisados} archivos con `type`.", True)


def revisar_valores(libro: str | None, vault: Path | None = None) -> Revision:
    """Que el bloque YAML de `## Valores` del libro se pueda leer y sus valores sirvan."""
    from tuku.config import LIBRO, ValoresInvalidos, problemas_de_valores, valores_del_libro

    if libro is None:
        return ausente("values", LIBRO)
    try:
        datos = valores_del_libro(libro)
    except ValoresInvalidos as e:
        return Revision(
            "values", f"{LIBRO}: error: {e}. Mientras tanto rigen los de fábrica.", False
        )
    problemas = problemas_de_valores(datos)
    ambito = datos.get("scope_default")
    if (
        isinstance(ambito, str)
        and vault is not None
        and (ambito == "ARCHIVADOS" or not (vault / "ambitos" / ambito).is_dir())
    ):
        problemas.append(
            f"`scope_default: {ambito}` no es un ámbito de `ambitos/`: "
            "usa uno que exista, como `personal`."
        )
    if problemas:
        lineas = [f"{LIBRO}: error: {p} Mientras tanto rige el de fábrica." for p in problemas]
        return Revision("values", "\n".join(lineas), False)
    if not datos:
        return Revision(
            "values", "values: el libro no tiene `## Valores`; rigen los de fábrica.", True
        )
    return Revision("values", f"values: {len(datos)} valores en el libro.", True)


def archivos_md(vault: Path) -> list[str]:
    """Los `.md` del vault (`archivo.vault_markdown`), relativos a él y con `/`.

    Además sin lo que empieza con `_`, que no es del vault: son notas de quien
    desarrolla, y la salida del doctor la lee un agente del vault.
    """
    relative = [p.relative_to(vault).as_posix() for p in archivo.vault_markdown(vault)]
    return [rel for rel in relative if not any(x.startswith("_") for x in rel.split("/"))]


def revisar_links(vault: Path) -> Revision:
    """Reporta los wikilinks escritos a mano y los links Markdown rotos.

    El wikilink lo convierte `tuku fix link`; el link roto sale de ahí como
    decisión del autor, porque elegir el destino es juicio. Las transclusiones
    (`![[...]]`) y el código no cuentan. No escribe nada.
    """
    from tuku import link

    def existe(ruta: str) -> bool:
        return (vault / ruta).exists()

    hallazgos = []
    for rel in archivos_md(vault):
        texto = archivo.leer(vault / rel)
        hallazgos += [
            f"{rel}:{w.linea}: error: {w.original} es un wikilink y Tuku escribe links "
            "Markdown. Corrígelo con `tuku fix link`."
            for w in link.wikilinks(texto)
        ]
        hallazgos += [
            f"{rel}:{r.linea}: error: el link [{r.texto}]({r.destino}) apunta a un "
            "archivo que no existe. `tuku fix link` lo lista entre las decisiones."
            for r in link.rotos(texto, rel, existe)
        ]
    if not hallazgos:
        return Revision("link", "link: sin wikilinks ni links rotos.", True)
    resumen = f"link: {len(hallazgos)} error(es)."
    return Revision("link", "\n".join([*hallazgos, resumen]), False)


def fuente_de_referencia(variante: str = "vanilla") -> Path | None:
    """El template original con el que comparar el vault, si está.

    Es el árbol del que salió el vault: el original de su versión en `~/.tuku/`, o
    el checkout en desarrollo. `None` si no hay ninguno, que es el caso de un vault
    llevado a otra máquina.
    """
    from tuku.init import TukuHomeInvalido, template_dir

    try:
        return template_dir(variante)
    except TukuHomeInvalido:
        return None


def archivo_opcional(vault: Path, relativo: str) -> str | None:
    """El contenido de un archivo del vault, o `None` si no está."""
    p = vault / relativo
    return archivo.leer(p) if p.is_file() else None


def formatear(
    revisiones: list[Revision],
    *,
    verbose: bool = False,
) -> str:
    """El reporte, para persona y para agente.

    Sin `verbose` muestra solo lo que hay que leer: las revisiones con
    hallazgos y las que traen un aviso. Con `verbose`, todas. El cierre
    (`doctor: ...`) sale siempre.

    Lo que manda es el libro del vault, y el cierre lo dice.
    """
    rotas = [r for r in revisiones if not r.sano]
    mostradas = revisiones if verbose else [r for r in revisiones if not r.sano or r.aviso]
    cuerpo = "\n".join(r.salida for r in mostradas)
    if not rotas:
        cierre = "doctor: el vault está sano."
        return f"{cuerpo}\n{cierre}" if cuerpo else cierre

    nombres = ", ".join(r.nombre for r in rotas)
    lineas = [cuerpo, f"doctor: {len(rotas)} revisión(es) con hallazgos: {nombres}."]
    lineas.append(
        "Arregla cada hallazgo como dice, con el libro de estilo del vault "
        "(`LIBRO-DE-ESTILO.md`); el doctor no toca nada."
    )
    return "\n".join(lineas)


def revisar_todo(vault: Path, hoy: date | None = None) -> Revision:
    """`doctor todo` sobre el vault, como una revisión del doctor."""
    from tuku import todo

    h_todo, avisos = todo.hallazgos_del_vault(vault, hoy)
    if not h_todo and not avisos:
        return Revision("todo", "todo: sin hallazgos.", True)
    cierre = f"todo: {len(h_todo)} error(es), {len(avisos)} aviso(s)."
    return Revision(
        "todo",
        "\n".join([*h_todo, *avisos, cierre]),
        not h_todo,
        aviso=not h_todo,
    )


def revisar_notas(vault: Path, nota: Path | None = None) -> Revision:
    """`note`: cada enlace de `## Ver además` dice para qué conecta."""
    from tuku import note

    r = note.lint_del_vault(vault, nota)
    if r.ok:
        return Revision("note", f"note: {r.mensaje}", True)
    hallazgos = r.mensaje.splitlines()
    return Revision(
        "note", "\n".join([*hallazgos, f"note: {len(hallazgos)} hallazgo(s)."]), False
    )


@dataclass(frozen=True)
class _Check:
    """What one topic needs to run: the vault and the arguments of `revisar_vault`."""

    vault: Path
    comandos: frozenset[str] | None
    nota: Path | None
    hoy: date | None = None
    tema: str | None = None

    def read(self, relative: str) -> str | None:
        return archivo_opcional(self.vault, relative)


def capitulos_por_resolver(libro: str) -> list[str]:
    """Warnings for the chapters of `libro` with a `#todo:` line right under the heading.

    The line is `#todo: el usuario debe revisar este capítulo` (a chapter copied from the
    template). Whoever resolves the chapter with the author deletes the line.
    """
    return [
        f"LIBRO-DE-ESTILO.md:{cap.linea}: aviso: el capítulo `## {cap.nombre}` tiene "
        f"pendiente «{texto}». Resuélvelo con el usuario, con sus palabras, y borra la "
        "línea `#todo:` al terminar."
        for cap, texto in capitulos.por_resolver(libro)
    ]


#: The author's chapters go whole into every session through `tuku context`.
USER_CHAPTERS = ("El autor", "Capacidad y restricciones")
USER_CHAPTER_LIMIT = 1500


def _long_chapters(libro: str) -> list[str]:
    """One warning per user chapter over the limit, not counting its callout."""
    found = []
    for name in USER_CHAPTERS:
        chapter = capitulos.capitulo(libro, name)
        if chapter is None:
            continue
        size = len("\n".join(x for x in chapter.cuerpo if not x.startswith(">")).strip())
        if size > USER_CHAPTER_LIMIT:
            found.append(
                f"LIBRO-DE-ESTILO.md:{chapter.linea}: aviso: `## {name}` tiene {size} "
                f"caracteres y conviene que no pase de {USER_CHAPTER_LIMIT}: se lee en cada "
                "sesión. Propón dejar una línea por punto y pasar el detalle a notas."
            )
    return found


def revisar_stylebook(libro: str | None, del_template: str | None) -> Revision:
    """Lo que le falta al stylebook del vault: capítulos con `#todo:` y lo del template.

    Es un aviso, nunca un error: el libro es del autor y puede haber quitado un
    capítulo a propósito. Cada faltante sale con el texto del template, para que
    quien lo lea (el agente del vault) lo incorpore sin abrir otro archivo y deje
    intactos `El autor` y `Valores`, que son del vault.
    """
    from tuku.config import ValoresInvalidos, valores_del_libro

    if libro is None:
        return Revision("stylebook", "stylebook: sin template con el que comparar.", True)
    long = _long_chapters(libro)
    if del_template is None:
        if not long:
            return Revision("stylebook", "stylebook: sin template con el que comparar.", True)
        return Revision("stylebook", "\n".join(long), True, aviso=True)
    propios = {c.nombre for c in capitulos.separar(libro)}
    avisos = [*capitulos_por_resolver(libro), *long]
    for cap in capitulos.separar(del_template):
        if cap.nombre in propios:
            continue
        texto = "\n".join(cap.cuerpo).strip("\n")
        avisos.append(
            f"LIBRO-DE-ESTILO.md:{cap.linea}: aviso: al libro del vault le falta el capítulo "
            f"`## {cap.nombre}` del template. Agrégalo, adaptado a este vault si hace falta, "
            "con la línea `#todo: el usuario debe revisar este capítulo` justo bajo el título, "
            f"y conserva lo propio (`El autor`, `Valores`). Texto del template:\n"
            f"## {cap.nombre}\n{texto}"
        )
    try:
        # The weekly rhythm names the periods of each vault: it is not copied.
        missing = set(valores_del_libro(del_template)) - set(valores_del_libro(libro))
        faltan = sorted(missing - {"period_starts"})
    except ValoresInvalidos:
        faltan = []
    if faltan:
        claves = ", ".join(f"`{k}`" for k in faltan)
        avisos.append(
            f"LIBRO-DE-ESTILO.md: aviso: en `## Valores` faltan las claves {claves} del "
            "template. Cópialas con su valor, o déjalas: `tuku` usa su valor de fábrica."
        )
    if not avisos:
        return Revision("stylebook", "stylebook: al día con el template.", True)
    salida = "\n".join([*avisos, f"stylebook: {len(avisos)} aviso(s)."])
    return Revision("stylebook", salida, True, aviso=True)


def _check_stylebook(c: _Check) -> list[Revision]:
    fuente = fuente_de_referencia()
    template = archivo_opcional(fuente, "LIBRO-DE-ESTILO.md") if fuente else None
    return [revisar_stylebook(c.read("LIBRO-DE-ESTILO.md"), template)]


def _check_values(c: _Check) -> list[Revision]:
    return [revisar_valores(c.read("LIBRO-DE-ESTILO.md"), c.vault)]


def _check_files(c: _Check) -> list[Revision]:
    return [revisar_archivos(c.vault)]


def _check_frontmatter(c: _Check) -> list[Revision]:
    libro = c.read("LIBRO-DE-ESTILO.md")
    return [revisar_frontmatter(c.vault, tipos_validos=tipos_de_tuku(libro) if libro else [])]


def _check_dispatch(c: _Check) -> list[Revision]:
    if c.comandos is None:
        return []
    extra = {
        rel: contenido
        for rel in archivos_md(c.vault)
        if rel != "AGENTS.md"
        and Path(rel).name in {"AGENTS.md", "SKILL.md"}
        and (contenido := c.read(rel)) is not None
    }
    return [revisar_despacho(c.read("AGENTS.md"), c.comandos, extra_files=extra)]


def _check_link(c: _Check) -> list[Revision]:
    return [revisar_links(c.vault)]


def _check_logbook(c: _Check) -> list[Revision]:
    """`archive` and `entry` read the same file, so they run together."""
    from tuku import archive, layout
    from tuku.config import leer_config, semanas_de_archivo
    from tuku.lint import ERROR, clasificaciones_del_libro
    from tuku.lint import formatear as format_records
    from tuku.lint import lint as lint_records

    ahora = c.read("AHORA.md")
    if ahora is None:
        return [ausente("archive", "AHORA.md"), ausente("entry", "AHORA.md")]
    abiertos = [
        *leer_config(c.vault).vocabularios_abiertos(),
        *clasificaciones_del_libro(c.read("LIBRO-DE-ESTILO.md") or ""),
    ]
    entry_findings = lint_records(ahora, abiertos=abiertos)
    entry_ok = not any(h.grado == ERROR for h in entry_findings)
    errors = archive.lint_history(archive.read_history(c.vault))
    warnings = [
        *archive.lint_legacy(ahora, ciclo_user_md=c.read("reglas/ciclo.user.md") is not None),
        *(
            archive.lint_window(ahora, today=c.hoy, weeks=semanas_de_archivo(c.vault))
            if c.hoy is not None
            else []
        ),
        *layout.lint_layout(c.vault),
    ]
    if errors or warnings:
        archive_text = "\n".join(
            [
                *errors,
                *warnings,
                f"archive lint: {len(errors)} error(es), {len(warnings)} aviso(s).",
            ]
        )
    else:
        archive_text = "archive lint: sin hallazgos."
    return [
        Revision("archive", archive_text, not errors, aviso=not errors and bool(warnings)),
        Revision(
            "entry",
            format_records(entry_findings),
            entry_ok,
            aviso=entry_ok and bool(entry_findings),
        ),
    ]


def revisar_periodo(ahora: str | None, periodos: tuple[str, ...]) -> Revision:
    """Que el `period` del frontmatter de `AHORA.md`, si hay, esté en `periods` del libro."""
    from tuku import period

    actual = period.read(ahora) if ahora else None
    if actual is None:
        return Revision("period", "period: AHORA.md no declara un período.", True)
    if actual.lower() in {p.lower() for p in periodos}:
        return Revision("period", f"period: «{actual}».", True)
    if not periodos:
        problema = (
            "el libro no declara `periods` en `## Valores`. Decláralos con "
            "`tuku agents stylebook set-periods VALOR…`."
        )
    else:
        hay = ", ".join(f"«{p}»" for p in periodos)
        problema = (
            f"«{actual}» no está en `periods` de `## Valores` ({hay}). Cambia el período con "
            "una tarea de período o agrégalo con `tuku agents stylebook set-periods`."
        )
    texto = f"AHORA.md: aviso: `period: {actual}`: {problema}"
    return Revision("period", texto, True, aviso=True)


def _check_period(c: _Check) -> list[Revision]:
    from tuku.config import leer_preferencias

    return [revisar_periodo(c.read("AHORA.md"), leer_preferencias(c.vault).periods)]


def _check_learned(c: _Check) -> list[Revision]:
    """Que `tuku/agents/APRENDIDO.md` tenga `type` y cada inferencia su evidencia."""
    from tuku import learned_core

    found = learned_core.problems(c.read(learned_core.LEARNED_FILE))
    if found:
        return [Revision("learned", "\n".join(found), False)]
    return [Revision("learned", "learned: sin hallazgos.", True)]


def _check_todo(c: _Check) -> list[Revision]:
    if c.read("PENDIENTES.md") is None:
        return [ausente("todo", "PENDIENTES.md")]
    return [revisar_todo(c.vault, c.hoy)]


def _check_cadence(c: _Check) -> list[Revision]:
    """What `cadence.review` says of every living `CADENCIAS.md`."""
    from tuku import cadence
    from tuku.config import leer_preferencias

    periods = leer_preferencias(c.vault).periods
    errors: list[str] = []
    warnings: list[str] = []
    for path in cadence.files(c.vault):
        rel = path.relative_to(c.vault).as_posix()
        found = cadence.review(c.read(rel) or "", rel, periods)
        errors += found[0]
        warnings += found[1]
    text = "\n".join([*errors, *warnings]) or "cadence: sin hallazgos."
    return [Revision("cadence", text, not errors, aviso=not errors and bool(warnings))]


def _check_scope(c: _Check) -> list[Revision]:
    from tuku import scope

    findings = scope.lint(c.vault)
    questions = scope.keywords_repetidas(c.vault)
    counts = [
        *([f"scope: {len(findings)} error(es)."] if findings else []),
        *([f"scope: {len(questions)} pregunta(s)."] if questions else []),
    ]
    return [
        Revision(
            "scope",
            "\n".join([*findings, *questions, *counts]) or "scope: sin hallazgos.",
            not findings,
            aviso=not findings and bool(questions),
        )
    ]


def _check_note(c: _Check) -> list[Revision]:
    return [revisar_notas(c.vault, c.nota)]


#: Set while the doctor runs the vault's tests, so that a test calling it does not recurse.
IN_TESTS = "TUKU_IN_TESTS"


def _files_of(folder: Path) -> dict[str, bytes]:
    return {
        p.relative_to(folder).as_posix(): p.read_bytes()
        for p in folder.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"
    }


def revisar_src(vault: Path) -> Revision:
    """Compara `tuku/src/` con el original de la versión del vault.

    Lo modificado es un aviso: el código es del autor. Es error que falte el
    original, porque no hay con qué comparar, y que este archivo sea otro: un
    doctor modificado no puede dar el vault por sano.
    """
    from tuku.init import original_dir, package_version

    version = package_version(vault)
    if version is None:
        return Revision(
            "src",
            "tuku/pyproject.toml: error: falta o no dice la versión del código. Restáuralo "
            "desde el original.",
            False,
        )
    original = original_dir(version)
    if not (original / "tuku" / "src").is_dir():
        return Revision(
            "src",
            f"tuku/src: error: falta el original de la versión {version} en {original}. "
            "Descarga el paquete de esa versión y corre `uv run --project PAQUETE/tuku "
            "python -m tuku.install --original-only`.",
            False,
        )
    mine, theirs = _files_of(vault / "tuku" / "src"), _files_of(original / "tuku" / "src")
    changes = {
        **{name: "modificado respecto del" for name in mine if name in theirs},
        **{name: "agregado, no está en el" for name in mine if name not in theirs},
        **{name: "falta, está en el" for name in theirs if name not in mine},
    }
    lines = [
        f"tuku/src/{name}: aviso: {how} original de la versión {version}."
        for name, how in sorted(changes.items())
        if mine.get(name) != theirs.get(name)
    ]
    doctor = "tuku/doctor.py"
    if mine.get(doctor) != theirs.get(doctor):
        lines.append(
            f"tuku/src/{doctor}: error: el doctor no es el de la versión {version}. "
            f"Cópialo desde {original / 'tuku' / 'src' / doctor}."
        )
        return Revision("src", "\n".join(lines), False)
    if not lines:
        return Revision("src", f"src: igual al original de la versión {version}.", True)
    lines.append(f"src: {len(lines)} archivo(s) distintos del original.")
    return Revision("src", "\n".join(lines), True, aviso=True)


def revisar_tests(vault: Path) -> Revision:
    """Corre los tests de `tuku/tests/`: sin ellos en verde el vault no está sano."""
    product = vault.resolve() / "tuku"
    if os.environ.get(IN_TESTS):
        return Revision("tests", "tests: ya están corriendo.", True)
    if not any((product / "tests").glob("test_*.py")):
        return Revision(
            "tests",
            "tuku/tests: error: no hay tests que correr. Restáuralos desde el original.",
            False,
        )
    env = {k: v for k, v in os.environ.items() if k not in ("TUKU_VAULT", "TUKU_NOW")}
    env |= {IN_TESTS: "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(product / "src")}
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
        cwd=product,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if run.returncode == 0:
        return Revision("tests", "tests: en verde.", True)
    tail = "\n".join((run.stdout + run.stderr).strip().splitlines()[-20:])
    return Revision(
        "tests",
        f"tuku/tests: error: los tests no pasan. Arregla el código de tuku/src/.\n{tail}",
        False,
    )


def _carries_code(vault: Path) -> bool:
    return (vault / "tuku" / "src").is_dir()


def _check_src(c: _Check) -> list[Revision]:
    return [revisar_src(c.vault)] if _carries_code(c.vault) else []


def _is_original(vault: Path) -> bool:
    """Whether the code and the tests of the vault are those of its version, untouched."""
    from tuku.init import original_dir, package_version

    version = package_version(vault)
    if version is None:
        return False
    original = original_dir(version)
    return all(
        (original / "tuku" / part).is_dir()
        and _files_of(vault / "tuku" / part) == _files_of(original / "tuku" / part)
        for part in ("src", "tests")
    )


def _check_tests(c: _Check) -> list[Revision]:
    """Runs the tests if they were asked for, or if the code is not the delivered one."""
    if not _carries_code(c.vault):
        return []
    if c.tema != "tests" and _is_original(c.vault):
        return [
            Revision(
                "tests",
                "tests: no los corrí, el código es el original. Para correrlos: "
                "`tuku doctor tests`.",
                True,
            )
        ]
    return [revisar_tests(c.vault)]


#: Each check with the topics that select it, in the order they run. The topic is
#: the name of the revision it reports; `link`, `todo` and `scope` are the same
#: names `tuku fix` and `tuku regenerate` use.
_CHECKS: tuple[tuple[tuple[str, ...], Callable[[_Check], list[Revision]]], ...] = (
    (("src",), _check_src),
    (("tests",), _check_tests),
    (("values",), _check_values),
    (("stylebook",), _check_stylebook),
    (("files",), _check_files),
    (("frontmatter",), _check_frontmatter),
    (("dispatch",), _check_dispatch),
    (("link",), _check_link),
    (("archive", "entry"), _check_logbook),
    (("period",), _check_period),
    (("learned",), _check_learned),
    (("todo",), _check_todo),
    (("cadence",), _check_cadence),
    (("scope",), _check_scope),
    (("note",), _check_note),
)

#: Los temas de `tuku doctor TEMA`: el nombre de cada revisión, en el orden en que corren.
TEMAS = tuple(topic for topics, _ in _CHECKS for topic in topics)


def revisar_vault(
    vault: Path,
    *,
    comandos: frozenset[str] | None = None,
    tema: str | None = None,
    verbose: bool = False,
    nota: Path | None = None,
    hoy: date | None = None,
) -> Resultado:
    """Corre todos los lint sobre el vault y revisa lo que ninguno cubre.

    **Ninguna revisión que falle detiene al resto.** Un archivo que falta es
    justo lo que el doctor existe para encontrar, así que aquí nada se lee con
    `archivo_vault`: eso aborta el comando con el vault a medio revisar, y el
    autor se queda sin el resto del diagnóstico.

    Ante hallazgos remite al libro de estilo del vault, que es contra lo que se
    arregla. Nunca copia: verificar y corregir son operaciones distintas.

    `nota` es un archivo de nota suelto, solo para el tema `note`: no lee el vault.

    `hoy` es el día del reloj de `cli.main`: con él `archive` avisa de los días de
    `AHORA.md` anteriores a la ventana de archivado. El doctor nunca archiva.

    Con `tema` informa solo esa revisión (`TEMAS`); el arreglo de los hallazgos de
    `link` lo aplica `tuku fix TEMA`.

    Sin `verbose` el reporte trae solo los hallazgos y los avisos; ver `formatear`.
    """
    check = _Check(vault, comandos, nota, hoy, tema)
    revisiones = [
        r for topics, run in _CHECKS if tema is None or tema in topics for r in run(check)
    ]

    if tema is not None and not verbose and all(r.sano and not r.aviso for r in revisiones):
        return Resultado.hecho(f"doctor {tema}: sin hallazgos.")

    mensaje = formatear(revisiones, verbose=verbose)
    if all(r.sano for r in revisiones):
        return Resultado.hecho(mensaje)
    return Resultado.rechazo(mensaje, error=False)
