"""tuku todo open / tuku todo close: las dos consecuencias deterministas.

`**Pendiente:** ~~texto~~ explicación` cierra (`spec/bitacora.md`). El cuerpo es
el mismo texto en la fila de `PENDIENTES.md` y en el registro de cierre. **Abrir
es copiar a la tabla, cerrar es encontrar y borrar.** Ninguna de las dos
interpreta nada, y por eso este paso no necesita LLM.

`PENDIENTES.md` es fuente de verdad y no se regenera desde las bitácoras
(`spec/pendientes.md`, regla 7): un reconciliador borraría los pendientes
abiertos en semanas ya archivadas que `AHORA.md` ya no menciona. La idempotencia
se paga a mano: abrir comprueba que la fila no esté, cerrar que la pareja exista.

El archivo es **una sola tabla**, `| Horizonte | Vence | Creado | Autor | Ámbito | Detalle |`.
El horizonte y la fecha son columnas y no estructura: bajar de escalón o agendar
mueve o edita una fila, y nunca crea ni destruye secciones.

**Qué lee y escribe:** las funciones de este módulo solo tocan `PENDIENTES.md`,
que es la fuente de verdad. `abrir_en_vault` escribe la fila y regenera las dos
vistas derivadas, la ventana de `AHORA.md` y `ambitos/RESUMEN-AMBITOS.md`,
llamando a `tuku.regenerate`; no escribe registro en `AHORA.md`. `cerrar_en_vault`
escribe el registro de cierre en `AHORA.md`, borra la fila y regenera lo mismo.
Con `--no-regenerate` no rehace las vistas y el lote regenera una sola vez al final.
**A mano:** agregar la fila con su horizonte, o borrarla al cerrarlo, y copiar
el pendiente en la ventana de `AHORA.md` y en el callout de su ámbito.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
from pathlib import Path

from tuku import archive, archivo, link
from tuku import scope_tree as ambitos
from tuku.config import (
    ambito_por_defecto,
    archivo_vault,
    escalera,
    leer_config,
    leer_preferencias,
    semanas_de_archivo,
)
from tuku.entry import componer
from tuku.plan import Change, State, apply
from tuku.resultado import Resultado
from tuku.todo_core import (
    ABRE as ABRE,
)
from tuku.todo_core import (
    CABECERA as CABECERA,
)
from tuku.todo_core import (
    CIERRA as CIERRA,
)
from tuku.todo_core import (
    CON_FECHA as CON_FECHA,
)
from tuku.todo_core import (
    DIAS_PRIMER_ESCALON as DIAS_PRIMER_ESCALON,
)
from tuku.todo_core import (
    DIAS_SEGUNDO_ESCALON as DIAS_SEGUNDO_ESCALON,
)
from tuku.todo_core import (
    ESCALERA as ESCALERA,
)
from tuku.todo_core import (
    ConsecuenciaPendiente as ConsecuenciaPendiente,
)
from tuku.todo_core import (
    DeleteResult as DeleteResult,
)
from tuku.todo_core import (
    Fila as Fila,
)
from tuku.todo_core import (
    Marca as Marca,
)
from tuku.todo_core import (
    SinTabla as SinTabla,
)
from tuku.todo_core import (
    UpdateResult as UpdateResult,
)
from tuku.todo_core import (
    abrir as abrir,
)
from tuku.todo_core import (
    actualizar as actualizar,
)
from tuku.todo_core import (
    atrasada as atrasada,
)
from tuku.todo_core import (
    cambiar_ambito as cambiar_ambito,
)
from tuku.todo_core import (
    canonico as canonico,
)
from tuku.todo_core import (
    canonizar as canonizar,
)
from tuku.todo_core import (
    cerrar as cerrar,
)
from tuku.todo_core import (
    cierre as cierre,
)
from tuku.todo_core import (
    clave as clave,
)
from tuku.todo_core import (
    comando_de as comando_de,
)
from tuku.todo_core import (
    cuerpos as cuerpos,
)
from tuku.todo_core import (
    delete_row as delete_row,
)
from tuku.todo_core import (
    duplicados as duplicados,
)
from tuku.todo_core import (
    escalera_de as escalera_de,
)
from tuku.todo_core import (
    filas as filas,
)
from tuku.todo_core import (
    horizontes as horizontes,
)
from tuku.todo_core import (
    lint as lint,
)
from tuku.todo_core import (
    parsear as parsear,
)
from tuku.todo_core import (
    plazo as plazo,
)
from tuku.todo_core import (
    prefijo_de_marca as prefijo_de_marca,
)
from tuku.todo_core import (
    reemplazar_cuerpo as reemplazar_cuerpo,
)
from tuku.todo_core import (
    sin_consecuencia as sin_consecuencia,
)
from tuku.todo_core import (
    slug as slug,
)


def avisos_de_plazo(
    due: str, day: date | None, hour: str | None, now: datetime
) -> tuple[str, ...]:
    """Lo raro de un vencimiento, que no lo impide: ya pasó, o es anterior a la promesa.

    Registrar algo que ya venció es legítimo ("se me pasó pagar la luz"), y
    estar atrasado se calcula (`spec/pendientes.md`): el pendiente se abre y el
    comando alerta.
    """
    if not due:
        return ()
    dia, _, h = due.partition(" ")
    vence = datetime.fromisoformat(f"{dia} {h or '23:59'}")
    promesa = link.hhmm(hour) if hour else now.strftime("%H:%M")
    prometido = datetime.fromisoformat(f"{(day or now.date()).isoformat()} {promesa}")
    if (day or hour) and vence < prometido:
        return (f"vence el {due}, antes de {prometido:%Y-%m-%d %H:%M}, cuando se promete.",)
    if vence < now:
        return (f"vence el {due}, que ya pasó: el pendiente nace atrasado.",)
    return ()


def is_registered(
    logbook: str,
    mark: Marca,
    *,
    day: date | None = None,
    today: date | None = None,
) -> bool:
    """Whether `logbook` already has a record with this mark and body.

    When `day` is given, only checks that day so recurring pendings (cadences)
    closed on an earlier date still record their new closure on `day`.
    """
    if day is None:
        return any(
            (m := parsear(line)) is not None
            and m.marca == mark.marca
            and clave(m.cuerpo) == clave(mark.cuerpo)
            for line in logbook.splitlines()
        )
    from tuku.ahora import dias

    fechas = {i: fecha for i, _, fecha in dias(logbook, today)}
    actual: date | None = None
    for i, line in enumerate(logbook.splitlines()):
        if i in fechas:
            actual = fechas[i]
        if actual != day:
            continue
        if (
            (m := parsear(line)) is not None
            and m.marca == mark.marca
            and clave(m.cuerpo) == clave(mark.cuerpo)
        ):
            return True
    return False


def plan_open(
    state: State,
    *,
    body: str,
    scope: str | None,
    horizon: str | None,
    due: str,
    day: date | None,
    hour: str | None,
    now: datetime,
    batch: bool = False,
) -> Change | Resultado:
    """The change of `tuku todo open`: the row in `PENDIENTES.md`, or the rejection.

    Opening writes no logbook record: the row is the only place the pending
    item is born, and the views regenerate from it. With `batch=True`, only
    writes the row, skipping the view regeneration.
    """
    if day is not None and day > now.date():
        return Resultado.rechazo(
            f"el {day.isoformat()} todavía no llega: `--at` es cuándo se prometió. "
            f"Para que venza ese día: --due {day.isoformat()}"
        )
    limpio_scope = None
    if scope is not None:
        resolved = ambitos.resolve_scope(state.tree, scope)
        if isinstance(resolved, Resultado):
            return resolved
        limpio_scope = resolved
    marca = Marca(ABRE, limpio_scope, body.strip())
    escalera = escalera_de(state.horizons)
    horizon = CON_FECHA if due else canonico(horizon or escalera[0], escalera)

    if day is None:
        created: date | datetime | str = (
            f"{now.date().isoformat()} {link.hhmm(hour)}" if hour else now
        )
    elif hour is not None:
        created = f"{day.isoformat()} {link.hhmm(hour)}"
    else:
        created = day

    rows = abrir(
        state.todo,
        marca,
        horizon=horizon,
        due=due,
        created=created,
        escalera=escalera,
        rutas=state.tree.paths,
        autor=state.author,
    )
    if batch:
        return Change(
            {"PENDIENTES.md": rows},
            f"pendiente abierto en «{horizon}»: {marca.cuerpo}",
            warnings=avisos_de_plazo(due, day, hour, now),
            regenerate=(),
        )

    return Change(
        {"PENDIENTES.md": rows},
        f"pendiente abierto en «{horizon}»: {marca.cuerpo}",
        warnings=avisos_de_plazo(due, day, hour, now),
        regenerate=("AHORA.md", "PENDIENTES.md"),
    )


def abrir_en_vault(
    vault: Path,
    *,
    body: str,
    scope: str | None = None,
    horizon: str | None = None,
    due: str = "",
    regenerar: bool = True,
    batch: bool = False,
    day: date | None = None,
    hour: str | None = None,
    now: datetime,
) -> Resultado:
    """Abre un pendiente: escribe la fila en `PENDIENTES.md` y regenera las vistas.

    Recibe los campos, no la línea del registro: abrir **es** el pendiente, y la
    marca la lleva implícita el verbo. Es la única vía: `tuku entry create` rechaza
    un `**Pendiente:**` y manda acá. No escribe registro en `AHORA.md`: el
    pendiente nace solo como fila, y el «cuándo se abrió» queda en la columna
    `Creado`.

    Regenerar es parte de abrir: si la vista quedara para un segundo comando, el
    pendiente existiría sin aparecer en su día, que es la falla silenciosa que
    `spec/pendientes.md` persigue. `regenerar=False` es la escotilla del lote,
    que regenera una sola vez al final. Con `batch=True`, además omite regenerar
    las vistas.

    `day` y `hour` son cuándo se prometió y `due`, para cuándo es, como se
    escribe en la columna `Vence`: `AAAA-MM-DD` o `AAAA-MM-DD HH:MM`
    (`spec/pendientes.md`). Un `day` posterior a HOY (el de `now`) se rechaza: el
    registro de algo que todavía no se dijo no existe, y la fecha del pendiente va
    en `due`. `Creado` lleva el día de `--at` (`now` si falta) y no se modifica
    después. Con `due`, el horizonte es `con fecha`; sin ninguno de los dos, el
    primer escalón del autor. La decisión es de `plan_open`.
    """
    if not batch:
        archive.archivar_en_vault(vault, now.date())
    cfg = leer_config(vault)
    state = State(
        ambitos.read_tree(vault),
        todo=archivo.leer(archivo_vault(vault, "PENDIENTES.md")),
        horizons=tuple(cfg.horizontes),
        author=leer_preferencias(vault).autor or "",
    )
    plan = plan_open(
        state,
        body=body,
        scope=scope,
        horizon=horizon,
        due=due,
        day=day,
        hour=hour,
        now=now,
        batch=batch,
    )
    return apply(
        vault,
        plan,
        skip=() if (regenerar and not batch) else ("todo",),
        today=now.date(),
    )


def plan_close(
    state: State,
    *,
    body: str,
    scope: str | None,
    day: date | None,
    hour: str | None,
    now: datetime,
    reason: str = "",
) -> Change | Resultado:
    """The change of `tuku todo close`: the closing record and the row, or a rejection."""
    if scope:
        resolved = ambitos.resolve_scope(state.tree, scope)
        if isinstance(resolved, Resultado):
            return resolved
        scope = resolved
    marca = Marca(CIERRA, None, body.strip(), reason.strip())
    found = next(
        (f.ambito for f in filas(state.todo) if clave(f.cuerpo) == clave(marca.cuerpo)), None
    )

    if scope is None and found is None and state.default_scope:
        resolved = ambitos.resolve_scope(state.tree, state.default_scope)
        if isinstance(resolved, Resultado):
            return resolved
        scope = resolved

    rows, paired = cerrar(state.todo, marca)

    logbook = state.logbook
    extra: Mapping[str, str] = {}
    when = day or now.date()
    donde = archive.text_for(
        logbook, state.history, day=when, today=now.date(), weeks=state.weeks
    )
    # Without an open row there is no new occurrence: any day counts as recorded.
    if not is_registered(donde, marca, day=when if paired else None, today=now.date()):
        linea = componer(
            hora=hour or ("" if day is not None else now.strftime("%H:%M")),
            scope=scope if scope is not None else found,
            body=cierre(marca.cuerpo, marca.explicacion),
            rutas=state.tree.paths,
        )
        placed = archive.stamp(
            logbook, state.history, [linea], day=when, today=now.date(), weeks=state.weeks
        )
        if isinstance(placed, Resultado):
            return placed
        logbook, extra = placed.logbook, placed.extra

    files = {"AHORA.md": logbook, "PENDIENTES.md": rows, **extra}
    regenerate = ("AHORA.md", "PENDIENTES.md", *((f"{archive.LOGBOOK_DIR}/",) if extra else ()))
    if not paired:
        return Change(
            files,
            f"cierre escrito: {marca.cuerpo}",
            warnings=(
                f"no había ningún pendiente abierto con el cuerpo {marca.cuerpo!r}, "
                f"así que no se borró nada. Si esperabas cerrarlo, revisa que el texto "
                f"coincida palabra por palabra.",
            ),
            regenerate=regenerate,
        )
    return Change(files, f"pendiente cerrado: {marca.cuerpo}", regenerate=regenerate)


def cerrar_en_vault(
    vault: Path,
    *,
    body: str,
    regenerar: bool = True,
    day: date | None = None,
    hour: str | None = None,
    scope: str | None = None,
    reason: str = "",
    now: datetime,
) -> Resultado:
    """Cierra un pendiente por su cuerpo, estampando su huella en la bitácora.

    Un cierre sin pareja **no es un fallo**: es el caso normal del día uno.
    Se reporta, el registro queda escrito y `PENDIENTES.md`
    no se toca, porque inventar el pendiente que falta dejaría el archivo
    mintiendo.

    **El cierre cae en el ámbito donde estaba el pendiente.** Sin `scope`, el
    registro toma el de la fila que cierra; solo si la fila no tiene, el
    `scope_default` de la config. Con `scope`, manda `scope`. La decisión es de
    `plan_close`.
    """
    archive.archivar_en_vault(vault, now.date())
    state = State(
        ambitos.read_tree(vault),
        logbook=archivo.leer(archivo_vault(vault, "AHORA.md")),
        todo=archivo.leer(archivo_vault(vault, "PENDIENTES.md")),
        default_scope=ambito_por_defecto(vault),
        history=archive.read_history(vault),
        weeks=semanas_de_archivo(vault),
    )
    plan = plan_close(state, body=body, scope=scope, day=day, hour=hour, now=now, reason=reason)
    return apply(vault, plan, skip=() if regenerar else ("todo",), today=now.date())


def plan_update(
    state: State,
    *,
    texto: str,
    scope: str | None,
    horizon: str | None,
    due: str,
    now: datetime,
) -> Change | Resultado:
    """The change of `tuku todo update`: updated row in `PENDIENTES.md`, or a rejection."""
    if not due and horizon is None and scope is None:
        return Resultado.rechazo("indica qué cambiar: --due, --horizon o --scope.")
    if due and horizon is not None:
        return Resultado.rechazo("indica --due o --horizon, no ambos.")
    limpio_scope = None
    if scope is not None:
        resolved = ambitos.resolve_scope(state.tree, scope)
        if isinstance(resolved, Resultado):
            return resolved
        limpio_scope = resolved

    res = actualizar(
        state.todo,
        texto,
        horizon=horizon,
        due=due or None,
        ambito=limpio_scope,
        escalera=escalera_de(state.horizons),
        rutas=state.tree.paths,
    )
    if res.row is None:
        if not res.matches:
            return Resultado.rechazo(
                f"no encontré ningún pendiente que coincida con {texto!r}. "
                "Revisa los pendientes abiertos con `tuku context todo`."
            )
        candidatos = "; ".join(repr(f.cuerpo) for f in res.matches)
        return Resultado.rechazo(
            f"{texto!r} coincide con {len(res.matches)} pendientes ({candidatos}). "
            "Pasa un fragmento más específico o el texto completo."
        )

    fila = res.row
    destino = f"{fila.horizonte} ({fila.vence})" if fila.vence else fila.horizonte
    avisos = avisos_de_plazo(due, None, None, now) if due else ()
    return Change(
        {"PENDIENTES.md": res.text},
        f"pendiente actualizado en «{destino}»: {fila.cuerpo}",
        warnings=avisos,
        regenerate=("PENDIENTES.md",),
    )


def actualizar_en_vault(
    vault: Path,
    *,
    texto: str,
    scope: str | None = None,
    horizon: str | None = None,
    due: str = "",
    regenerar: bool = True,
    now: datetime,
) -> Resultado:
    """Update a pending item's due date, horizon, or scope and regenerate todo views."""
    cfg = leer_config(vault)
    state = State(
        ambitos.read_tree(vault),
        todo=archivo.leer(archivo_vault(vault, "PENDIENTES.md")),
        horizons=tuple(cfg.horizontes),
    )
    plan = plan_update(
        state,
        texto=texto,
        scope=scope,
        horizon=horizon,
        due=due,
        now=now,
    )
    return apply(vault, plan, skip=() if regenerar else ("todo",), today=now.date())


