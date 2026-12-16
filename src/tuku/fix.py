"""tuku fix [TEMA]: repara lo que `tuku doctor TEMA` reporta.

**Sin tema es el ciclo para un cron** (`ciclo`): aplica todos los `fix`, corre
`tuku doctor` y deja en la salida solo lo que pide un agente. Con el vault sano
es una línea y código 0; con hallazgos que `tuku` no puede resolver, sale por
`stdout` con código 1, listo para pasárselo a un agente que arregle con el
libro del vault.

Verificar y reparar son operaciones distintas (`spec/cli.md`): el doctor informa
y este módulo escribe. Cada tema tiene su `fix`, y un hallazgo del tema nombra
`tuku fix TEMA` como corrección.

**Lo determinista se aplica; lo que requiere juicio se devuelve.** Un `fix` con
hallazgos mixtos aplica lo primero, deja intacto lo segundo y sale con
`RECHAZO` listando las decisiones que le tocan al autor. Quien corre TUKU suele
ser un agente, y esas decisiones no son suyas.

**Qué lee y escribe:** todos los `.md` del vault, incluidos los ciclos cerrados
de `bitacoras/`: convertir un link cambia el formato sin agregar enlaces, así
que repara y no enriquece el pasado (`spec/ambitos.md`). Escribe solo los
archivos que cambian, y les conserva la fecha de modificación, porque una
conversión de forma no es una edición del autor.
**A mano:** buscar cada `[[nombre]]` y reemplazarlo por `[nombre](ruta/hasta/nombre.md)`,
con la ruta calculada desde el archivo donde está.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from tuku import archivo, link
from tuku.doctor import archivos_md
from tuku.resultado import Resultado


def fix_link(vault: Path) -> Resultado:
    """Convierte los wikilinks a Markdown y devuelve lo que no se puede decidir solo.

    Un wikilink que no resuelve, o que resuelve a más de un archivo, se deja
    como está. Un link Markdown roto tampoco se toca. Los dos salen como
    decisión. Una segunda corrida no cambia nada.
    """
    archivos = archivos_md(vault)
    idx = link.indice(archivos)

    convertidos = 0
    tocados = 0
    decisiones: list[str] = []
    for rel in archivos:
        ruta = vault / rel
        texto = archivo.leer(ruta)
        conversion = link.convertir(texto, rel, idx)
        if conversion.convertidos:
            archivo.escribir(ruta, conversion.texto, conservar_fecha=True)
            convertidos += conversion.convertidos
            tocados += 1
        decisiones += [
            f"{d.archivo}:{d.linea}: {d.original} {d.motivo}. Decide qué archivo es "
            "(o créalo) y escribe el link Markdown a mano."
            for d in conversion.decisiones
        ]
        decisiones += [
            f"{rel}:{r.linea}: [{r.texto}]({r.destino}) apunta a un archivo que no "
            "existe. Decide a cuál debía apuntar, o si hay que crearlo."
            for r in link.rotos(conversion.texto, rel, lambda p: (vault / p).exists())
        ]

    resumen = (
        f"fix link: {convertidos} link(s) convertido(s) en {tocados} archivo(s)."
        if convertidos
        else "fix link: nada que convertir."
    )
    if not decisiones:
        return Resultado.hecho(resumen)
    return Resultado.rechazo(
        "\n".join(
            [
                resumen,
                f"fix link: {len(decisiones)} decisión(es) para el autor, sin escribir:",
                *decisiones,
                "Una vez decididas, corre `tuku doctor link` para confirmar.",
            ]
        ),
        error=False,
    )


def repair_link(
    vault: Path,
    *,
    file_rel: str,
    target: str,
    to: str | None = None,
    broken: bool = False,
) -> Resultado:
    """Reescribe o marca como `(link roto)` un link puntual en un archivo del vault.

    Opera sobre cualquier `.md` del vault, incluido `bitacoras/`, conservando su
    fecha de modificación. Con `to` valida que el destino exista en el vault y
    calcula la ruta relativa; con `broken` desmonta el link dejando
    `"Título" (link roto)`.
    """
    if bool(to) == bool(broken):
        return Resultado.rechazo("Indica `--to RUTA` o `--broken`, nunca ambos ni ninguno.")
    raiz = vault.resolve()
    ruta = (vault / file_rel).resolve()
    try:
        rel = ruta.relative_to(raiz).as_posix()
    except ValueError:
        return Resultado.rechazo(f"{file_rel}: está fuera del vault.")
    if not ruta.is_file():
        return Resultado.rechazo(f"{rel}: no existe en el vault.")

    hacia: str | None = None
    if to is not None:
        ruta_to, sep, ancla = to.partition("#")
        dest = (vault / ruta_to).resolve()
        try:
            rel_to = dest.relative_to(raiz).as_posix()
        except ValueError:
            return Resultado.rechazo(f"{to}: destino fuera del vault.")
        if not dest.exists():
            return Resultado.rechazo(f"{rel_to}: el destino no existe en el vault.")
        hacia = f"{rel_to}#{ancla}" if sep else rel_to

    texto = archivo.leer(ruta)
    nuevo, cantidad = link.reparar(texto, rel, target, hacia=hacia, roto=broken)
    if cantidad == 0:
        return Resultado.rechazo(f"{rel}: no encontré ningún link a {target!r}.")
    archivo.escribir(ruta, nuevo, conservar_fecha=True)
    if broken:
        return Resultado.hecho(
            f"{rel}: {cantidad} link(s) a {target!r} marcado(s) como (link roto)."
        )
    return Resultado.hecho(f"{rel}: {cantidad} link(s) a {target!r} redirigido(s) a {hacia}.")


def fix_todo(vault: Path, *, now: datetime) -> Resultado:
    """Repara `PENDIENTES.md` y `AHORA.md`.

    Quita de `AHORA.md` los registros que abrieron
    un pendiente cerrado el mismo día: queda solo el cierre. Después regenera
    lo que se deriva. Una segunda corrida no cambia nada.
    """
    from tuku import regenerate, todo_core
    from tuku.config import archivo_vault

    ruta = archivo_vault(vault, "AHORA.md")
    texto = archivo.leer(ruta)
    quitados = todo_core.cerrados_el_mismo_dia(texto)
    if not quitados:
        return Resultado.hecho("fix todo: nada que reparar.")
    archivo.escribir(ruta, todo_core.quitar_aperturas_cerradas(texto))
    regenerate.rehacer(vault, ["AHORA.md"], hoy=now.date())
    return Resultado.hecho(
        "\n".join(
            [
                *(f"AHORA.md: quitado el que abrió {a.cuerpo!r} ({a.dia})." for a in quitados),
                f"fix todo: {len(quitados)} registro(s) quitado(s).",
            ]
        )
    )


TEMAS: dict[str, Callable[[Path, datetime], Resultado]] = {
    "link": lambda vault, now: fix_link(vault),
    "todo": lambda vault, now: fix_todo(vault, now=now),
}


def _huellas(vault: Path) -> dict[str, str]:
    """El contenido de cada `.md` del vault, resumido, para ver qué cambió."""
    return {
        rel: hashlib.sha256(archivo.leer(vault / rel).encode()).hexdigest()
        for rel in archivos_md(vault)
    }


def ciclo(vault: Path, *, now: datetime, comandos: frozenset[str] | None = None) -> Resultado:
    """Aplica todos los `fix`, corre `doctor` y devuelve lo que queda para un agente.

    Es el comando de un cron: `tuku fix` sin tema. Un `fix` que no puede correr
    (falta `AHORA.md` o `PENDIENTES.md`) se salta, porque ese hallazgo es del
    doctor. Lo que `tuku` reparó va en una línea con los archivos que cambió; lo
    demás es la salida del doctor, tal cual. Sano y sin cambios, es una línea.
    """
    from tuku import doctor

    antes = _huellas(vault)
    TEMAS["link"](vault, now)
    if (vault / "AHORA.md").is_file() and (vault / "PENDIENTES.md").is_file():
        TEMAS["todo"](vault, now)
    despues = _huellas(vault)
    cambiados = sorted(r for r, h in despues.items() if antes.get(r) != h)

    revision = doctor.revisar_vault(vault, comandos=comandos, hoy=now.date())
    lineas = [f"tuku fix: reparó {', '.join(cambiados)}."] if cambiados else []
    lineas.append(revision.mensaje)
    texto = "\n".join(lineas)
    return Resultado.hecho(texto) if revision.ok else Resultado.rechazo(texto, error=False)


def corregir(vault: Path, tema: str, *, now: datetime) -> Resultado:
    """Aplica el `fix` de un tema. Los temas son los de `doctor.TEMAS`."""
    return TEMAS[tema](vault, now)
