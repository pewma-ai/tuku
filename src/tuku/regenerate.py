"""tuku regenerate: regenera lo derivado del vault desde el canónico (principio 9).

Lo derivado no es fuente de verdad: se regenera, no se repara, y regenerarlo
desde el conjunto canónico devuelve lo mismo byte a byte. Por tema:

- `todo`: el bloque de los próximos días de `AHORA.md` y `ambitos/RESUMEN-AMBITOS.md`,
  desde `PENDIENTES.md` y el árbol de `ambitos/`.
- `scope`: la actividad de cada página de ámbito, desde `AHORA.md`, y su lista
  de hijos, desde las carpetas de `ambitos/`.
- Sin tema: los dos.

Validan el canónico antes de escribir: con `PENDIENTES.md` o `ambitos/` rotos
rechazan sin tocar nada. El libro de estilo es del autor y no se regenera.

Cada mutador termina en `rehacer`, que mira `DEPENDENCIAS` y rehace solo los
temas que dependen de lo que tocó.

**Las vistas de `PENDIENTES.md`.** `PENDIENTES.md` es fuente de verdad y nada más
lo es (`spec/pendientes.md`).
Todo lo que muestre un pendiente fuera de él es derivado, y se **regenera** en
vez de repararse: regenerar es una función pura de la tabla contra su salida, y
por eso correrlo dos veces da el mismo texto y sobre un vault cuadrado no
cambia ningún archivo.

Las dos vistas:

| Vista | Dónde | Qué contiene |
| --- | --- | --- |
| La ventana | Arriba de `AHORA.md` | Lo que vence en `window_days` días y lo atrasado |
| El ámbito | `ambitos/RESUMEN-AMBITOS.md` | Estado, foco y callout por ámbito |

**Un día de `AHORA.md` lleva solo sus registros.** Un pendiente con fecha no se
copia bajo su día: está en la ventana. Lo que un día traiga antes de su primer
registro sale al regenerar, y un día sin registros sale entero.

**El archivo por ámbito** es generado, no un reporte: los reportes llevan fecha
en el nombre y este no, porque siempre dice el estado de ahora. Tiene un callout
por cada ámbito que exista en `ambitos/`, tenga pendientes o no, y el que no
tiene queda solo con su título. Que el callout exista siempre es el punto: la
transclusión `![[RESUMEN-AMBITOS.md#^personal]]` de cada página de ámbito
nunca queda apuntando a un ancla que no existe, que es la falla silenciosa que
este rediseño persigue.

**Un pendiente sin ámbito no aparece en ninguna vista de ámbito.** No se le
inventa un callout «sin ámbito»: ese ancla no correspondería a ninguna página
que lo transcluya, y el archivo dejaría de ser el espejo del árbol. Sigue
entero en `PENDIENTES.md`, y en la ventana si vence pronto; aterrizarlo en
un ámbito es lo que lo hace aparecer acá.

**Qué lee y escribe:** lee `PENDIENTES.md` y el árbol `ambitos/`; escribe
`AHORA.md` y `ambitos/RESUMEN-AMBITOS.md`.
**A mano:** listar arriba de `AHORA.md` los pendientes de los próximos días, y
mantener el archivo de ámbitos con un callout por carpeta de `ambitos/`.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import yaml

from tuku import (
    archive,
    archivo,
    index,
    link,
    period,
    report_core,
    scope,
    scope_tree,
    todo_core,
)
from tuku.ahora import dias
from tuku.config import (
    FORMATO_FECHA,
    VENTANA_POR_DEFECTO,
    archivo_vault,
    escalera,
    fecha_corta,
    formato_fecha,
    ventana_de_dias,
)
from tuku.resultado import Resultado
from tuku.todo_core import SinTabla

#: Los temas que se regeneran por separado.
TEMAS = ("todo", "scope", "index")


def _rechazo_del_canonico(vault: Path) -> Resultado | None:
    try:
        texto = archivo.leer(archivo_vault(vault, "PENDIENTES.md"))
    except Exception as e:
        return Resultado.rechazo(
            f"PENDIENTES.md: error: no se pudo leer ({e}). "
            "Corrige el archivo antes de regenerar."
        )
    try:
        todo_core.filas(texto)
    except SinTabla:
        return Resultado.rechazo(
            "PENDIENTES.md: error: falta la tabla de pendientes. "
            "Agrega la tabla con sus columnas antes de regenerar."
        )
    except Exception as e:
        return Resultado.rechazo(
            f"PENDIENTES.md: error en la tabla ({e}). "
            "Corrige el formato de la tabla antes de regenerar."
        )
    try:
        scope_tree.leer(vault)
    except Exception as e:
        return Resultado.rechazo(
            f"ambitos: error al leer ámbitos ({e}). "
            "Corrige las carpetas de ámbito antes de regenerar."
        )
    return None


def regenerar(
    vault: Path,
    *,
    tema: str | None = None,
    hoy: date | None = None,
) -> Resultado:
    """Regenera lo derivado del `tema`, o todo si no hay tema.

    Solo escribe lo que cambió.

    `hoy` es el día del reloj de `cli.main`: con él se archiva primero lo que quedó
    fuera de la ventana de `AHORA.md`, y se rehace además el bloque de pendientes de
    los próximos días y nacen los días que lo piden.
    """
    cambiados: list[str] = []

    if tema == "index":
        cambiados = [p.relative_to(vault).as_posix() for p in index.regenerate(vault)]
        if not cambiados:
            return Resultado.hecho("regenerate: todo estaba al día.")
        return Resultado.hecho("\n".join(f"regenerado: {ruta}" for ruta in sorted(cambiados)))

    if (rechazo := _rechazo_del_canonico(vault)) is not None:
        return rechazo
    if hoy is not None:
        archive.archivar_en_vault(vault, hoy)
    derivados = _rehacer(vault, vistas=tema != "scope", paginas=tema != "todo", hoy=hoy)
    cambiados += [p.relative_to(vault).as_posix() for p in derivados]
    if tema != "todo":
        for p in (*scope.regenerar_hijos(vault), *scope.regenerar_parent(vault)):
            cambiados.append(p.relative_to(vault).as_posix())
    if tema is None:
        cambiados += [p.relative_to(vault).as_posix() for p in index.regenerate(vault)]

    if not cambiados:
        return Resultado.hecho("regenerate: todo estaba al día.")
    return Resultado.hecho("\n".join(f"regenerado: {ruta}" for ruta in sorted(set(cambiados))))


#: Qué tema derivado depende de qué canónico. Un nombre que termina en `/` es una
#: carpeta entera.
DEPENDENCIAS: dict[str, tuple[str, ...]] = {
    "todo": ("PENDIENTES.md", "AHORA.md", "ambitos/"),
    "scope": ("AHORA.md", f"{archive.LOGBOOK_DIR}/", "ambitos/"),
}


def temas_afectados(tocados: Iterable[str]) -> list[str]:
    """Los temas que dependen de alguno de los canónicos `tocados`, en el orden de la tabla."""
    lista = list(tocados)

    def depende(fuente: str) -> bool:
        return any(
            t == fuente or (fuente.endswith("/") and t.startswith(fuente)) for t in lista
        )

    return [tema for tema, fuentes in DEPENDENCIAS.items() if any(map(depende, fuentes))]


def rehacer(
    vault: Path,
    tocados: Iterable[str],
    *,
    salvo: Iterable[str] = (),
    hoy: date | None = None,
) -> list[Path]:
    """Lo que corre al final de cada mutador: rehace lo que depende de lo que tocó.

    `tocados` son rutas relativas al vault (`AHORA.md`, `ambitos/`). `salvo` deja
    fuera un tema: `todo` con `--no-regenerate`, para el lote que regenera al final.
    `hoy` activa el bloque de la ventana de `AHORA.md`; sin él ese bloque no se toca.
    """
    temas = set(temas_afectados(tocados)) - set(salvo)
    if not temas:
        return []
    derivados = _rehacer(vault, vistas="todo" in temas, paginas="scope" in temas, hoy=hoy)
    if hoy is not None and (vault / "PENDIENTES.md").is_file():
        archive.archivar_en_vault(vault, hoy)
    return derivados


#: Un registro de bitácora, con hora o sin ella. Lo que un día trae antes del
#: primero (un callout de una versión anterior) sale al regenerar.
_REGISTRO = re.compile(r"^- ")

ARCHIVO_AMBITOS = Path("ambitos") / "RESUMEN-AMBITOS.md"

_ENCABEZADO_AMBITOS = (
    "---\n"
    "type: Derived\n"
    'description: "Resumen por ámbito (estado, foco y pendientes), '
    'derivado de PENDIENTES.md y ambitos/."\n'
    'origin: "PENDIENTES.md"\n'
    'command: "tuku regenerate todo"\n'
    "---\n\n"
    "# Resumen de ámbitos\n\n"
    "> [!warning] Vista derivada\n"
    "> No modificar este archivo directamente. Los cambios se realizan en "
    "[PENDIENTES.md](../PENDIENTES.md) y en las páginas de ámbito, y se reflejan aquí "
    "mediante propagación automática.\n"
)


_VENTANA = re.compile(
    r"^> \[(?:!todo\][+-]? Pendientes de |!warning\][+-]? Pendientes atrasados"
    r"|!tip\][+-]? Pendientes de hoy)"
)


def en_la_ventana(
    fila: todo_core.Fila,
    hoy: date,
    ventana: int = VENTANA_POR_DEFECTO,
    escalera: tuple[str, ...] = todo_core.ESCALERA,
) -> bool:
    """Si la fila entra al bloque de pendientes de los próximos `ventana` días.

    Entran las filas sin fecha del primer escalón, las que vencen entre hoy y hoy
    más `ventana` días, y las atrasadas (`todo_core.atrasada`), que salen marcadas.
    """
    if todo_core.atrasada(fila, hoy, escalera):
        return True
    if (vence := fila.dia) is not None:
        return hoy <= vence <= hoy + timedelta(days=ventana)
    return todo_core.slug(fila.horizonte) == todo_core.slug(escalera[0])


def linea_de_la_ventana(
    fila: todo_core.Fila,
    hoy: date,
    rutas: Mapping[str, str] | None = None,
    escalera: tuple[str, ...] = todo_core.ESCALERA,
    formato: str = FORMATO_FECHA,
) -> str:
    """The row as a window line: `- *(<fecha|horizonte>)* [ambito](ruta): detalle`."""
    fecha = fila.dia
    vence = (
        f"{fecha_corta(fecha, formato)}{f' {fila.hora}' if fila.hora else ''}"
        if fecha is not None
        else fila.horizonte.strip()
    )
    cuando = f"*({vence})* " if vence else ""
    if not fila.ambito:
        ambito = ""
    elif rutas is not None and fila.ambito not in rutas:
        ambito = f"{fila.ambito}: "
    else:
        ambito = f"{link.enlace_ambito(fila.ambito, 'AHORA.md', rutas)}: "
    return f"- {cuando}{ambito}{fila.cuerpo}"


def region_de_la_ventana(
    filas: list[todo_core.Fila],
    hoy: date,
    ventana: int = VENTANA_POR_DEFECTO,
    rutas: Mapping[str, str] | None = None,
    escalera: tuple[str, ...] = todo_core.ESCALERA,
    formato: str = FORMATO_FECHA,
) -> list[str]:
    """Overdue (`[!warning]`), upcoming (`[!todo]`), and due-today (`[!tip]`) callouts."""
    atrasados = [
        linea_de_la_ventana(f, hoy, rutas, escalera, formato)
        for f in filas
        if todo_core.atrasada(f, hoy, escalera)
    ]
    due_today = [
        linea_de_la_ventana(f, hoy, rutas, escalera, formato)
        for f in filas
        if not todo_core.atrasada(f, hoy, escalera) and f.dia == hoy
    ]
    proximos = [
        linea_de_la_ventana(f, hoy, rutas, escalera, formato)
        for f in filas
        if not todo_core.atrasada(f, hoy, escalera)
        and f.dia != hoy
        and en_la_ventana(f, hoy, ventana, escalera)
    ]
    bloques: list[str] = []
    if due_today:
        bloques.extend(
            [
                "> [!tip] Pendientes de hoy: ¡A por ello!",
                "> <!-- Autogenerado desde PENDIENTES.md -->",
                *(f"> {x}" for x in due_today),
            ]
        )
    if atrasados:
        if bloques:
            bloques.append("")
        bloques.extend(
            [
                "> [!warning]- Pendientes atrasados",
                "> <!-- Autogenerado desde PENDIENTES.md -->",
                *(f"> {x}" for x in atrasados),
            ]
        )
    if proximos:
        if bloques:
            bloques.append("")
        bloques.extend(
            [
                f"> [!todo]- Pendientes de los próximos {ventana} días",
                "> <!-- Autogenerado desde PENDIENTES.md -->",
                *(f"> {x}" for x in proximos),
            ]
        )
    return bloques


def _fin_de_seccion(lineas: list[str], ini: int) -> int:
    """Índice donde termina la sección del día que empieza en `ini`."""
    return next(
        (
            i
            for i in range(ini + 1, len(lineas))
            if lineas[i].startswith("## ") or lineas[i].strip() == "---"
        ),
        len(lineas),
    )


_MODO = re.compile(r"^>\s*\[!(?:important|info)\][+-]?\s*Estoy en\b", re.IGNORECASE)
_PLAN = re.compile(r"^>\s*\[!abstract\][+-]?\s*Plan\s*$", re.IGNORECASE)
_REPORT_NAME = re.compile(
    r"^(?P<start>\d{4}-\d{2}-\d{2})(?:_\d{4}-\d{2}-\d{2})?[-_](?P<period>.+)\.md$"
)


def plan_stem(
    period_name: str | None, hoy: date | None, reportes: Mapping[str, str] | None
) -> str | None:
    """The stem in `reportes/periodos/` of the plan to show in `AHORA.md`, or `None`.

    `reportes` maps each file name in `reportes/periodos/` to its text. The plan is the
    latest report of `period_name` that starts on or before `hoy` (any date when `hoy` is
    `None`) and has
    a `## Plan` chapter, the one `tuku agents plan` writes. Reports named `AAAA-MM-DD-<período>`
    are read too.
    """
    if not period_name or not reportes:
        return None
    wanted = todo_core.slug(period_name)
    found: list[tuple[date, str]] = []
    for name, text in reportes.items():
        m = _REPORT_NAME.match(name)
        if m is None or m.group("period") != wanted:
            continue
        try:
            start = date.fromisoformat(m.group("start"))
        except ValueError:
            continue
        has_plan = any(x.rstrip() == "## Plan" for x in text.splitlines())
        if has_plan and (hoy is None or start <= hoy):
            found.append((start, name.removesuffix(".md")))
    if not found:
        return None
    return f"{report_core.PERIOD_DIR}/{max(found)[1]}"


def _plan_callout(stem: str | None) -> list[str]:
    """The folded callout that transcludes the `Plan` chapter of the period report."""
    if stem is None:
        return []
    return [
        "> [!abstract]- Plan",
        f"> <!-- Autogenerado desde {stem}.md -->",
        f"> ![[{stem}#Plan]]",
    ]


def vault_reportes(vault: Path) -> dict[str, str]:
    """The text of every report in `reportes/periodos/`, by file name."""
    carpeta = vault / report_core.PERIOD_DIR
    if not carpeta.is_dir():
        return {}
    return {f.name: archivo.leer(f) for f in sorted(carpeta.glob("*.md"))}


#: The key of `AHORA.md` that lists the prioritized scopes for the current period.
#: Legacy keys (`x-tuku-focus-scopes`, `x-tuku-focus`) are renamed automatically.
FOCUS_SCOPES = "x-tuku-priorities"
_LEGACY_FOCUS_KEYS = ("x-tuku-focus-scopes", "x-tuku-focus")


def renombrar_focus_legado(ahora: str) -> str:
    """Rename legacy focus-scope keys in `ahora` to `x-tuku-priorities:`.

    Handles `x-tuku-focus-scopes:` and `x-tuku-focus:` only when `x-tuku-priorities:` is
    absent; the value, list or block, stays as it is.
    """
    fm = _frontmatter(ahora)
    if fm is None:
        return ahora
    claves = {linea.split(":", 1)[0] for linea in fm[0] if ":" in linea}
    if FOCUS_SCOPES in claves:
        return ahora
    legacy = next((k for k in _LEGACY_FOCUS_KEYS if k in claves), None)
    if legacy is None:
        return ahora
    lineas = [
        FOCUS_SCOPES + linea[len(legacy) :]
        if linea.split(":", 1)[0] == legacy
        else linea
        for linea in fm[0]
    ]
    return "---\n" + "\n".join(lineas) + "\n---\n" + fm[1]


def _period_focus_scopes(ahora: str) -> list[str]:
    """Read optional `x-tuku-priorities` scope names from `AHORA.md` frontmatter."""
    fm = _frontmatter(ahora)
    if fm is None:
        return []
    try:
        parsed = yaml.safe_load("\n".join(fm[0]))
    except yaml.YAMLError:
        return []
    if not isinstance(parsed, dict):
        return []
    raw = parsed.get(FOCUS_SCOPES)
    if isinstance(raw, list):
        return [str(item).strip() for item in raw if item is not None and str(item).strip()]
    if isinstance(raw, str) and raw.strip():
        return [raw.strip()]
    return []


def with_focus_scope(ahora: str, nombre: str, present: bool) -> str:
    """`ahora` with `nombre` added to (or removed from) the `x-tuku-priorities` list.

    The list is rewritten as one inline line, `x-tuku-priorities: ["a", "b"]`, in the
    place the key had (or at the end of the frontmatter when it had none); an empty
    list drops the key. Legacy keys (`x-tuku-focus-scopes`, `x-tuku-focus`) are renamed
    first. Idempotent.
    """
    ahora = renombrar_focus_legado(ahora)
    fm = _frontmatter(ahora)
    if fm is None:
        return ahora
    lineas, resto = fm
    actuales = _period_focus_scopes(ahora)
    nuevos = [n for n in actuales if n != nombre]
    if present:
        nuevos = [*actuales, nombre] if nombre not in actuales else actuales
    if nuevos == actuales:
        return ahora
    linea = f"{FOCUS_SCOPES}: [{', '.join(f'"{n}"' for n in nuevos)}]" if nuevos else None
    salida: list[str] = []
    puesta = False
    i = 0
    while i < len(lineas):
        if lineas[i].split(":", 1)[0] == FOCUS_SCOPES:
            i += 1
            while i < len(lineas) and (lineas[i][:1] in (" ", "\t", "-")):
                i += 1
            if linea is not None:
                salida.append(linea)
            puesta = True
            continue
        salida.append(lineas[i])
        i += 1
    if not puesta and linea is not None:
        salida.append(linea)
    return "---\n" + "\n".join(salida) + "\n---\n" + resto


def _period_focus_lines(
    scopes: list[str],
    rutas: Mapping[str, str] | None,
    metadata: Mapping[str, ScopeMeta] | None,
) -> list[str]:
    """Build bullet lines for the period callout from `x-tuku-priorities`."""
    meta_map = metadata or {}
    lines: list[str] = []
    for name in scopes:
        if rutas and name in rutas:
            label = link.enlace_ambito(name, "AHORA.md", rutas)
            focus = meta_map.get(name, ScopeMeta()).focus
            lines.append(f"- {label}: {focus}" if focus else f"- {label}")
        else:
            lines.append(f"- {name}")
    return lines


def _con_el_modo(
    lineas: list[str],
    titulo: int,
    modo: str | None,
    focus_lines: list[str] | None = None,
    plan: str | None = None,
) -> list[str]:
    """`lineas` con el callout `Plan` y el de `Estoy en <modo>` al comienzo del preámbulo.

    El del plan va primero, plegado, y solo si hay un reporte con su capítulo `Plan`.
    """
    fin = _fin_de_seccion(lineas, titulo)
    pre = lineas[titulo + 1 : fin]
    k = next((k for k, x in enumerate(pre) if _PLAN.match(x)), None)
    if k is not None:
        j = k
        while j < len(pre) and pre[j].startswith(">"):
            j += 1
        del pre[k:j]
    if modo:
        if focus_lines:
            header = f"> [!important] Estoy en {modo}. Prioridades:"
            extras = [
                "> <!-- Autogenerado desde el foco de cada ámbito priorizado -->",
                *(f"> {line}" for line in focus_lines),
            ]
        else:
            header = f"> [!important] Estoy en {modo}"
            extras = []
        bloque = [header, *extras]
    else:
        bloque = []
    plan_bloque = _plan_callout(plan)
    if plan_bloque:
        bloque = [*plan_bloque, "", *bloque] if bloque else plan_bloque
    i = next((k for k, x in enumerate(pre) if _MODO.match(x)), None)
    if i is not None:
        j = i
        while j < len(pre) and pre[j].startswith(">"):
            j += 1
        pre[i:j] = ["", *bloque, ""]
    elif bloque:
        pre[0:0] = ["", *bloque, ""]
    limpio: list[str] = []
    for x in pre:
        if x.strip() or (limpio and limpio[-1].strip()):
            limpio.append(x)
    while limpio and not limpio[-1].strip():
        limpio.pop()
    lineas[titulo + 1 : fin] = ["", *limpio, ""] if limpio else [""]
    return lineas


def _con_la_ventana(lineas: list[str], titulo: int, bloque: list[str]) -> list[str]:
    """`lineas` con el bloque de la ventana en el preámbulo, bajo el título.

    Reemplaza el callout de pendientes que ya hubiera (el de la semana de un vault
    anterior también) o, si no hay, lo pone al comienzo. Cualquier otra línea del
    autor queda como estaba.
    """
    fin = _fin_de_seccion(lineas, titulo)
    pre = lineas[titulo + 1 : fin]
    primero: int | None = None
    k = 0
    while k < len(pre):
        if _VENTANA.match(pre[k]):
            if primero is None:
                primero = k
            j = k + 1
            while j < len(pre) and pre[j].startswith(">"):
                j += 1
            del pre[k:j]
        else:
            k += 1
    if bloque:
        pos = primero if primero is not None else 0
        pre[pos:pos] = ["", *bloque, ""]
    limpio: list[str] = []
    for x in pre:
        if x.strip() or (limpio and limpio[-1].strip()):
            limpio.append(x)
    while limpio and not limpio[-1].strip():
        limpio.pop()
    lineas[titulo + 1 : fin] = ["", *limpio, ""] if limpio else [""]
    return lineas


def vistas_en_ahora(
    ahora: str,
    pendientes: str,
    rutas: Mapping[str, str] | None = None,
    escalera: tuple[str, ...] = todo_core.ESCALERA,
    *,
    hoy: date | None = None,
    ventana: int = VENTANA_POR_DEFECTO,
    formato: str = FORMATO_FECHA,
    metadata: Mapping[str, ScopeMeta] | None = None,
    reportes: Mapping[str, str] | None = None,
) -> str:
    """`AHORA.md` con el bloque de la ventana regenerado y cada día solo con sus registros.

    Lo que vence en los próximos `ventana` días está en el bloque de arriba, y
    nada más: un pendiente con fecha no se copia bajo su día. Lo que un día traiga
    antes de su primer registro (el callout de pendientes de una versión anterior)
    sale, y un día sin registros sale entero, encabezado incluido. Un día cuyo
    encabezado no se puede fechar se deja intacto.

    Sin `hoy` el bloque de la ventana no se toca. Regenerar dos veces da lo mismo.
    """
    ahora = renombrar_focus_legado(ahora)
    todas = todo_core.filas(pendientes)
    lineas = ahora.splitlines()

    # De atrás hacia adelante: reemplazar una sección corre los índices de las
    # que vienen después, y los de `dias()` son sobre el texto original.
    for ini, _, dia in reversed(dias("\n".join(lineas) + "\n", hoy)):
        if dia is None:
            continue
        fin = _fin_de_seccion(lineas, ini)
        corte = next(
            (i for i in range(ini + 1, fin) if _REGISTRO.match(lineas[i])),
            fin,
        )
        resto = lineas[corte:fin]
        if resto:
            lineas[ini + 1 : fin] = resto
        else:
            del lineas[ini:fin]

    # Al final, porque los índices de `dias()` son sobre el texto anterior.
    titulo = next((i for i, x in enumerate(lineas) if x.strip() == "# Actividad diaria"), None)
    if titulo is not None and hoy is not None:
        bloque = region_de_la_ventana(todas, hoy, ventana, rutas, escalera, formato)
        lineas = _con_la_ventana(lineas, titulo, bloque)
    if titulo is not None:
        focus_lines = _period_focus_lines(_period_focus_scopes(ahora), rutas, metadata)
        modo = period.read(ahora)
        plan = plan_stem(modo, hoy, reportes)
        lineas = _con_el_modo(lineas, titulo, modo, focus_lines, plan)

    texto = "\n".join(lineas)
    return texto + "\n" if ahora.endswith("\n") and not texto.endswith("\n") else texto


def display_name(nombre: str, pagina_texto: str | None = None) -> str:
    """Nombre legible de un ámbito: el `# Título` de su página, o su nombre tal cual.

    Sin un título propio en la página, se muestra el nombre de la carpeta sin
    inventarle mayúsculas: `asdo-etap-eso-ai` y no `Asdo Etap Eso Ai`.
    """
    if pagina_texto:
        for linea in pagina_texto.splitlines():
            if linea.startswith("# "):
                tit = linea.removeprefix("# ").strip()
                tit = re.sub(r"^(?:Ambito|Ámbito):\s*", "", tit, flags=re.IGNORECASE).strip()
                if tit and tit != nombre:
                    return tit
    return nombre


def callout(
    ambito: str,
    cuerpos: list[str],
    *,
    display_name: str | None = None,
) -> str:
    """El callout de un ámbito, con su ancla de bloque `^<ambito>`.

    El ancla existe siempre, con o sin pendientes: una transclusión que apunta a
    un ancla ausente falla en silencio, y ese es justo el modo de falla que este
    archivo elimina. Un ámbito sin pendientes lleva solo el título.
    """
    disp = display_name or ambito
    lineas = [
        f"> [!todo] Pendientes en **{disp}** ^{ambito}",
        "> <!-- Autogenerado desde PENDIENTES.md -->",
    ]
    lineas += [f"> - {c}" for c in cuerpos]
    return "\n".join(lineas)


def _orden_en_el_ambito(fila: todo_core.Fila) -> tuple[int, str]:
    return (0, fila.vence) if fila.dia else (1, "")


def linea_del_ambito(fila: todo_core.Fila, formato: str = FORMATO_FECHA) -> str:
    """La fila, como línea del callout de su ámbito: `(<fecha|horizonte>) detalle`.

    La fecha va con el `date_format` del vault (o el horizonte si no tiene fecha) y el
    ámbito no va, porque el callout ya es el del ámbito. El detalle se escribió para
    `PENDIENTES.md` y el callout vive en `ambitos/`, así que sus links se rebasan.
    """
    cuerpo = link.rebasar(fila.cuerpo, "PENDIENTES.md", str(ARCHIVO_AMBITOS.as_posix()))
    fecha = fila.dia
    vence = fecha_corta(fecha, formato) if fecha else fila.vence.strip()
    if fecha and fila.hora:
        vence = f"{vence} {fila.hora}"
    cuando = vence or fila.horizonte.strip()
    return f"*({cuando})* {cuerpo}" if cuando else cuerpo


@dataclass(frozen=True)
class ScopeMeta:
    """Optional summary metadata read from a scope page's frontmatter."""

    status: str = ""
    focus: str = ""
    rule: str = ""