def plan_delete(state: State, *, texto: str) -> Change | Resultado:
    """The change of `tuku todo delete`: remove one row from `PENDIENTES.md` without logging."""
    res = delete_row(state.todo, texto)
    if res.row is None:
        if not res.matches:
            return Resultado.rechazo(
                f"no encontré ningún pendiente que coincida con {texto!r}. "
                "Revisa los pendientes abiertos con `tuku context todo`."
            )
        candidatos = "; ".join(repr(f.cuerpo) for f in res.matches)
        return Resultado.rechazo(
            f"{texto!r} coincide con {len(res.matches)} pendientes ({candidatos}). "
            "Pasa un fragmento más específico o el texto completo."
        )
    return Change(
        {"PENDIENTES.md": res.text},
        f"pendiente eliminado: {res.row.cuerpo}",
        regenerate=("PENDIENTES.md",),
    )


def delete_in_vault(
    vault: Path,
    *,
    texto: str,
    regenerar: bool = True,
    now: datetime,
) -> Resultado:
    """Delete a pending item from `PENDIENTES.md` without writing to `AHORA.md`."""
    state = State(
        ambitos.read_tree(vault),
        todo=archivo.leer(archivo_vault(vault, "PENDIENTES.md")),
    )
    plan = plan_delete(state, texto=texto)
    return apply(vault, plan, skip=() if regenerar else ("todo",), today=now.date())


