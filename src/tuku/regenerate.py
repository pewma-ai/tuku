"""tuku regenerate: regenera lo derivado del vault desde el canónico (principio 9).

Lo derivado no es fuente de verdad: se regenera, no se repara, y regenerarlo
desde el conjunto canónico devuelve lo mismo byte a byte. Por tema:

- `todo`: el bloque de los próximos días de `AHORA.md` y `ambitos/PENDIENTES-AMBITOS.md`,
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
| El ámbito | `ambitos/PENDIENTES-AMBITOS.md` | Un callout por ámbito del árbol |

**Un día de `AHORA.md` lleva solo sus registros.** Un pendiente con fecha no se
copia bajo su día: está en la ventana. Lo que un día traiga antes de su primer
registro sale al regenerar, y un día sin registros sale entero.

**El archivo por ámbito** es generado, no un reporte: los reportes llevan fecha
en el nombre y este no, porque siempre dice el estado de ahora. Tiene un callout
por cada ámbito que exista en `ambitos/`, tenga pendientes o no, y el que no
tiene queda solo con su título. Que el callout exista siempre es el punto: la
transclusión `![[PENDIENTES-AMBITOS.md#^personal.md]]` de cada página de ámbito
nunca queda apuntando a un ancla que no existe, que es la falla silenciosa que
este rediseño persigue.

**Un pendiente sin ámbito no aparece en ninguna vista de ámbito.** No se le
inventa un callout «sin ámbito»: ese ancla no correspondería a ninguna página
que lo transcluya, y el archivo dejaría de ser el espejo del árbol. Sigue
entero en `PENDIENTES.md`, y en la ventana si vence pronto; aterrizarlo en
un ámbito es lo que lo hace aparecer acá.

**Qué lee y escribe:** lee `PENDIENTES.md` y el árbol `ambitos/`; escribe
`AHORA.md` y `ambitos/PENDIENTES-AMBITOS.md`.
**A mano:** listar arriba de `AHORA.md` los pendientes de los próximos días, y
mantener el archivo de ámbitos con un callout por carpeta de `ambitos/`.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from datetime import date, timedelta
from pathlib import Path

from tuku import archive, archivo, link, scope, scope_tree, todo_core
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
TEMAS = ("todo", "scope")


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

    if (rechazo := _rechazo_del_canonico(vault)) is not None:
        return rechazo
    if hoy is not None:
        archive.archivar_en_vault(vault, hoy)
    derivados = _rehacer(vault, vistas=tema != "scope", paginas=tema != "todo", hoy=hoy)
    cambiados += [p.relative_to(vault).as_posix() for p in derivados]
    if tema != "todo":
        for p in (*scope.regenerar_hijos(vault), *scope.regenerar_parent(vault)):
            cambiados.append(p.relative_to(vault).as_posix())

    if not cambiados:
        return Resultado.hecho("regenerate: todo estaba al día.")
    return Resultado.hecho("\n".join(f"regenerado: {ruta}" for ruta in sorted(set(cambiados))))


#: Qué tema derivado depende de qué canónico. Un nombre que termina en `/` es una
#: carpeta entera.
DEPENDENCIAS: dict[str, tuple[str, ...]] = {
    "todo": ("PENDIENTES.md", "AHORA.md", "ambitos/"),
    "scope": ("AHORA.md", "bitacoras/", "ambitos/"),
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
    return _rehacer(vault, vistas="todo" in temas, paginas="scope" in temas, hoy=hoy)


#: Un registro de bitácora, con hora o sin ella. Lo que un día trae antes del
#: primero sale al regenerar: el callout de una versión anterior y sus líneas
#: (`- [ámbito](ruta) - detalle`), que no son registros.
_REGISTRO = re.compile(rf"^- (?!{link.ENLACE} - )")

ARCHIVO_AMBITOS = Path("ambitos") / "PENDIENTES-AMBITOS.md"

_ENCABEZADO_AMBITOS = (
    "---\n"
    "type: Derived\n"
    "origin: PENDIENTES.md\n"
    "command: tuku regenerate todo\n"
    "---\n\n"
    "# Pendientes por ámbito\n\n"
    "> [!warning] Vista derivada\n"
    "> No modificar este archivo directamente. Los cambios se realizan en "
    "[PENDIENTES.md](../PENDIENTES.md) y se reflejan aquí mediante propagación automática.\n"
)


def primer_escalon(vault: Path) -> str:
    """The first rung of the ladder: the first of `horizons` in the book's values.

    It is the rung that has no date yet (`esta semana`, `este turno`, whatever the
    author calls it).
    """
    return escalera(vault)[0]


_VENTANA = re.compile(r"^> \[!todo\] Pendientes de ")
_FOCO = re.compile(r"^> \[!abstract\] Foco")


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
    """The row as a window line: `- <fecha> - [ambito](ruta) - detalle`, late ones marked."""
    fecha = fila.dia
    cuando = ""
    if fecha is not None:
        cuando = f"{fecha_corta(fecha, formato)}{f' {fila.hora}' if fila.hora else ''} - "
    ambito = f"{link.enlace_ambito(fila.ambito, 'AHORA.md', rutas)} - " if fila.ambito else ""
    atrasada = " (atrasado)" if todo_core.atrasada(fila, hoy, escalera) else ""
    return f"- {cuando}{ambito}{fila.cuerpo}{atrasada}"


def region_de_la_ventana(
    filas: list[todo_core.Fila],
    hoy: date,
    ventana: int = VENTANA_POR_DEFECTO,
    rutas: Mapping[str, str] | None = None,
    escalera: tuple[str, ...] = todo_core.ESCALERA,
    formato: str = FORMATO_FECHA,
) -> list[str]:
    """The callout `[!todo] Pendientes de los próximos N días`, or nothing if no row enters."""
    items = [
        linea_de_la_ventana(f, hoy, rutas, escalera, formato)
        for f in filas
        if en_la_ventana(f, hoy, ventana, escalera)
    ]
    if not items:
        return []
    return [f"> [!todo] Pendientes de los próximos {ventana} días", *(f"> {x}" for x in items)]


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


def _con_la_ventana(lineas: list[str], titulo: int, bloque: list[str]) -> list[str]:
    """`lineas` con el bloque de la ventana en el preámbulo, bajo el título.

    Reemplaza el callout de pendientes que ya hubiera (el de la semana de un vault
    anterior también) o, si no hay, lo pone después del foco. El foco y cualquier
    otra línea del autor quedan como estaban.
    """
    fin = _fin_de_seccion(lineas, titulo)
    pre = lineas[titulo + 1 : fin]
    i = next((k for k, x in enumerate(pre) if _VENTANA.match(x)), None)
    if i is not None:
        j = i
        while j < len(pre) and pre[j].startswith(">"):
            j += 1
        pre[i:j] = ["", *bloque, ""]
    elif bloque:
        k = next((k for k, x in enumerate(pre) if _FOCO.match(x)), None)
        pos = 0
        if k is not None:
            pos = k
            while pos < len(pre) and pre[pos].startswith(">"):
                pos += 1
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
) -> str:
    """`AHORA.md` con el bloque de la ventana regenerado y cada día solo con sus registros.

    Lo que vence en los próximos `ventana` días está en el bloque de arriba, y
    nada más: un pendiente con fecha no se copia bajo su día. Lo que un día traiga
    antes de su primer registro (el callout de pendientes de una versión anterior)
    sale, y un día sin registros sale entero, encabezado incluido. Un día cuyo
    encabezado no se puede fechar se deja intacto.

    Sin `hoy` el bloque de la ventana no se toca. Regenerar dos veces da lo mismo.
    """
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

    texto = "\n".join(lineas)
    return texto + "\n" if ahora.endswith("\n") and not texto.endswith("\n") else texto


def display_name(nombre: str, pagina_texto: str | None = None) -> str:
    """Nombre legible de un ámbito para el callout."""
    if pagina_texto:
        for linea in pagina_texto.splitlines():
            if linea.startswith("# "):
                tit = linea.removeprefix("# ").strip()
                tit = re.sub(r"^(?:Ambito|Ámbito):\s*", "", tit, flags=re.IGNORECASE).strip()
                if tit and tit != nombre:
                    return tit
    return nombre.replace("-", " ").title()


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
    disp = display_name or ambito.replace("-", " ").title()
    lineas = [f"> [!todo] Pendientes en **{disp}** ^{ambito}"]
    lineas += [f"> - {c}" for c in cuerpos]
    return "\n".join(lineas)


def _orden_en_el_ambito(fila: todo_core.Fila) -> tuple[int, str]:
    return (0, fila.vence) if fila.dia else (1, "")


def linea_del_ambito(fila: todo_core.Fila, formato: str = FORMATO_FECHA) -> str:
    """La fila, como línea del callout de su ámbito: `<fecha> - detalle`, o solo el detalle.

    La fecha va con el `date_format` del vault y el ámbito no va, porque el
    callout ya es el del ámbito. El detalle se escribió para `PENDIENTES.md`
    y el callout vive en `ambitos/`, así que sus links se rebasan.
    """
    cuerpo = link.rebasar(fila.cuerpo, "PENDIENTES.md", str(ARCHIVO_AMBITOS.as_posix()))
    fecha = fila.dia
    vence = fecha_corta(fecha, formato) if fecha else fila.vence.strip()
    if fecha and fila.hora:
        vence = f"{vence} {fila.hora}"
    return f"{vence} - {cuerpo}" if vence else cuerpo


def documento_ambitos(
    pendientes: str,
    ambitos: list[str],
    display_names: dict[str, str] | None = None,
    formato: str = FORMATO_FECHA,
) -> str:
    """`ambitos/PENDIENTES-AMBITOS.md` entero: un callout por ámbito, en orden.

    Dentro de cada callout van primero los pendientes con fecha, de la más
    próxima a la más lejana, y después los demás en el orden de la tabla.
    """
    nombres_display = display_names or {}
    por_ambito: dict[str, list[todo_core.Fila]] = {nombre: [] for nombre in ambitos}
    for fila in todo_core.filas(pendientes):
        if fila.ambito in por_ambito:
            por_ambito[fila.ambito].append(fila)
    bloques = [
        callout(
            nombre,
            [linea_del_ambito(f, formato) for f in sorted(filas_, key=_orden_en_el_ambito)],
            display_name=nombres_display.get(nombre),
        )
        for nombre, filas_ in por_ambito.items()
    ]
    if not bloques:
        return _ENCABEZADO_AMBITOS
    return _ENCABEZADO_AMBITOS + "\n" + "\n\n".join(bloques) + "\n"


def documento_del_vault(vault: Path, pendientes: str) -> str:
    """El `ambitos/PENDIENTES-AMBITOS.md` que corresponde al árbol y a la tabla."""
    ambitos_objs = scope_tree.leer(vault)
    raiz = vault / "ambitos"

    def titulo(directorio: Path) -> str:
        pag = directorio / f"{directorio.name}.md"
        return display_name(directorio.name, archivo.leer(pag) if pag.is_file() else None)

    def camino(directorio: Path) -> str:
        partes = directorio.relative_to(raiz).parts
        return " / ".join(titulo(raiz.joinpath(*partes[: i + 1])) for i in range(len(partes)))

    # Un ámbito anidado lleva en el título el camino hasta él: `Faena / Faena Ai`.
    disp_map = {a.nombre: camino(a.directorio) for a in ambitos_objs}
    documento = documento_ambitos(
        pendientes,
        [a.nombre for a in ambitos_objs],
        display_names=disp_map,
        formato=formato_fecha(vault),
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

    if vistas:
        pendientes = archivo.leer(archivo_vault(vault, "PENDIENTES.md"))
        ruta_ahora = archivo_vault(vault, "AHORA.md")
        texto = vistas_en_ahora(
            archivo.leer(ruta_ahora),
            pendientes,
            scope_tree.rutas(vault),
            escalera(vault),
            hoy=hoy,
            ventana=ventana_de_dias(vault),
            formato=formato_fecha(vault),
        )
        if texto != archivo.leer(ruta_ahora):
            archivo.escribir(ruta_ahora, texto)
            cambiados.append(ruta_ahora)

    for a in scope_tree.leer(vault) if paginas else []:
        pag_mod = scope.actualizar_pagina(vault, a.nombre, hoy)
        if pag_mod and pag_mod not in cambiados:
            cambiados.append(pag_mod)

    if vistas:
        ruta_ambitos = vault / ARCHIVO_AMBITOS
        documento = documento_del_vault(vault, pendientes)
        previo = archivo.leer(ruta_ambitos) if ruta_ambitos.is_file() else None
        if documento != previo:
            ruta_ambitos.parent.mkdir(parents=True, exist_ok=True)
            archivo.escribir(ruta_ambitos, documento)
            cambiados.append(ruta_ambitos)

    return cambiados