def _scalar_value(data: Mapping[str, object], key: str) -> str:
    """Extract a single-line string value from parsed frontmatter, or empty string."""
    val = data.get(key)
    if val is None:
        return ""
    if isinstance(val, list):
        items = [str(item).strip() for item in val if item is not None and str(item).strip()]
        return ", ".join(items)
    return " ".join(str(val).split())


def scope_meta(page_text: str | None) -> ScopeMeta:
    """Read optional `x-tuku-status`, `x-tuku-focus`, and `x-tuku-rule` from frontmatter."""
    if not page_text:
        return ScopeMeta()
    fm = _frontmatter(page_text)
    if fm is None:
        return ScopeMeta()
    try:
        parsed = yaml.safe_load("\n".join(fm[0]))
    except yaml.YAMLError:
        return ScopeMeta()
    if not isinstance(parsed, dict):
        return ScopeMeta()
    return ScopeMeta(
        status=_scalar_value(parsed, "x-tuku-status"),
        focus=_scalar_value(parsed, "x-tuku-focus"),
        rule=_scalar_value(parsed, "x-tuku-rule"),
    )


def vault_scope_meta(vault: Path) -> dict[str, ScopeMeta]:
    """Read `ScopeMeta` for every scope page in `vault`."""
    meta: dict[str, ScopeMeta] = {}
    for a in scope_tree.leer(vault):
        pag = a.directorio / f"{a.directorio.name}.md"
        meta[a.nombre] = scope_meta(archivo.leer(pag) if pag.is_file() else None)
    return meta


