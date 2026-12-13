"""tuku doctor: ¿está sano el vault? Corre todos los lint y revisa las tablas.

Es la única entrada de revisión: cada tema (`TEMAS`) es el nombre de una revisión,
y sin tema corre todas. Junta los lint de cada archivo y agrega lo que ninguno
cubre: que las tablas de contrato existan y estén bien formadas. Es el comando de
quien vuelve al vault después de un mes y no se acuerda de qué revisar.

Los `type` de TUKU, en el capítulo «Formato OKF» del libro de estilo, son
contrato con OKF: una fila que falta es error, porque algún archivo del vault va a
quedar sin `type` que ponerle. Los vocabularios del autor, en `reglas/`, son
distintos: una fila que no está no es error, es vocabulario por formalizar.

Cuando algo falla, el reporte termina diciendo dónde está el template original.
Un `uv tool install` deja una copia intacta en `~/.tuku/`, y contra ella se repara
un vault roto sin adivinar cómo era. El doctor nunca copia nada: verificar y
corregir son operaciones distintas (`spec/cli.md`), y el conjunto canónico no se
sobreescribe sin que el autor lo apruebe (principio 3).

**Qué lee y escribe:** lee todo lo anterior. **No escribe.**
**A mano:** revisar cada archivo contra su spec y que el libro tenga su tabla de tipos.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from tuku import archivo, capitulos
from tuku.resultado import Resultado

#: Los campos de `config.tuku.md` sin los cuales los comandos no pueden operar.
CAMPOS_REQUERIDOS = ("TZ", "tuku_template", "tuku_version")

#: Los `type` sin los cuales un vault no se puede describir entero.
#: El capítulo del libro de estilo que declara los `type` de TUKU.
TIPOS_DE_TUKU = "Formato OKF"

TIPOS_REQUERIDOS = ("Logbook", "Todo", "Scope", "Note", "Cadence", "Config", "Style Guide")

_FILA = re.compile(r"^\|\s*`([^`]+)`\s*\|")

#: Lo que en un documento del vault se lee como una invocación: algo entre
#: backticks que empieza por `tuku`. Se mira el archivo entero y no solo la
#: tabla, porque la prosa que rodea la tabla también nombra comandos.
_INVOCACION = re.compile(r"(?:`|^)tuku ([a-z]+(?: [a-z]+)?)(?=[` ]|$)", re.MULTILINE)

#: El `type` del frontmatter. Solo se mira el bloque de arriba del archivo.
_TYPE = re.compile(r"^type:\s*(.+?)\s*$", re.MULTILINE)

#: Los archivos sin los cuales el vault no opera. `reglas/` es opcional: un vault
#: sin ella opera con los valores por defecto, y las revisiones de `reglas/` no corren.
ARCHIVOS_REQUERIDOS = (
    "AHORA.md",
    "PENDIENTES.md",
    "LIBRO-DE-ESTILO.md",
    "AGENTS.md",
)

#: Sin `type` a propósito: reglas de operación (`AGENTS.md`, `SKILL.md`) y los
#: archivos reservados de OKF 0.3 (`index.md`, `log.md`), que nunca son conceptos.
SIN_FRONTMATTER = ("AGENTS.md", "SKILL.md", "index.md", "log.md")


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
    """Los `type` que declara la tabla de `reglas/types.user.md`, en orden.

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
    """Los `type` de TUKU: la tabla del capítulo «Formato OKF» del libro de estilo."""
    cap = capitulos.capitulo(libro, TIPOS_DE_TUKU)
    return tipos_declarados("\n".join(cap.cuerpo)) if cap else []