def hallazgos_del_vault(vault: Path, hoy: date | None = None) -> tuple[list[str], list[str]]:
    """`lint` sobre el vault: lee los archivos y calcula las vistas esperadas.

    Devuelve `(errores, avisos)`. Un bloque de pendientes de `AHORA.md` que era el
    correcto cuando se escribió y quedó atrás por el calendario (pasó un día sin
    escribir) es un aviso: `tuku regenerate todo` lo rehace.
    """
    from tuku import ahora as ahora_mod
    from tuku import regenerate, scope_tree
    from tuku.config import archivo_vault, formato_fecha, ventana_de_dias

    pendientes = archivo.leer(archivo_vault(vault, "PENDIENTES.md"))
    ahora_path = vault / "AHORA.md"
    ahora = archivo.leer(ahora_path) if ahora_path.is_file() else None
    vistas: dict[str, tuple[str | None, str]] = {}
    avisos: list[str] = []
    if ahora is not None:
        texto = ahora
        rutas = scope_tree.rutas(vault)
        meta = regenerate.vault_scope_meta(vault)
        reportes = regenerate.vault_reportes(vault)
        ventana = ventana_de_dias(vault)
        formato = formato_fecha(vault)

        def esperada(dia: date | None) -> str:
            return regenerate.vistas_en_ahora(
                texto,
                pendientes,
                rutas,
                escalera(vault),
                hoy=dia,
                ventana=ventana,
                formato=formato,
                metadata=meta,
                reportes=reportes,
            )

        correcta = esperada(hoy)
        if hoy is not None and correcta != ahora:
            # Atrasada solo por el calendario: es la vista exacta de algún día
            # anterior, el de la última vez que se escribió.
            previos = sorted(
                {d for _, _, d in ahora_mod.dias(ahora, hoy) if d is not None and d < hoy},
                reverse=True,
            )
            if any(esperada(d) == ahora for d in previos):
                avisos.append(
                    "AHORA.md: aviso: el bloque de pendientes quedó atrás por el calendario. "
                    "Corre `tuku regenerate todo`."
                )
                correcta = ahora
        vistas["AHORA.md"] = (ahora, correcta)
    ambitos_path = vault / regenerate.ARCHIVO_AMBITOS
    vistas[regenerate.ARCHIVO_AMBITOS.as_posix()] = (
        archivo.leer(ambitos_path) if ambitos_path.is_file() else None,
        regenerate.documento_del_vault(vault, pendientes),
    )
    return lint(pendientes, ahora, vistas=vistas, hoy=hoy), avisos