def _meta_blocks(meta: ScopeMeta) -> list[str]:
    """Summary blocks rendered under `## <scope>` and outside the todo callout."""
    blocks: list[str] = []
    bullets: list[str] = []
    if meta.status:
        bullets.append(f"- **Estado:** {meta.status}")
    if meta.rule:
        bullets.append(f"- **Regla:** {meta.rule}")
    if bullets:
        blocks.append("\n".join(bullets))
    if meta.focus:
        blocks.append(
            f"> [!important] Foco: {meta.focus}\n"
            "> <!-- Autogenerado desde el frontmatter del ámbito -->"
        )
    return blocks


def documento_ambitos(
    pendientes: str,
    ambitos: list[str],
    display_names: dict[str, str] | None = None,
    formato: str = FORMATO_FECHA,
    metadata: Mapping[str, ScopeMeta] | None = None,
) -> str:
    """`ambitos/RESUMEN-AMBITOS.md` entero: una sección por ámbito, en orden.

    Cada ámbito lleva su encabezado `## <nombre>`, opcionalmente estado y foco
    fuera del callout, y el callout `> [!todo]` con ancla `^<slug>`. Dentro de
    cada callout van primero los pendientes con fecha, de la más próxima a la
    más lejana, y después los demás en el orden de la tabla.
    """
    nombres_display = display_names or {}
    meta_por_ambito = metadata or {}
    por_ambito: dict[str, list[todo_core.Fila]] = {nombre: [] for nombre in ambitos}
    for fila in todo_core.filas(pendientes):
        if fila.ambito in por_ambito:
            por_ambito[fila.ambito].append(fila)
    bloques: list[str] = []
    for nombre, filas_ in por_ambito.items():
        disp = nombres_display.get(nombre) or nombre
        bloque_callout = callout(
            nombre,
            [linea_del_ambito(f, formato) for f in sorted(filas_, key=_orden_en_el_ambito)],
            display_name=disp,
        )
        partes = [f"## {disp}"]
        partes.extend(_meta_blocks(meta_por_ambito.get(nombre, ScopeMeta())))
        partes.append(bloque_callout)
        bloques.append("\n\n".join(partes))
    if not bloques:
        return _ENCABEZADO_AMBITOS
    return _ENCABEZADO_AMBITOS + "\n" + "\n\n".join(bloques) + "\n"


