"""Lectura centralizada de la configuración de un vault: el libro de estilo.

El libro es autocontenido. Sus clasificaciones salen de sus ejemplos, y los
valores que usan `tuku` y el agente, del bloque YAML de su capítulo `Valores`.
Un valor que falta, o un libro sin ese bloque, toma el de fábrica: `tuku doctor`
es quien avisa de un bloque que no se puede leer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, time
from pathlib import Path
from typing import Any

import yaml

from tuku import archivo, period
from tuku.init import MESES

#: The style book, the one normative file of a vault.
LIBRO = "LIBRO-DE-ESTILO.md"

#: The chapter of the book that holds the values, and its YAML block.
_VALORES = re.compile(r"^## Valores\s*$.*?^```ya?ml\s*$\n(?P<yaml>.*?)^```", re.M | re.S)


class VaultInvalido(Exception):
    """El directorio no es un vault de Tuku: le falta un archivo canónico."""


def archivo_vault(vault: Path, nombre: str) -> Path:
    """Resuelve un archivo canónico dentro del vault o lanza VaultInvalido."""
    ruta = vault / nombre
    if not ruta.is_file():
        raise VaultInvalido(
            f"{vault} no parece un vault de Tuku: falta {nombre}. "
            f"Corre el comando dentro de un vault, o crea uno con la instalación de Tuku."
        )
    return ruta


def exigir_vault(vault: Path) -> None:
    """Lanza VaultInvalido si `vault` no tiene nada de lo que un vault trae.

    Basta con que exista uno de los archivos requeridos: un vault al que le
    falta alguno sigue siendo un vault, y es justo el que `tuku doctor` debe
    poder diagnosticar. Lo que no puede hacer ningún comando es recorrer un
    directorio cualquiera, como el `~` desde donde se invocó sin querer.
    """
    from tuku.doctor import ARCHIVOS_REQUERIDOS

    if not any((vault / r).is_file() for r in ARCHIVOS_REQUERIDOS):
        raise VaultInvalido(
            f"{vault.resolve()} no es un vault de Tuku: no tiene ninguno de sus archivos "
            f"({', '.join(ARCHIVOS_REQUERIDOS[:2])}, ...). "
            "Entra a un vault o pasa `--vault <ruta>`. Uno nuevo se crea instalando Tuku."
        )


@dataclass(frozen=True)
class Configuracion:
    """What the book declares: its classifications and the ladder of horizons."""

    vault: Path
    clasificaciones: list[str]
    horizontes: list[str]

    def vocabularios_abiertos(self) -> list[str]:
        """The open vocabulary of the book: its classifications."""
        return list(self.clasificaciones)


#: Cómo se escribe una fecha corta si el libro no declara `date_format`.
FORMATO_FECHA = "MMM/DD"

_MESES_CORTOS = tuple(m[:3].capitalize() for m in MESES)


def fecha_corta(fecha: date, formato: str = FORMATO_FECHA) -> str:
    """La fecha con el formato del vault.

    `MMM` es el mes abreviado (`Ago`), `MM` el mes en dos dígitos, `DD` el día
    en dos dígitos y `AAAA` el año.
    """
    return (
        (formato or FORMATO_FECHA)
        .replace("AAAA", f"{fecha.year:04d}")
        .replace("MMM", "\0")
        .replace("MM", f"{fecha.month:02d}")
        .replace("DD", f"{fecha.day:02d}")
        .replace("\0", _MESES_CORTOS[fecha.month - 1])
    )


#: Cuántas notas por tipo trae `tuku context note`.
LIMITE_DE_NOTAS = 25

#: Cuántos días hacia adelante mira `AHORA.md` si el libro no dice `window_days`.
VENTANA_POR_DEFECTO = 7

#: Cuántas semanas completas (desde el lunes) conserva `AHORA.md` sin `archive_weeks`.
SEMANAS_POR_DEFECTO = 2

#: Cuántos días atrás lee `tuku context` sin `context_since_days` ni `--since`.
DESDE_POR_DEFECTO = 2

#: La escalera de horizontes sin `horizons`.
HORIZONTES_POR_DEFECTO = ("esta semana", "próxima semana", "fin de mes")

#: A qué hora empieza el día del asistente sin `day_starts`.
INICIO_DEL_DIA_POR_DEFECTO = "06:00"

#: Los períodos que acepta el asistente sin `periods`: ninguno, hasta que el libro los declare.
PERIODOS_POR_DEFECTO: tuple[str, ...] = ()

#: Cuántos días hacia atrás muestra la página de un ámbito en `## Actividad reciente`.
DIAS_DE_AMBITO_POR_DEFECTO = 30

#: Cuándo sugerir un ámbito sin `scope_suggestion`: menciones y días.
SUGERENCIA_POR_DEFECTO = (2, 7)

#: The branches `tuku update` may follow. Names, never a URL: what is downloaded is run,
#: so a line of the book cannot point anywhere else.
UPDATE_CHANNELS = ("main", "devel")


class ValoresInvalidos(ValueError):
    """The `Valores` block of the book is not YAML, or not a mapping."""


def valores_del_libro(libro: str) -> dict[str, Any]:
    """The mapping of the YAML block of the `Valores` chapter, or `{}` without one.

    Raises `ValoresInvalidos` if the block is there and is not a YAML mapping.
    """
    m = _VALORES.search(libro)
    if m is None:
        return {}
    try:
        datos = yaml.safe_load(m.group("yaml"))
    except yaml.YAMLError as e:
        raise ValoresInvalidos(
            f"el bloque YAML de `## Valores` no se puede leer: {e}"
        ) from None
    if datos is None:
        return {}
    if not isinstance(datos, dict):
        raise ValoresInvalidos("el bloque YAML de `## Valores` debe ser `clave: valor`.")
    return datos


@dataclass(frozen=True)
class Preferencias:
    """What the `Valores` of the book decide, each field with its default.

    The one reader of that block: every command that needs a value asks here,
    so a default is written once.
    """

    ambito_por_defecto: str | None = None
    autor: str | None = None
    formato_fecha: str = FORMATO_FECHA
    limite_de_notas: int = LIMITE_DE_NOTAS
    window_days: int = VENTANA_POR_DEFECTO
    archive_weeks: int = SEMANAS_POR_DEFECTO
    scope_days: int = DIAS_DE_AMBITO_POR_DEFECTO
    context_since_days: int = DESDE_POR_DEFECTO
    horizontes: tuple[str, ...] = HORIZONTES_POR_DEFECTO
    sugerencia: tuple[int, int] = SUGERENCIA_POR_DEFECTO
    day_starts: str = INICIO_DEL_DIA_POR_DEFECTO
    periods: tuple[str, ...] = PERIODOS_POR_DEFECTO
    #: The weekly rhythm: the weekday (0 is Monday) each period starts. Empty, there is none.
    period_starts: dict[int, str] = field(default_factory=dict)
    datos: dict[str, Any] = field(default_factory=dict)


def _entero(valor: object, defecto: int) -> int:
    return (
        valor
        if isinstance(valor, int) and not isinstance(valor, bool) and valor > 0
        else defecto
    )


def _es_hora(valor: object) -> bool:
    """Si `valor` es un texto `HH:MM` de una hora que existe."""
    if not isinstance(valor, str):
        return False
    try:
        time.fromisoformat(valor.strip())
    except ValueError:
        return False
    return len(valor.strip()) == 5


def _es_lista_de_textos(valor: object) -> bool:
    """Si `valor` es una lista no vacía de textos no vacíos y sin repetir."""
    return (
        isinstance(valor, list)
        and bool(valor)
        and all(isinstance(v, str) and v.strip() for v in valor)
        and len({v.strip() for v in valor}) == len(valor)
    )


#: The keys the `Valores` block may hold. Any other is a typo that would be ignored.
CLAVES_DE_VALORES = (
    "scope_default",
    "author",
    "context_since_days",
    "window_days",
    "archive_weeks",
    "scope_days",
    "date_format",
    "horizons",
    "scope_suggestion",
    "day_starts",
    "periods",
    "period_starts",
    "update_channel",
    "reports",  # obsoleta: ya no se usa; se acepta para no romper libros que la traen
)


def _ritmo(datos: dict[str, Any]) -> dict[int, str] | None:
    """`period_starts` as weekday to period, or `None` if it cannot be read."""
    valor = datos.get("period_starts")
    if valor is None:
        return {}
    periodos_ = [p.strip() for p in datos.get("periods") or [] if isinstance(p, str)]
    if not isinstance(valor, dict) or len(valor) < 2:
        return None
    ritmo: dict[int, str] = {}
    for nombre, dia in valor.items():
        n = period.weekday_of(dia) if isinstance(dia, str) else None
        if n is None or n in ritmo or nombre not in periodos_:
            return None
        ritmo[n] = nombre
    return ritmo


def problemas_de_valores(datos: dict[str, Any]) -> list[str]:
    """What is wrong in the values, one sentence each, with how it is right."""
    problemas = [
        f"`{clave}` no es un valor que `tuku` conozca: "
        f"usa uno de {', '.join(f'`{c}`' for c in CLAVES_DE_VALORES)}."
        for clave in datos
        if clave not in CLAVES_DE_VALORES
    ]
    for clave in ("context_since_days", "window_days", "archive_weeks", "scope_days"):
        if clave in datos and _entero(datos[clave], 0) == 0:
            problemas.append(f"`{clave}` debe ser un entero positivo, como `{clave}: 7`.")
    for clave in ("scope_default", "author", "date_format"):
        if clave in datos and not (isinstance(datos[clave], str) and datos[clave].strip()):
            problemas.append(f"`{clave}` debe ser un texto, como `scope_default: personal`.")
    if "day_starts" in datos and not _es_hora(datos["day_starts"]):
        problemas.append(
            '`day_starts` debe ser una hora entre comillas, como `day_starts: "06:00"`.'
        )
    if "update_channel" in datos and datos["update_channel"] not in UPDATE_CHANNELS:
        problemas.append(
            "`update_channel` debe ser `main` (la versión publicada) o `devel` (la de "
            "desarrollo), como `update_channel: main`."
        )
    if "periods" in datos and not _es_lista_de_textos(datos["periods"]):
        problemas.append(
            "`periods` debe ser una lista de textos, como `periods: [turno, descanso]`."
        )
    if _ritmo(datos) is None:
        problemas.append(
            "`period_starts` debe decir qué día empieza cada período, con dos o más de "
            "`periods` en días distintos, como "
            "`period_starts: {semana laboral: lunes, fin de semana: sábado}`. Sin ritmo "
            "semanal, borra la línea."
        )
    horizontes = datos.get("horizons", ["esta semana"])
    if not (
        isinstance(horizontes, list)
        and horizontes
        and all(isinstance(h, str) and h.strip() for h in horizontes)
    ):
        problemas.append(
            "`horizons` debe ser una lista, como `horizons: [esta semana, fin de mes]`."
        )
    sugerencia = datos.get("scope_suggestion", {})
    if not (
        isinstance(sugerencia, dict)
        and set(sugerencia) <= {"mentions", "days"}
        and all(_entero(sugerencia.get(k, 1), 0) for k in ("mentions", "days"))
    ):
        problemas.append(
            "`scope_suggestion` debe ser `{mentions: 2, days: 7}`, con enteros positivos."
        )
    return problemas


def update_channel(vault: Path) -> str:
    """The `update_channel` of `vault`'s book, `main` without one.

    Unlike the other values it has no silent default when wrong: following `main` by a
    typo would offer to take a `devel` vault backwards. Raises `ValoresInvalidos`.
    """
    ruta = vault / LIBRO
    datos = valores_del_libro(archivo.leer(ruta) if ruta.is_file() else "")
    if "update_channel" not in datos:
        return UPDATE_CHANNELS[0]
    if problemas := problemas_de_valores({"update_channel": datos["update_channel"]}):
        raise ValoresInvalidos(problemas[0])
    return str(datos["update_channel"])


def leer_preferencias(vault: Path | None = None, *, texto: str | None = None) -> Preferencias:
    """The values of `vault`'s book, or the defaults where they are missing or wrong.

    `texto` replaces the book, for callers that already hold it.
    """
    if texto is None:
        ruta = Path(vault) / LIBRO if vault is not None else None
        texto = archivo.leer(ruta) if ruta is not None and ruta.is_file() else ""
    try:
        datos = valores_del_libro(texto)
    except ValoresInvalidos:
        datos = {}
    if problemas_de_valores(datos):
        solos = {k: v for k, v in datos.items() if k != "period_starts"}
        buenos = {k: v for k, v in solos.items() if not problemas_de_valores({k: v})}
        if "period_starts" in datos:
            buenos["period_starts"] = datos["period_starts"]
        datos = buenos
    horizontes = datos.get("horizons")
    sugerencia = datos.get("scope_suggestion") or {}
    return Preferencias(
        ambito_por_defecto=(datos.get("scope_default") or "").strip() or None,
        autor=(datos.get("author") or "").strip() or None,
        formato_fecha=(datos.get("date_format") or "").strip() or FORMATO_FECHA,
        window_days=_entero(datos.get("window_days"), VENTANA_POR_DEFECTO),
        archive_weeks=_entero(datos.get("archive_weeks"), SEMANAS_POR_DEFECTO),
        scope_days=_entero(datos.get("scope_days"), DIAS_DE_AMBITO_POR_DEFECTO),
        context_since_days=_entero(datos.get("context_since_days"), DESDE_POR_DEFECTO),
        horizontes=tuple(horizontes) if horizontes else HORIZONTES_POR_DEFECTO,
        day_starts=str(datos.get("day_starts", INICIO_DEL_DIA_POR_DEFECTO)).strip(),
        periods=tuple(v.strip() for v in datos["periods"])
        if "periods" in datos
        else PERIODOS_POR_DEFECTO,
        period_starts=_ritmo(datos) or {},
        sugerencia=(
            _entero(sugerencia.get("mentions"), SUGERENCIA_POR_DEFECTO[0]),
            _entero(sugerencia.get("days"), SUGERENCIA_POR_DEFECTO[1]),
        ),
        datos=datos,
    )


def ventana_de_dias(vault: Path) -> int:
    """El `window_days` del libro, o 7 si falta o no es un entero positivo."""
    return leer_preferencias(vault).window_days


def inicio_del_dia(vault: Path) -> time:
    """El `day_starts` del libro como hora, o las 06:00 si falta o no es `HH:MM`."""
    return time.fromisoformat(leer_preferencias(vault).day_starts)


def periodos(vault: Path) -> tuple[str, ...]:
    """El vocabulario `periods` del libro, o ninguno si no lo declara."""
    return leer_preferencias(vault).periods


def ritmo(vault: Path) -> dict[int, str]:
    """Qué período empieza cada día de la semana, o nada si el libro no declara ritmo."""
    return leer_preferencias(vault).period_starts


def semanas_de_archivo(vault: Path) -> int:
    """El `archive_weeks` del libro, o 2 si falta o no es positivo."""
    return leer_preferencias(vault).archive_weeks


def dias_de_ambito(vault: Path) -> int:
    """El `scope_days` del libro, o 30 si falta o no es positivo."""
    return leer_preferencias(vault).scope_days


def escalera(vault: Path) -> tuple[str, ...]:
    """La escalera de horizontes de `horizons` en el libro, con `con fecha`."""
    from tuku import todo_core

    return todo_core.escalera_de(list(leer_preferencias(vault).horizontes))


def formato_fecha(vault: Path) -> str:
    """El `date_format` del libro, o el de por defecto."""
    return leer_preferencias(vault).formato_fecha


#: El ámbito con que parte todo vault.
AMBITO_INICIAL = "personal"


def ambito_por_defecto(vault: Path) -> str | None:
    """El ámbito de lo que no nombra otro: el `scope_default` del libro.

    Sin él, `personal` si el vault lo tiene: es el ámbito con que todo vault parte.
    """
    declarado = leer_preferencias(vault).ambito_por_defecto
    if declarado:
        return declarado
    return AMBITO_INICIAL if (vault / "ambitos" / AMBITO_INICIAL).is_dir() else None


def limite_de_notas(vault: Path) -> int:
    """Cuántas notas de cada tipo trae `tuku context note`."""
    return leer_preferencias(vault).limite_de_notas


def leer_config(vault: Path, *, libro: str | None = None) -> Configuracion:
    """Las clasificaciones y los horizontes que declara el libro de `vault`.

    `libro` reemplaza el archivo, para quien ya lo tiene en memoria.
    """
    from tuku.lint import clasificaciones_del_libro

    vault = Path(vault)
    if libro is None:
        ruta = vault / LIBRO
        libro = archivo.leer(ruta) if ruta.is_file() else ""
    return Configuracion(
        vault=vault,
        clasificaciones=clasificaciones_del_libro(libro),
        horizontes=list(leer_preferencias(texto=libro).horizontes),
    )