def revisar_tipos(libro: str | None, types_md: str | None) -> Revision:
    """Verifica los tipos de TUKU (en el libro) y los que el autor agrega."""
    if libro is None:
        return ausente("types", "LIBRO-DE-ESTILO.md")
    if types_md is None:
        return Revision(
            "types",
            "reglas/types.user.md: error: falta el archivo. "
            "Es donde el autor agrega sus `type` a los de TUKU, y el libro lo transcluye.",
            False,
        )

    de_tuku = tipos_de_tuku(libro)
    faltan = [t for t in TIPOS_REQUERIDOS if t not in de_tuku]
    if faltan:
        lista = ", ".join(f"`{t}`" for t in faltan)
        return Revision(
            "types",
            f"LIBRO-DE-ESTILO.md: error: faltan tipos en el capítulo «{TIPOS_DE_TUKU}»: "
            f"{lista}. Sin ellos hay archivos del vault que no se pueden describir. "
            "Corre `tuku regenerate libro` si el libro es viejo.",
            False,
        )

    propios = tipos_declarados(types_md)
    repetidos = [t for t in propios if t in de_tuku]
    if repetidos:
        lista = ", ".join(f"`{t}`" for t in repetidos)
        return Revision(
            "types",
            f"reglas/types.user.md: error: repite tipos de TUKU: {lista}. "
            "Ahí van solo los que el autor agrega.",
            False,
        )

    return Revision("types", f"types: {len(de_tuku)} de TUKU y {len(propios)} propios.", True)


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
    de su TEMA. `scope` solo también: nombra la familia de `tuku scope create`,
    `move` y los demás.
    """
    sustantivos = {c.split()[0] for c in comandos}
    return [
        c
        for c in nombrados
        if c not in comandos and c.split()[0] not in comandos and c not in sustantivos
    ]


def revisar_despacho(agents_md: str | None, comandos: frozenset[str]) -> Revision:
    """Verifica que la tabla de despacho no nombre comandos que no existen.

    Es la revisión más barata del epic 003 y la que más sostiene: el `AGENTS.md`
    es lo único que hace que un agente cualquiera opere el vault igual, y si
    nombra un comando que no existe, ningún agente lo arregla. Un modelo que
    encuentra `tuku entry create` en la tabla lo va a correr, va a recibir un
    error de uso, y va a improvisar: casi siempre editando el archivo a mano,
    que es lo único que el vault prohíbe.

    Al revés no se afirma nada. Que el CLI tenga comandos que la tabla no nombra
    es lo normal: la tabla enruta lo que el autor dice, no documenta la
    superficie (`spec/despacho.md`).
    """
    if agents_md is None:
        return Revision(
            "dispatch",
            "AGENTS.md: error: falta el archivo. Es lo que le dice a un agente a "
            "dónde va cada cosa; sin él, cada arnés opera el vault a su manera.",
            False,
        )

    nombrados = comandos_de_despacho(agents_md)
    if not nombrados:
        return Revision(
            "dispatch",
            "AGENTS.md: error: no nombra ningún comando. La tabla de despacho es "
            "lo que traduce lo que el autor dice a una invocación de `tuku`.",
            False,
        )

    faltan = inexistentes(nombrados, comandos)
    if faltan:
        lista = ", ".join(f"`tuku {c}`" for c in faltan)
        return Revision(
            "dispatch",
            f"AGENTS.md: error: nombra comandos que no existen: {lista}. "
            f"Corrige la tabla, o agrega el comando al CLI si es el que falta.",
            False,
        )

    return Revision("dispatch", f"dispatch: {len(nombrados)} comandos, todos existen.", True)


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
    return m.group(1) if m else None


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


def revisar_frontmatter(vault: Path, *, tipos_validos: list[str]) -> Revision:
    """Revisa que cada archivo del vault declare un `type` que la tabla conozca.

    Recorre el vault entero, no solo `reglas/`. No exige un `type` concreto por
    carpeta: `reglas/plantilla/AHORA.md` es un `Logbook` aunque viva en
    `reglas/`, porque es el molde de uno. Lo que se exige es que el `type`
    exista y esté en la tabla, que es lo que hace legible el archivo para
    cualquier cosa que hable OKF.

    Los `AGENTS.md` y los `SKILL.md` quedan fuera: son reglas de operación, no conocimiento.
    """
    problemas: list[str] = []
    revisados = 0

    for ruta in archivos_md(vault):
        md = vault / ruta
        if md.name in SIN_FRONTMATTER:
            continue
        revisados += 1
        tipo = tipo_declarado(archivo.leer(md))
        if tipo is None:
            problemas.append(
                f"{ruta}: error: no declara `type` en su frontmatter. "
                "Agrégalo con uno de los del libro de estilo o de `reglas/types.user.md`."
            )
        elif tipos_validos and tipo not in tipos_validos:
            problemas.append(
                f"{ruta}: error: `type: {tipo}` no está en el libro de estilo ni en "
                "`reglas/types.user.md`. Usa uno de sus tablas, o agrégalo a ese archivo."
            )

    if problemas:
        return Revision("frontmatter", "\n".join(problemas), False)
    return Revision("frontmatter", f"frontmatter: {revisados} archivos con `type`.", True)


def revisar_config(config_md: str | None) -> Revision:
    """Verifica que la tabla de `reglas/config.tuku.md` tenga sus campos."""
    if config_md is None:
        return Revision(
            "config",
            "reglas/config.tuku.md: error: falta el archivo. "
            "Es donde los comandos leen la zona horaria y las ventanas de `AHORA.md`.",
            False,
        )

    from tuku.config import parsear_config_md, ventana_valida, zona_valida

    campos = parsear_config_md(config_md)
    faltan = [c for c in CAMPOS_REQUERIDOS if not campos.get(c)]
    if faltan:
        lista = ", ".join(f"`{c}`" for c in faltan)
        return Revision(
            "config",
            f"reglas/config.tuku.md: error: faltan campos en la tabla: {lista}. "
            "Sin ellos los comandos adivinan, y adivinar la `TZ` vence pendientes.",
            False,
        )

    if not zona_valida(campos["TZ"]):
        return Revision(
            "config",
            f"reglas/config.tuku.md: error: la `TZ` «{campos['TZ']}» no es una zona horaria "
            "que este sistema conozca (por ejemplo `America/Santiago`). Hasta que se "
            "corrija, los comandos usan la zona del sistema.",
            False,
        )

    ventana = campos.get("window_days", "").strip("`").strip()
    if "window_days" in campos and not ventana_valida(ventana):
        return Revision(
            "config",
            f"reglas/config.tuku.md: error: `window_days` «{ventana}» no es un entero "
            "positivo. Escribe los días que mira `AHORA.md` hacia adelante (por ejemplo `7`).",
            False,
        )

    semanas = campos.get("archive_weeks", "").strip("`").strip()
    if "archive_weeks" in campos and not ventana_valida(semanas):
        return Revision(
            "config",
            f"reglas/config.tuku.md: error: `archive_weeks` «{semanas}» no es un entero "
            "positivo. Escribe las semanas completas que conserva `AHORA.md`, por ejemplo `2`.",
            False,
        )

    return Revision("config", f"config: {len(campos)} campos declarados.", True)


def revisar_version(config_md: str | None, version_home: str | None) -> Revision:
    """Compara la versión con la que se sembró el vault con la de `~/.tuku`.

    Es un aviso y no un error: quedar atrás del `tuku` instalado es lo normal
    tras cada actualización, y no hay un comando que "ponga al día" (verificar y
    corregir son operaciones distintas). Nunca consulta la red.
    """
    from tuku.config import parsear_config_md

    if config_md is None:
        return Revision("version", "version: sin config.tuku.md, nada que comparar.", True)
    if version_home is None:
        return Revision("version", "version: `~/.tuku` sin sello, nada con qué comparar.", True)
    del_vault = parsear_config_md(config_md).get("tuku_version")
    if not del_vault:
        return Revision("version", "version: el vault no declara `tuku_version`.", True)
    if del_vault == version_home:
        return Revision("version", f"version: al día con `~/.tuku` ({version_home}).", True)
    return Revision(
        "version",
        f"version: aviso: el vault se sembró con TUKU {del_vault} y `~/.tuku` trae "
        f"{version_home}. Compara `reglas/` y el libro de estilo con "
        "`~/.tuku/template/` y lleva a mano lo que quieras.",
        True,
        aviso=True,
    )


def archivos_md(vault: Path) -> list[str]:
    """Los `.md` del vault, relativos a él y con `/`.

    Sin lo oculto (`.`) ni lo que empieza con `_`, que no es del vault: son notas
    de quien desarrolla, y la salida del doctor la lee un agente del vault.
    """
    return sorted(
        p.relative_to(vault).as_posix()
        for p in vault.rglob("*.md")
        if not any(parte.startswith((".", "_")) for parte in p.relative_to(vault).parts)
    )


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
            f"{rel}:{w.linea}: error: {w.original} es un wikilink y TUKU escribe links "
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
    """El template original con el que comparar un vault roto, si está.

    Es el mismo árbol del que salió el vault: `~/.tuku/` tras un `uv tool
    install`, el checkout en desarrollo. `None` si no se encuentra ninguno, que
    es el caso de un vault movido a una máquina sin TUKU instalado.
    """
    from tuku.init import TukuHomeInvalido, resolver_home

    try:
        candidato = resolver_home() / "template" / variante
    except TukuHomeInvalido:
        return None
    return candidato if candidato.is_dir() else None


def archivo_opcional(vault: Path, relativo: str) -> str | None:
    """El contenido de un archivo del vault, o `None` si no está."""
    p = vault / relativo
    return archivo.leer(p) if p.is_file() else None


def formatear(
    revisiones: list[Revision],
    *,
    fuente: Path | None = None,
    verbose: bool = False,
    con_template: bool = True,
) -> str:
    """El reporte, para persona y para agente.

    Sin `verbose` muestra solo lo que hay que leer: las revisiones con
    hallazgos y las que traen un aviso. Con `verbose`, todas. El cierre
    (`doctor: ...`) sale siempre.

    `fuente` es el template original. Solo aparece cuando algo falla: es ahí
    donde sirve, y en un vault sano sería ruido. Sin `con_template` (un vault sin
    `reglas/`), lo que manda es el libro del vault, y el cierre lo dice.
    """
    rotas = [r for r in revisiones if not r.sano]
    mostradas = revisiones if verbose else [r for r in revisiones if not r.sano or r.aviso]
    cuerpo = "\n".join(r.salida for r in mostradas)
    if not rotas:
        cierre = "doctor: el vault está sano."
        return f"{cuerpo}\n{cierre}" if cuerpo else cierre

    nombres = ", ".join(r.nombre for r in rotas)
    lineas = [cuerpo, f"doctor: {len(rotas)} revisión(es) con hallazgos: {nombres}."]
    if not con_template:
        lineas.append(
            "Arregla cada hallazgo como dice, con el libro de estilo del vault "
            "(`LIBRO-DE-ESTILO.md`); el doctor no toca nada."
        )
    elif fuente is not None:
        lineas.append(
            f"El template original está en {fuente}. Compara contra él el archivo "
            f"que falle y copia a mano lo que le falte; el doctor no toca nada."
        )
    else:
        lineas.append(
            "No hay template original con el que comparar: ni `~/.tuku`, ni "
            "`TUKU_HOME`, ni un checkout. Reinstala TUKU para recuperarlo."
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
    """`note`: cada nota cierra con `## Ver además` y dice para qué conecta cada link."""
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

    def read(self, relative: str) -> str | None:
        return archivo_opcional(self.vault, relative)


def _con_reglas(c: _Check) -> bool:
    """Whether the vault has `reglas/`: without it, the checks of `reglas/` do not run."""
    return (c.vault / "reglas").is_dir()


def _check_config(c: _Check) -> list[Revision]:
    if not _con_reglas(c):
        return []
    return [revisar_config(c.read("reglas/config.tuku.md"))]


def _check_version(c: _Check) -> list[Revision]:
    from tuku.init import TukuHomeInvalido, resolver_home, version_del_home
    from tuku.regenerate import prosa_de_tuku

    if not _con_reglas(c):
        return []
    try:
        version_home = version_del_home(resolver_home())
        desviados = [r for r, texto in prosa_de_tuku(c.vault).items() if c.read(r) != texto]
    except TukuHomeInvalido:
        version_home, desviados = None, []
    revisiones = [revisar_version(c.read("reglas/config.tuku.md"), version_home)]
    if desviados:
        lista = ", ".join(desviados)
        revisiones.append(
            Revision(
                "version",
                f"version: aviso: la prosa de TUKU del vault difiere de la del template "
                f"instalado: {lista}. `tuku regenerate libro` la reemplaza; si editaste "
                "alguno a mano, lleva ese cambio a `reglas/` antes.",
                True,
                aviso=True,
            )
        )
    return revisiones


def _check_types(c: _Check) -> list[Revision]:
    if not _con_reglas(c):
        return []
    return [revisar_tipos(c.read("LIBRO-DE-ESTILO.md"), c.read("reglas/types.user.md"))]


def _check_files(c: _Check) -> list[Revision]:
    return [revisar_archivos(c.vault)]


def _check_frontmatter(c: _Check) -> list[Revision]:
    libro = c.read("LIBRO-DE-ESTILO.md")
    types_md = c.read("reglas/types.user.md")
    valid = [
        *(tipos_de_tuku(libro) if libro else []),
        *(tipos_declarados(types_md) if types_md else []),
    ]
    return [revisar_frontmatter(c.vault, tipos_validos=valid)]


def _check_dispatch(c: _Check) -> list[Revision]:
    if c.comandos is None:
        return []
    agents = c.read("AGENTS.md")
    skill = c.read("reglas/skills/asistente/SKILL.md")
    # The dispatch table lives in the skill the AGENTS.md points to.
    text = None if agents is None else f"{agents}\n{skill or ''}"
    return [revisar_despacho(text, c.comandos)]


def _check_link(c: _Check) -> list[Revision]:
    return [revisar_links(c.vault)]


def _check_logbook(c: _Check) -> list[Revision]:
    """`archive` and `entry` read the same file, so they run together."""
    from tuku import archive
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


def _check_todo(c: _Check) -> list[Revision]:
    if c.read("PENDIENTES.md") is None:
        return [ausente("todo", "PENDIENTES.md")]
    return [revisar_todo(c.vault, c.hoy)]


def _check_style(c: _Check) -> list[Revision]:
    from tuku import style
    from tuku.lint import ERROR

    libro = c.read("LIBRO-DE-ESTILO.md")
    if libro is None:
        return [ausente("style", "LIBRO-DE-ESTILO.md")]
    if not _con_reglas(c):
        return []
    textos = {
        ruta: c.read(ruta) for ruta in (*style.ARCHIVOS, *capitulos.transclusiones(libro))
    }
    findings = style.lint(textos)
    ok = not any(h.grado == ERROR for h in findings)
    return [Revision("style", style.formatear(findings), ok, aviso=ok and bool(findings))]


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


#: Each check with the topics that select it, in the order they run. The topic is
#: the name of the revision it reports; `link`, `todo` and `scope` are the same
#: names `tuku fix` and `tuku regenerate` use.
_CHECKS: tuple[tuple[tuple[str, ...], Callable[[_Check], list[Revision]]], ...] = (
    (("config",), _check_config),
    (("version",), _check_version),
    (("types",), _check_types),
    (("files",), _check_files),
    (("frontmatter",), _check_frontmatter),
    (("dispatch",), _check_dispatch),
    (("link",), _check_link),
    (("archive", "entry"), _check_logbook),
    (("todo",), _check_todo),
    (("style",), _check_style),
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

    Ante hallazgos nombra el template original que `resolver_home` encuentra,
    para reparar comparando. Nunca copia: verificar y corregir son operaciones
    distintas.

    `nota` es un archivo de nota suelto, solo para el tema `note`: no lee el vault.

    `hoy` es el día del reloj de `cli.main`: con él `archive` avisa de los días de
    `AHORA.md` anteriores a la ventana de archivado. El doctor nunca archiva.

    Con `tema` informa solo esa revisión (`TEMAS`); el arreglo de los hallazgos de
    `link` y `todo` lo aplica `tuku fix TEMA`.

    Sin `verbose` el reporte trae solo los hallazgos y los avisos; ver `formatear`.
    """
    check = _Check(vault, comandos, nota, hoy)
    revisiones = [
        r for topics, run in _CHECKS if tema is None or tema in topics for r in run(check)
    ]

    if tema is not None and not verbose and all(r.sano and not r.aviso for r in revisiones):
        return Resultado.hecho(f"doctor {tema}: sin hallazgos.")

    # A vault without `reglas/` is not repaired against the template: its book rules.
    con_template = _con_reglas(check)
    mensaje = formatear(
        revisiones,
        fuente=fuente_de_referencia() if con_template else None,
        verbose=verbose,
        con_template=con_template,
    )
    if all(r.sano for r in revisiones):
        return Resultado.hecho(mensaje)
    return Resultado.rechazo(mensaje, error=False)
