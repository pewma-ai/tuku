"""El núcleo de `todo`: marcas, tabla de `PENDIENTES.md` y su lint, en texto.

Funciones puras de texto a texto: no leen disco ni el reloj. `todo` las reexporta
junto a los casos de uso `abrir_en_vault` y `cerrar_en_vault`, que son los que
leen, escriben y regeneran.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from tuku import link

ABRE = "**Pendiente:**"


#: El cierre es la misma marca con el texto tachado, `**Pendiente:** ~~texto~~ explicación`:
#: no tiene marca propia. Esta constante es solo el nombre con que se lo muestra y se
#: lo distingue de `ABRE` en `Marca.marca`.
CIERRA = "**Pendiente:** ~~texto~~"


#: Un registro con marca de la ontología cerrada.
_REGISTRO = re.compile(
    rf"^- (?:(?P<ambito>{link.ENLACE}): )?"
    rf"(?:\({link.HORA}\) )?"
    r"(?P<marca>\*\*Pendiente:\*\*) "
    r"(?P<cuerpo>.+)$"
)


#: El cuerpo de un cierre: el texto del pendiente tachado y, si la hay, la explicación.
_CIERRE = re.compile(r"^~~(?P<texto>.+?)~~(?: (?P<explicacion>.+))?$")


#: Una celda de la tabla: un `|` dentro del texto va escapado, `\|`, como en
#: cualquier tabla Markdown.
_CELDA = r"(?:[^|\n\\]|\\.)*"


#: Una fila de la tabla de seis celdas (incluye `Autor`).
#: La cabecera y el separador tienen la misma forma y se descartan aparte.
_FILA = re.compile(
    rf"^\|(?P<horizonte>{_CELDA})\|(?P<vence>{_CELDA})\|(?P<creado>{_CELDA})\|"
    rf"(?P<autor>{_CELDA})\|(?P<ambito>{_CELDA})\|(?P<cuerpo>{_CELDA})\|\s*$"
)


CABECERA = "| Horizonte | Vence | Creado | Autor | Ámbito | Detalle |"


#: Cuántos días dan el primer y el segundo escalón de la escalera, contados desde
#: `Creado`. Cualquier otro escalón llega a fin de mes.
DIAS_PRIMER_ESCALON = 7
DIAS_SEGUNDO_ESCALON = 14


#: La escalera del template vanilla, y solo el punto de partida: los escalones
#: son del autor y salen de `horizons` en los Valores del libro de estilo.
#: Quien opera sobre un vault pasa la del autor con
#: `escalera_de`; esta queda como el valor por defecto de las funciones puras,
#: que no leen disco.
ESCALERA = (
    "esta semana",
    "próxima semana",
    "fin de mes",
    "con fecha",
)


CON_FECHA = "con fecha"


@dataclass(frozen=True)
class Marca:
    """Lo que una línea de bitácora le pide a `PENDIENTES.md`."""

    marca: str
    ambito: str | None
    cuerpo: str
    explicacion: str = ""


@dataclass(frozen=True)
class Fila:
    """Una fila de la tabla de pendientes."""

    horizonte: str
    vence: str
    creado: str
    ambito: str | None
    cuerpo: str
    autor: str = ""

    @property
    def creado_dia(self) -> date | None:
        """El día en que se abrió, o `None` si la fila no lo lleva o no se lee."""
        try:
            return date.fromisoformat(self.creado.split()[0]) if self.creado.strip() else None
        except ValueError:
            return None

    @property
    def creado_hora(self) -> str | None:
        """The `HH:MM` time when the row was created, if present."""
        parts = self.creado.split()
        return parts[1] if len(parts) == 2 else None

    @property
    def dia(self) -> date | None:
        """El día en que vence, sin la hora; `None` si no tiene o no se lee."""
        try:
            return date.fromisoformat(self.vence.split()[0]) if self.vence else None
        except ValueError:
            return None

    @property
    def hora(self) -> str | None:
        """La hora en que vence, si la lleva."""
        partes = self.vence.split()
        return partes[1] if len(partes) == 2 else None

    def linea(self, rutas: Mapping[str, str] | None = None) -> str:
        """La fila como línea de la tabla; el link se escribe desde `PENDIENTES.md`."""
        ambito = link.enlace_ambito(self.ambito, "PENDIENTES.md", rutas) if self.ambito else ""
        cuerpo = self.cuerpo.replace("|", r"\|")
        return (
            f"| {self.horizonte} | {self.vence} | {self.creado} | "
            f"{self.autor} | {ambito} | {cuerpo} |"
        )


class SinTabla(Exception):
    """`PENDIENTES.md` no tiene la tabla que la operación necesita."""


def slug(nombre: str) -> str:
    """El nombre sin acentos ni espacios: `próxima semana` → `proxima-semana`."""
    plano = unicodedata.normalize("NFKD", nombre.strip().lower())
    plano = "".join(c for c in plano if not unicodedata.combining(c))
    return re.sub(r"\s+", "-", plano)


def escalera_de(horizontes: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    """La escalera del autor: sus escalones más `con fecha`, que es del sistema.

    Si el libro de estilo no declara ninguno, queda la del template. El autor que
    renombra sus horizontes ("esta quincena", "este turno") tiene que seguir
    obteniendo el mismo orden en la tabla, y eso es lo que esta función sostiene:
    antes el orden salía de una constante y un escalón renombrado caía al final.
    """
    propios = tuple(h for h in horizontes if slug(h) != slug(CON_FECHA))
    return (*propios, CON_FECHA) if propios else ESCALERA


def canonico(horizonte: str, escalera: tuple[str, ...] = ESCALERA) -> str:
    """El horizonte tal como se escribe en la tabla, aceptando `proxima-semana`."""
    buscado = slug(horizonte)
    for nombre in escalera:
        if slug(nombre) == buscado:
            return nombre
    return horizonte.strip()


def _fin_de_mes(dia: date) -> date:
    """El último día del mes de `dia`, menos uno."""
    primero = date(dia.year + dia.month // 12, dia.month % 12 + 1, 1)
    return primero - timedelta(days=2)


def plazo(fila: Fila, hoy: date, escalera: tuple[str, ...] = ESCALERA) -> date | None:
    """El día en que vence la fila, o `None` si no tiene plazo.

    Con `Vence`, es esa fecha. Sin ella, el plazo sale del escalón de la fila
    contado desde `Creado`. El escalón se reconoce por su posición en la escalera
    del autor y no por su texto: el primero cuenta 7 días, el segundo 14, el
    tercero llega al día anterior al último de ese mes (nunca antes de `Creado`)
    y cualquier escalón posterior (como `más adelante`) no tiene plazo sin
    `Vence`. `con fecha` y un horizonte que no está en la escalera tampoco
    tienen plazo sin `Vence`. Una fila sin `Creado` se toma como creada `hoy`.
    """
    if (vence := fila.dia) is not None:
        return vence
    propios = [slug(n) for n in escalera if slug(n) != slug(CON_FECHA)]
    horizonte = slug(fila.horizonte)
    if horizonte not in propios:
        return None
    creado = fila.creado_dia or hoy
    posicion = propios.index(horizonte)
    if posicion == 0:
        return creado + timedelta(days=DIAS_PRIMER_ESCALON)
    if posicion == 1:
        return creado + timedelta(days=DIAS_SEGUNDO_ESCALON)
    if posicion == 2:
        return max(creado, _fin_de_mes(creado))
    return None


def atrasada(fila: Fila, hoy: date, escalera: tuple[str, ...] = ESCALERA) -> bool:
    """Si el plazo de la fila es anterior a `hoy`. Se calcula, nunca se guarda."""
    vence = plazo(fila, hoy, escalera)
    return vence is not None and vence < hoy


def parsear(linea: str) -> Marca | None:
    """La marca de la ontología cerrada de una línea, o `None` si no lleva.

    Estricta a propósito: `**pendiente**` no es `**Pendiente:**` y acá no se
    reconoce, que es lo que `tuku doctor entry` reporta por separado.
    """
    m = _REGISTRO.match(linea)
    if m is None:
        return None
    enlace = m.group("ambito")
    ambito = link.nombre_de(enlace) if enlace else None
    cuerpo = m.group("cuerpo")
    if c := _CIERRE.match(cuerpo):
        return Marca(CIERRA, ambito, c.group("texto"), c.group("explicacion") or "")
    return Marca(ABRE, ambito, cuerpo)


_PREFIJO_DE_MARCA = re.compile(r"^\*\*Pendiente:\*\* ")


def prefijo_de_marca(cuerpo: str) -> str:
    """La marca con que empieza el cuerpo de un registro (`**Pendiente:** `), o `""`."""
    m = _PREFIJO_DE_MARCA.match(cuerpo)
    return m.group(0) if m else ""


def cierre(cuerpo: str, explicacion: str = "") -> str:
    """El cierre canónico: la marca de pendiente, el texto tachado y la explicación.

    `**Pendiente:** ~~avisar de los GGCC~~ lo hizo Carmen`. Sigue siendo un
    pendiente: lo tachado es lo que se prometió, y lo que viene después, sin
    tachar, es lo que pasó.
    """
    texto = f"{ABRE} ~~{cuerpo.strip()}~~"
    return f"{texto} {explicacion.strip()}" if explicacion.strip() else texto


def canonizar(body: str) -> str:
    """El cuerpo de un registro, sin espacios sobrantes."""
    return body.strip()


def clave(cuerpo: str) -> str:
    """Con qué se compara el cuerpo de un pendiente: sin links, formato ni espacios.

    El mismo pendiente puede llevar un link o una negrita en la bitácora y no llevarlos en
    `PENDIENTES.md` ni en `tuku context`, o al revés. Al buscar cuál cerrar, o si ya existe,
    lo que cuenta es lo que se lee.
    """
    return " ".join(link.sin_formato(link.sin_links(cuerpo)).split())


def _es_separador(linea: str) -> bool:
    return bool(linea.strip()) and set(linea.strip()) <= set("| -:")


def _parsear_fila(linea: str) -> Fila | None:
    """La fila de datos de una línea, o `None` si es cabecera, separador u otra cosa."""
    if _es_separador(linea):
        return None
    m = _FILA.match(linea)
    if m is None:
        return None
    horizonte = m.group("horizonte").strip()
    if horizonte == "Horizonte" and m.group("cuerpo").strip() == "Detalle":
        return None
    ambito = m.group("ambito").strip()
    return Fila(
        horizonte,
        m.group("vence").strip(),
        m.group("creado").strip(),
        link.nombre_de(ambito) if ambito else None,
        m.group("cuerpo").strip().replace(r"\|", "|"),
        m.group("autor").strip(),
    )


def _rango_tabla(lineas: list[str]) -> tuple[int, int]:
    """Índices [inicio, fin) de las filas de datos, tras el separador de la tabla."""
    for i, linea in enumerate(lineas):
        if _es_separador(linea) and linea.strip().startswith("|"):
            fin = i + 1
            while fin < len(lineas) and _parsear_fila(lineas[fin]) is not None:
                fin += 1
            return i + 1, fin
    raise SinTabla(
        f"PENDIENTES.md no tiene la tabla de pendientes. "
        f"Agrégale la cabecera `{CABECERA}` y su separador."
    )


def filas(pendientes: str, horizonte: str | None = None) -> list[Fila]:
    """Las filas de la tabla, en el orden del archivo. Filtra por horizonte si se pide."""
    lineas = pendientes.splitlines()
    ini, fin = _rango_tabla(lineas)
    todas = [f for linea in lineas[ini:fin] if (f := _parsear_fila(linea))]
    if horizonte is None:
        return todas
    buscado = slug(horizonte)
    return [f for f in todas if slug(f.horizonte) == buscado]


def cuerpos(pendientes: str, horizonte: str | None = None) -> list[str]:
    """Los detalles de las filas, en orden."""
    return [f.cuerpo for f in filas(pendientes, horizonte)]


def _clave(fila: Fila, escalera: tuple[str, ...] = ESCALERA) -> tuple[int, str]:
    """Por dónde va la fila: escalón de la escalera, y dentro por fecha.

    Un horizonte que no está en la escalera va al final, y las filas sin fecha
    después de las fechadas del mismo escalón.
    """
    escalones = [slug(n) for n in escalera]
    propio = slug(fila.horizonte)
    orden = escalones.index(propio) if propio in escalones else len(escalones)
    return orden, fila.vence or "9999-99-99"


def abrir(
    pendientes: str,
    marca: Marca,
    *,
    horizon: str | None = None,
    due: str = "",
    created: date | datetime | str,
    escalera: tuple[str, ...] = ESCALERA,
    rutas: Mapping[str, str] | None = None,
    autor: str = "",
) -> str:
    """Copia el cuerpo del registro como fila. Idempotente.

    Todo pendiente nuevo va a la tabla única de
    `PENDIENTES.md`, ordenado por escalón y por fecha.

    `created` es cuándo se prometió (`AAAA-MM-DD HH:MM` o `AAAA-MM-DD`) y queda
    escrito en `Creado` para siempre.

    Si el detalle ya existe no duplica la fila: un registro repetido en la
    bitácora no abre dos veces el mismo pendiente.
    """
    if isinstance(created, datetime):
        creado_str = created.strftime("%Y-%m-%d %H:%M")
    elif isinstance(created, date):
        creado_str = created.isoformat()
    else:
        creado_str = created.strip()
    fila = Fila(
        horizonte=canonico(horizon or escalera[0], escalera),
        vence=due.strip(),
        creado=creado_str,
        ambito=marca.ambito,
        cuerpo=marca.cuerpo,
        autor=autor.strip(),
    )
    lineas = pendientes.splitlines()
    ini, fin = _rango_tabla(lineas)
    existentes = [f for linea in lineas[ini:fin] if (f := _parsear_fila(linea))]

    if any(_misma_fila(f, fila) for f in existentes):
        return pendientes

    clave = _clave(fila, escalera)
    desplazamiento = next(
        (i for i, f in enumerate(existentes) if _clave(f, escalera) > clave), len(existentes)
    )
    corte = ini + desplazamiento
    nueva = fila.linea(rutas)
    nuevas = [*lineas[:corte], nueva, *lineas[corte:]]
    texto = "\n".join(nuevas)
    return texto + "\n" if pendientes.endswith("\n") else texto


def _misma_fila(a: Fila, b: Fila) -> bool:
    """Dos filas son la misma si solo difieren en los links de su detalle."""
    return (a.horizonte, a.vence, a.ambito, clave(a.cuerpo)) == (
        b.horizonte,
        b.vence,
        b.ambito,
        clave(b.cuerpo),
    )


def reemplazar_cuerpo(pendientes: str, viejo: str, nuevo: str) -> tuple[str, bool]:
    """Cambia el detalle de la fila que dice `viejo` por `nuevo`. Conserva el resto.

    Encuentra la fila comparando sin links, así que sirve aunque la bitácora
    lleve un link que la tabla no tiene.
    """
    lineas = pendientes.splitlines(keepends=True)
    buscado = clave(viejo)
    for i, linea in enumerate(lineas):
        fila = _parsear_fila(linea.rstrip("\n"))
        m = _FILA.match(linea.rstrip("\n"))
        if fila is not None and m is not None and clave(fila.cuerpo) == buscado:
            lineas[i] = linea[: m.start("cuerpo")] + f" {nuevo} " + linea[m.end("cuerpo") :]
            return "".join(lineas), True
    return pendientes, False


def cambiar_ambito(
    pendientes: str, cuerpo: str, ambito: str, rutas: Mapping[str, str] | None = None
) -> tuple[str, bool]:
    """Pasa la fila que dice `cuerpo` al ámbito `ambito`. Conserva el resto de la fila.

    Encuentra la fila comparando sin links, como `reemplazar_cuerpo`.
    """
    lineas = pendientes.splitlines(keepends=True)
    buscado = clave(cuerpo)
    for i, linea in enumerate(lineas):
        fila = _parsear_fila(linea.rstrip("\n"))
        m = _FILA.match(linea.rstrip("\n"))
        if fila is not None and m is not None and clave(fila.cuerpo) == buscado:
            enlace = link.enlace_ambito(ambito, "PENDIENTES.md", rutas)
            lineas[i] = linea[: m.start("ambito")] + f" {enlace} " + linea[m.end("ambito") :]
            return "".join(lineas), True
    return pendientes, False


def horizontes(pendientes: str) -> list[str]:
    """Los horizontes que aparecen en la tabla, sin repetir, en el orden del archivo."""
    vistos: list[str] = []
    for fila in filas(pendientes):
        if fila.horizonte not in vistos:
            vistos.append(fila.horizonte)
    return vistos


def comando_de(
    marca: str,
    cuerpo: str,
    *,
    ambito: str | None = None,
    day: date | None = None,
    hour: str | None = None,
    explicacion: str = "",
) -> str:
    """El `tuku todo open` o `close` entero que escribe esa marca, listo para correr."""
    import shlex

    es_open = marca == ABRE
    partes = ["tuku todo open" if es_open else "tuku todo close"]
    if ambito:
        partes.append(f"--scope {shlex.quote(ambito)}")
    if cuando := " ".join(x for x in (day.isoformat() if day else "", hour or "") if x):
        partes.append(f"--at {shlex.quote(cuando)}")
    if explicacion:
        partes.append(f"--reason {shlex.quote(explicacion)}")
    partes.append(f"--body {shlex.quote(cuerpo)}" if es_open else shlex.quote(cuerpo))
    return " ".join(partes)


@dataclass(frozen=True)
class ConsecuenciaPendiente:
    """Una marca de la bitácora cuyo comando de consecuencia nunca se corrió."""

    cuerpo: str
    marca: str
    ambito: str | None = None
    dia: date | None = None
    hora: str | None = None

    @property
    def comando(self) -> str:
        return comando_de(
            self.marca, self.cuerpo, ambito=self.ambito, day=self.dia, hour=self.hora
        )


def _hhmm_exacto(hora: str | None) -> str | None:
    """Extract an exact leading `HH:MM` from `hora`, or `None` if vague or empty."""
    if not hora:
        return None
    m = re.match(r"^(\d{2}:\d{2})", hora.strip())
    return m.group(1) if m else None


def _posterior_a_cierre(fila: Fila, cierre_dia: date | None, cierre_hora: str | None) -> bool:
    """Return True if `fila` was created after the closing record (new occurrence)."""
    creado_dia = fila.creado_dia
    if cierre_dia is None or creado_dia is None:
        return False
    if creado_dia > cierre_dia:
        return True
    if creado_dia < cierre_dia:
        return False
    ch = _hhmm_exacto(cierre_hora)
    fh = _hhmm_exacto(fila.creado_hora)
    if fh is not None and ch is not None:
        return fh >= ch
    return fila.dia is not None and fila.dia > cierre_dia


def sin_consecuencia(
    ahora: str, pendientes: str, hoy: date | None = None
) -> list[ConsecuenciaPendiente]:
    """Los cierres de `AHORA.md` cuya fila sigue en `PENDIENTES.md`.

    Es el modo de falla que no deja señal: un `**Pendiente:** ~~cuerpo~~ …`
    escrito a mano en `AHORA.md`, sin pasar por `tuku todo close`, deja la fila
    del pendiente abierta en la tabla mientras el registro dice que ya se hizo.
    Nada lo delata al leerlo; solo cruzando los dos archivos aparece.

    Una fila creada después del cierre (p. ej. la siguiente ocurrencia abierta
    por una cadencia) no es un cierre sin consecuencia.

    `hoy` fecha los días de `AHORA.md`.
    """
    from tuku.ahora import dias

    fechas = {i: fecha for i, _, fecha in dias(ahora, hoy)}
    ubicadas: list[ConsecuenciaPendiente] = []
    dia: date | None = None
    for i, linea in enumerate(ahora.splitlines()):
        if i in fechas:
            dia = fechas[i]
        if m := parsear(linea):
            hora = link.REGISTRO.match(linea)
            ubicadas.append(
                ConsecuenciaPendiente(
                    m.cuerpo, m.marca, m.ambito, dia, hora.group("hora") if hora else None
                )
            )
    en_tabla = {clave(f.cuerpo): f for f in filas(pendientes)}
    return [
        c
        for c in ubicadas
        if c.marca == CIERRA
        and (fila := en_tabla.get(clave(c.cuerpo))) is not None
        and not _posterior_a_cierre(fila, c.dia, c.hora)
    ]


def filas_rotas(pendientes: str) -> list[int]:
    """The line number of a table line that cannot be read, which hides the rows after it.

    The table ends at the first line that is not a row; if that line still starts
    with `|`, it is a broken row and not the end of the table.
    """
    lineas = pendientes.splitlines()
    try:
        _, fin = _rango_tabla(lineas)
    except SinTabla:
        return []
    return [fin + 1] if fin < len(lineas) and lineas[fin].lstrip().startswith("|") else []


def duplicados(pendientes: str) -> list[str]:
    """Detalles que aparecen en más de una fila.

    Es lo que reporta `tuku doctor todo`: un pendiente está en exactamente una
    fila, siempre. La misma tarea en dos horizontes es el error que el vault
    real tuvo que prohibir por escrito.
    """
    vistos: dict[str, int] = {}
    for fila in filas(pendientes):
        vistos[clave(fila.cuerpo)] = vistos.get(clave(fila.cuerpo), 0) + 1
    return [cuerpo for cuerpo, veces in vistos.items() if veces > 1]


@dataclass(frozen=True)
class UpdateResult:
    """Outcome of `actualizar`: updated table text, target row, and all matched rows."""

    text: str
    row: Fila | None
    matches: tuple[Fila, ...] = ()


def actualizar(
    pendientes: str,
    texto: str,
    *,
    horizon: str | None = None,
    due: str | None = None,
    ambito: str | None = None,
    escalera: tuple[str, ...] = ESCALERA,
    rutas: Mapping[str, str] | None = None,
) -> UpdateResult:
    """Update a row in `PENDIENTES.md` by exact body or unique case-insensitive substring.

    Keeps `creado`, `cuerpo`, and `autor` intact, and reorders the updated row by
    `_clave`. Idempotent when nothing changes. If 0 or more than 1 rows match,
    returns the table unchanged with `row=None` and `matches` listing the candidates.
    """
    lineas = pendientes.splitlines()
    ini, fin = _rango_tabla(lineas)
    existentes = [f for linea in lineas[ini:fin] if (f := _parsear_fila(linea))]

    buscado = clave(texto)
    encontradas = [(i, f) for i, f in enumerate(existentes) if clave(f.cuerpo) == buscado]
    if not encontradas:
        needle = buscado.casefold()
        encontradas = [
            (i, f)
            for i, f in enumerate(existentes)
            if needle and needle in clave(f.cuerpo).casefold()
        ]
    if len(encontradas) != 1:
        return UpdateResult(pendientes, None, tuple(f for _, f in encontradas))

    idx, original = encontradas[0]
    nuevo_horizonte = original.horizonte
    nuevo_vence = original.vence
    if due and due.strip():
        nuevo_horizonte = CON_FECHA
        nuevo_vence = due.strip()
    elif horizon is not None:
        nuevo_horizonte = canonico(horizon, escalera)
        nuevo_vence = ""
    nuevo_ambito = ambito if ambito is not None else original.ambito

    actualizada = Fila(
        horizonte=nuevo_horizonte,
        vence=nuevo_vence,
        creado=original.creado,
        ambito=nuevo_ambito,
        cuerpo=original.cuerpo,
        autor=original.autor,
    )
    if actualizada == original:
        return UpdateResult(pendientes, actualizada, (original,))

    restantes_filas = [*existentes[:idx], *existentes[idx + 1 :]]
    restantes_lineas = [*lineas[ini : ini + idx], *lineas[ini + idx + 1 : fin]]
    clave_nueva = _clave(actualizada, escalera)
    desplazamiento = next(
        (i for i, f in enumerate(restantes_filas) if _clave(f, escalera) > clave_nueva),
        len(restantes_filas),
    )
    nueva_linea = actualizada.linea(rutas)
    tabla_nueva = [
        *restantes_lineas[:desplazamiento],
        nueva_linea,
        *restantes_lineas[desplazamiento:],
    ]
    nuevas = [*lineas[:ini], *tabla_nueva, *lineas[fin:]]
    salida = "\n".join(nuevas)
    if pendientes.endswith("\n"):
        salida += "\n"
    return UpdateResult(salida, actualizada, (original,))


@dataclass(frozen=True)
class DeleteResult:
    """Outcome of `delete_row`: updated table text, removed row, and all matched rows."""

    text: str
    row: Fila | None
    matches: tuple[Fila, ...] = ()


def delete_row(pendientes: str, texto: str) -> DeleteResult:
    """Delete a row from `PENDIENTES.md` by exact body or unique case-insensitive substring.

    If 0 or more than 1 rows match, returns the table unchanged with `row=None`
    and `matches` listing the candidates.
    """
    lineas = pendientes.splitlines()
    ini, fin = _rango_tabla(lineas)
    existentes = [f for linea in lineas[ini:fin] if (f := _parsear_fila(linea))]

    buscado = clave(texto)
    encontradas = [(i, f) for i, f in enumerate(existentes) if clave(f.cuerpo) == buscado]
    if not encontradas:
        needle = buscado.casefold()
        encontradas = [
            (i, f)
            for i, f in enumerate(existentes)
            if needle and needle in clave(f.cuerpo).casefold()
        ]
    if len(encontradas) != 1:
        return DeleteResult(pendientes, None, tuple(f for _, f in encontradas))

    idx, removed = encontradas[0]
    nuevas = [*lineas[: ini + idx], *lineas[ini + idx + 1 :]]
    salida = "\n".join(nuevas)
    if pendientes.endswith("\n"):
        salida += "\n"
    return DeleteResult(salida, removed, (removed,))


def cerrar(pendientes: str, marca: Marca) -> tuple[str, bool]:
    """Borra la fila cuyo detalle coincide. Devuelve el texto y si hubo pareja.

    El emparejamiento es **literal**: el cierre repite el texto del pendiente en
    vez de reescribirlo, y por eso encontrarlo no necesita juicio. Sin pareja no
    se inventa nada: se devuelve el texto intacto y `False`, y quien invoca lo
    reporta. Con `PENDIENTES.md` como fuente de verdad, un cierre inventado deja
    el archivo mintiendo.
    """
    lineas = pendientes.splitlines()
    for i, linea in enumerate(lineas):
        f = _parsear_fila(linea)
        if f is not None and clave(f.cuerpo) == clave(marca.cuerpo):
            restantes = [*lineas[:i], *lineas[i + 1 :]]
            texto = "\n".join(restantes)
            return (texto + "\n" if pendientes.endswith("\n") else texto), True
    return pendientes, False


def lint(
    pendientes: str,
    ahora: str | None = None,
    *,
    vistas: Mapping[str, tuple[str | None, str]] | None = None,
    hoy: date | None = None,
) -> list[str]:
    """Los hallazgos de `tuku doctor todo`, cada uno con su corrección. No lee disco.

    Cuatro revisiones:

    1. Una fila que no se puede leer (`filas_rotas`).
    2. Un detalle en más de una fila (regla 1).
    3. Un cierre de `ahora` cuya fila sigue en `PENDIENTES.md`
       (`sin_consecuencia`): se escribió a mano, sin pasar por `tuku todo close`.
       La corrección es el comando original, que es idempotente.
    4. Una vista derivada que no es la que la tabla produce (regla 7). `vistas`
       mapea cada archivo a su texto actual y al que `tuku regenerate todo`
       escribiría; si difieren, la que está mal es la vista.
    """
    hallazgos = [
        f"PENDIENTES.md:{n}: error: la fila no se puede leer, y tampoco las que la siguen. "
        "Déjale sus seis celdas entre `|`: horizonte, vence, creado, autor, ámbito y detalle."
        for n in filas_rotas(pendientes)
    ]
    hallazgos += [
        f"PENDIENTES.md: error: {cuerpo!r} aparece en más de una fila. "
        f"Déjalo en una sola: un pendiente está en exactamente un horizonte."
        for cuerpo in duplicados(pendientes)
    ]
    if ahora is not None:
        hallazgos += [
            f"AHORA.md: error: {c.cuerpo!r} está cerrado en la bitácora y su fila "
            f"sigue en PENDIENTES.md. Corre `{c.comando}`."
            for c in sin_consecuencia(ahora, pendientes, hoy)
        ]
    for vista, (actual, esperado) in (vistas or {}).items():
        if actual != esperado:
            hallazgos.append(
                f"{vista}: error: la vista de pendientes no coincide con PENDIENTES.md. "
                "Corre `tuku regenerate todo`."
            )
    return hallazgos