def documento_del_vault(vault: Path, pendientes: str) -> str:
    """El `ambitos/RESUMEN-AMBITOS.md` que corresponde al árbol y a la tabla."""
    ambitos_objs = scope_tree.leer(vault)
    raiz = vault / "ambitos"
    paginas: dict[Path, str | None] = {}

    def pagina_texto(directorio: Path) -> str | None:
        if directorio not in paginas:
            pag = directorio / f"{directorio.name}.md"
            paginas[directorio] = archivo.leer(pag) if pag.is_file() else None
        return paginas[directorio]

    def titulo(directorio: Path) -> str:
        return display_name(directorio.name, pagina_texto(directorio))

    def camino(directorio: Path) -> str:
        partes = directorio.relative_to(raiz).parts
        return " / ".join(titulo(raiz.joinpath(*partes[: i + 1])) for i in range(len(partes)))

    # Un ámbito anidado lleva en el título el camino hasta él: `Faena / Faena Ai`.
    disp_map = {a.nombre: camino(a.directorio) for a in ambitos_objs}
    meta_map = {a.nombre: scope_meta(pagina_texto(a.directorio)) for a in ambitos_objs}
    documento = documento_ambitos(
        pendientes,
        [a.nombre for a in ambitos_objs],
        display_names=disp_map,
        formato=formato_fecha(vault),
        metadata=meta_map,
    )
    previo = vault / ARCHIVO_AMBITOS
    return conservar_claves(documento, archivo.leer(previo) if previo.is_file() else None)


def _frontmatter(texto: str) -> tuple[list[str], str] | None:
    """The frontmatter lines of `texto` and the rest, or `None` if it has none."""
    if not texto.startswith("---\n"):
        return None
    fin = texto.find("\n---\n", 3)
    if fin == -1:
        return None
    return texto[4:fin].splitlines(), texto[fin + 5 :]


def conservar_claves(generado: str, previo: str | None) -> str:
    """`generado` with the frontmatter keys of `previo` that it does not write.

    A derived file belongs to `tuku`, but its frontmatter may carry keys the vault
    added (`description`, for OKF). They stay, in their place; the keys `tuku`
    writes take its value.
    """
    nuevo = _frontmatter(generado)
    viejo = _frontmatter(previo) if previo is not None else None
    if nuevo is None or viejo is None:
        return generado
    propias = {linea.split(":", 1)[0]: linea for linea in nuevo[0] if ":" in linea}
    lineas = [propias.pop(linea.split(":", 1)[0], linea) for linea in viejo[0]]
    lineas += list(propias.values())
    return "---\n" + "\n".join(lineas) + "\n---\n" + nuevo[1]


def _rehacer(
    vault: Path, *, vistas: bool, paginas: bool, hoy: date | None = None
) -> list[Path]:
    """Rehace las vistas de `PENDIENTES.md` y la actividad de las páginas de ámbito.

    Escribe solo lo que difiere: sobre un vault ya cuadrado no toca ningún archivo,
    y la lista de cambiados vuelve vacía. Sin `PENDIENTES.md` no hay vistas.
    """
    cambiados: list[Path] = []
    vistas = vistas and archivo_vault(vault, "PENDIENTES.md").is_file()
    rutas = scope_tree.rutas(vault) if (vistas or paginas) else {}

    if vistas:
        pendientes = archivo.leer(archivo_vault(vault, "PENDIENTES.md"))
        ruta_ahora = archivo_vault(vault, "AHORA.md")
        texto = vistas_en_ahora(
            archivo.leer(ruta_ahora),
            pendientes,
            rutas,
            escalera(vault),
            hoy=hoy,
            ventana=ventana_de_dias(vault),
            formato=formato_fecha(vault),
            metadata=vault_scope_meta(vault),
            reportes=vault_reportes(vault),
        )
        if texto != archivo.leer(ruta_ahora):
            archivo.escribir(ruta_ahora, texto, conservar_fecha=True)
            cambiados.append(ruta_ahora)

    if paginas:
        for pag_mod in scope.update_pages(vault, rutas, hoy):
            if pag_mod not in cambiados:
                cambiados.append(pag_mod)

    if vistas:
        ruta_ambitos = vault / ARCHIVO_AMBITOS
        documento = documento_del_vault(vault, pendientes)
        previo = archivo.leer(ruta_ambitos) if ruta_ambitos.is_file() else None
        if documento != previo:
            ruta_ambitos.parent.mkdir(parents=True, exist_ok=True)
            archivo.escribir(ruta_ambitos, documento, conservar_fecha=True)
            cambiados.append(ruta_ambitos)

    return cambiados
