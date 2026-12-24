"""`entry update` y `entry move`: ubican por fragmento el último registro que calza."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import entry, init, scope, todo

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
DIA = date(2026, 8, 11)

TRES = """---
from: 2026-08-10
to: 2026-08-16
---

# Plan

- un punto del plan que no es registro

# Actividad diaria

## Martes 11 de agosto

- [personal](ambitos/personal/personal.md): recordé la reunión con Ximena
- [personal](ambitos/personal/personal.md): (07:00) llamé a Rodolfo por el presupuesto
- [personal](ambitos/personal/personal.md): (07:00) **señal**: el Colegio pagó tarde
- [personal](ambitos/personal/personal.md): (07:00) llamé a Rodolfo por la cotización
"""


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO)
    scope.crear(v, "colegio-los-robles")
    return v


def _ahora(vault: Path) -> str:
    return (vault / "AHORA.md").read_text(encoding="utf-8")


def _abrir_pendiente(
    vault: Path,
    *,
    cuerpo: str,
    scope: str = "personal",
    hora: str = "09:00",
    day: date = DIA,
) -> None:
    """Escribe a mano el registro y la fila de un pendiente, como quedaban antes.

    `tuku todo open` ya no escribe el registro en `AHORA.md`; acá se recrea a
    mano para probar `entry update`/`move`/`merge`, que corrigen ese registro.
    """
    from tuku import todo_core
    from tuku.ahora import encabezado_de

    ambito = f"[{scope}](ambitos/{scope}/{scope}.md)"
    ahora = vault / "AHORA.md"
    texto = ahora.read_text(encoding="utf-8").rstrip()
    encabezado = encabezado_de(day)
    if encabezado not in texto:
        texto = f"{texto}\n\n{encabezado}"
    linea = f"- {ambito}: ({hora}) **Pendiente:** {cuerpo}\n"
    ahora.write_text(f"{texto}\n{linea}", encoding="utf-8")

    pendientes = vault / "PENDIENTES.md"
    pendientes.write_text(
        todo_core.abrir(
            pendientes.read_text(encoding="utf-8"),
            todo_core.Marca(todo_core.ABRE, scope, cuerpo),
            created=day,
        ),
        encoding="utf-8",
    )


def test_lee_los_registros_y_ubica_el_mas_reciente_que_calza_sin_mayusculas_ni_tildes() -> None:
    lista = entry.registros(TRES)
    assert [(r.hora, r.cuerpo[:6]) for r in lista] == [
        ("", "record"),
        ("07:00", "llamé "),
        ("07:00", "**seña"),
        ("07:00", "llamé "),
    ]
    assert {r.dia for r in lista} == {"Martes 11 de agosto"}
    assert lista[1].ambito == "personal"

    r = entry.ubicar(TRES, "llame a RODOLFO")
    assert r is not None and r.cuerpo.endswith("el presupuesto")
    r = entry.ubicar(TRES, "rodolfo por la cotizacion")
    assert r is not None and r.cuerpo.endswith("la cotización")
    assert entry.ubicar(TRES, "Rodolfo", hora="08:00") is None
    assert entry.ubicar(TRES, "Rodolfo", dia="Miércoles 12 de agosto") is None
    assert entry.ubicar(TRES, "punto del plan") is None


def test_update_corrige_el_registro_mas_reciente_la_fila_y_conserva_la_marca(
    vault: Path,
) -> None:
    _abrir_pendiente(vault, cuerpo="enviar la cotización")
    r = entry.actualizar_en_vault(
        vault, match="cotización", body="**Pendiente:** enviar el presupuesto"
    )
    assert r.ok and "su fila en PENDIENTES.md" in r.mensaje
    assert "personal.md): (09:00) **Pendiente:** enviar el presupuesto" in _ahora(vault)
    assert todo.cuerpos((vault / "PENDIENTES.md").read_text(encoding="utf-8")) == [
        "enviar el presupuesto"
    ]

    otra = entry.actualizar_en_vault(
        vault, match="presupuesto", body="**Pendiente:** enviar el presupuesto"
    )
    assert otra.ok and "ya decía eso" in otra.mensaje

    _abrir_pendiente(vault, cuerpo="llamar a la administradora")
    r = entry.actualizar_en_vault(vault, match="administradora", body="llamar por el reajuste")
    assert r.ok
    assert "personal.md): (09:00) **Pendiente:** llamar por el reajuste" in _ahora(vault)
    assert sorted(todo.cuerpos((vault / "PENDIENTES.md").read_text(encoding="utf-8"))) == [
        "enviar el presupuesto",
        "llamar por el reajuste",
    ]
    assert entry.actualizar_en_vault(vault, match="reajuste", body="llamar por el reajuste").ok

    con_link = "avisar a [Carmen](notas/carmen.md) de los GGCC"
    _abrir_pendiente(vault, cuerpo=con_link, hora="14:20")
    pendientes = vault / "PENDIENTES.md"
    pendientes.write_text(
        pendientes.read_text(encoding="utf-8").replace(con_link, "avisar a Carmen de los GGCC"),
        encoding="utf-8",
    )
    r = entry.actualizar_en_vault(
        vault, match="GGCC", body="**Pendiente:** avisar a Carmen de los GGCC hoy"
    )
    assert "su fila en PENDIENTES.md" in r.mensaje, (
        "la fila se encuentra aunque difieran los links"
    )
    assert "avisar a Carmen de los GGCC hoy" in todo.cuerpos(
        pendientes.read_text(encoding="utf-8")
    )


def test_update_rechaza_sin_registro_que_calce(vault: Path) -> None:
    antes = _ahora(vault)
    r = entry.actualizar_en_vault(vault, match="nada de esto", body="x")
    assert not r.ok and "ningún registro de AHORA.md contiene «nada de esto»" in r.mensaje
    r = entry.actualizar_en_vault(vault, match="x", body="y", day=date(2026, 7, 6))
    assert not r.ok and "ningún registro de AHORA.md del Lunes 6 de julio" in r.mensaje
    assert _ahora(vault) == antes


def test_update_corrige_un_registro_de_una_bitacora_con_cualquiera_de_los_dos_nombres(
    vault: Path,
) -> None:
    (vault / "reportes" / "bitacoras").mkdir(parents=True, exist_ok=True)
    nueva = vault / "reportes" / "bitacoras" / "bitacora-20260803-20260809.md"
    vieja = vault / "reportes" / "bitacoras" / "bitacora-2026-07-27-2026-08-02-semana.md"
    for ruta, desde, hasta, dia in (
        (nueva, "2026-08-03", "2026-08-09", "Miércoles 5 de agosto"),
        (vieja, "2026-07-27", "2026-08-02", "Miércoles 29 de julio"),
    ):
        ruta.write_text(
            f"---\ntype: Logbook\nstatus: stable\nfrom: {desde}\nto: {hasta}\n---\n\n"
            f"## {dia}\n\n- (10:00) hablé con don Rodolfo\n",
            encoding="utf-8",
        )
    antes = _ahora(vault)
    for ruta, fecha in ((nueva, date(2026, 8, 5)), (vieja, date(2026, 7, 29))):
        r = entry.actualizar_en_vault(
            vault,
            match="Rodolfo",
            body="hablé con [don Rodolfo](notas/rodolfo.md)",
            day=fecha,
            now=AHORA,
        )
        assert r.ok, r.mensaje
        assert "- (10:00) hablé con [don Rodolfo](../../notas/rodolfo.md)" in ruta.read_text(
            encoding="utf-8"
        )
    assert _ahora(vault) == antes


def test_move_cambia_el_ambito_y_la_fila_del_pendiente_abierto(vault: Path) -> None:
    _abrir_pendiente(vault, cuerpo="enviar la cotización")
    r = entry.mover_en_vault(vault, match="cotización", scope="colegio-los-robles")
    assert r.ok and "su fila en PENDIENTES.md" in r.mensaje
    assert (
        "- [colegio-los-robles](ambitos/colegio-los-robles/colegio-los-robles.md): (09:00) "
        "**Pendiente:** enviar la cotización"
    ) in _ahora(vault)
    fila = todo.filas((vault / "PENDIENTES.md").read_text(encoding="utf-8"))[0]
    assert fila.ambito == "colegio-los-robles"

    otra = entry.mover_en_vault(vault, match="cotización", scope="colegio-los-robles")
    assert otra.ok and "ya era de colegio-los-robles" in otra.mensaje


def test_move_llega_a_un_ciclo_cerrado_con_la_ruta_desde_bitacoras(vault: Path) -> None:
    (vault / "reportes" / "bitacoras").mkdir(parents=True, exist_ok=True)
    cerrada = vault / "reportes" / "bitacoras" / "bitacora-2026-08-03-2026-08-09.md"
    cerrada.write_text(
        "---\ntype: Logbook\nstatus: stable\nfrom: 2026-08-03\nto: 2026-08-09\n---\n\n"
        "## Miércoles 5 de agosto\n\n- [personal](../../ambitos/personal/personal.md): (10:00) "
        "hablé con don Rodolfo\n",
        encoding="utf-8",
    )
    r = entry.mover_en_vault(
        vault, match="don Rodolfo", scope="colegio-los-robles", day=date(2026, 8, 5)
    )
    assert r.ok
    assert (
        "- [colegio-los-robles](../../ambitos/colegio-los-robles/colegio-los-robles.md): "
        "(10:00) "
        "hablé con don Rodolfo"
    ) in cerrada.read_text(encoding="utf-8")


def test_move_rechaza_un_ambito_que_no_existe_y_un_dia_sin_ciclo(vault: Path) -> None:
    assert not entry.mover_en_vault(vault, match="x", scope="no-existe").ok
    r = entry.mover_en_vault(vault, match="x", scope="personal", day=date(2026, 7, 6))
    assert not r.ok and "ni AHORA.md ni ninguna bitácora" in r.mensaje


def _add(v: Path, cuerpo: str, hora: str, ambito: str = "faena") -> None:
    entry.add_al_vault(v, body=cuerpo, scope=ambito, day=AHORA.date(), hour=hora, now=AHORA)


def _vault_faena(tmp_path: Path) -> Path:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    scope.crear(v, "faena")
    return v


def test_merge_combina_en_un_registro_con_el_rango_de_horas(tmp_path: Path) -> None:
    v = _vault_faena(tmp_path)
    _add(v, "armé el informe", "09:10")
    _add(v, "revisé el informe", "11:40")
    _add(v, "envié el informe", "10:05")
    r = entry.combinar_en_vault(
        v,
        matches=["armé", "revisé", "envié"],
        body="Armé, revisé y envié el informe.",
        now=AHORA,
    )
    assert r.ok, r.mensaje
    lineas = [x for x in _ahora(v).splitlines() if "informe" in x]
    assert len(lineas) == 1
    assert "(09:10-11:40) Armé, revisé y envié el informe." in lineas[0]
    assert "[faena]" in lineas[0], "conserva el ámbito"
    assert entry.ubicar(_ahora(v), "envié el informe", hora="09:10-11:40") is not None


def test_merge_rechaza_ambitos_distintos_pendientes_abiertos_y_fragmentos_ambiguos(
    tmp_path: Path,
) -> None:
    v = _vault_faena(tmp_path)
    scope.crear(v, "casa")
    _add(v, "pinté la reja", "09:00")
    _add(v, "pinté la puerta", "09:30", "casa")
    r = entry.combinar_en_vault(v, matches=["reja", "puerta"], body="pinté", now=AHORA)
    assert not r.ok and "ámbitos distintos" in r.mensaje

    _abrir_pendiente(v, cuerpo="comprar pintura", scope="faena", hora="10:00", day=AHORA.date())
    r = entry.combinar_en_vault(v, matches=["reja", "comprar pintura"], body="x", now=AHORA)
    assert not r.ok and "pendiente abierto" in r.mensaje

    _add(v, "pinté el techo", "12:00")
    r = entry.combinar_en_vault(v, matches=["pinté", "techo"], body="x", now=AHORA)
    assert not r.ok and "calza con" in r.mensaje, "un fragmento ambiguo no se adivina"
    r = entry.combinar_en_vault(v, matches=["reja"], body="x", now=AHORA)
    assert not r.ok and "al menos dos" in r.mensaje
    r = entry.combinar_en_vault(v, matches=["reja", "reja"], body="x", now=AHORA)
    assert not r.ok and "el mismo registro" in r.mensaje
    r = entry.combinar_en_vault(
        v, matches=["reja", "techo"], body="**Pendiente:** x", now=AHORA
    )
    assert not r.ok and "no abre pendientes" in r.mensaje


def test_merge_acepta_un_pendiente_cerrado(tmp_path: Path) -> None:
    v = _vault_faena(tmp_path)
    todo.abrir_en_vault(
        v,
        body="comprar pintura",
        scope="faena",
        due="2026-08-14",
        day=AHORA.date(),
        hour="08:00",
        now=AHORA,
    )
    todo.cerrar_en_vault(
        v, body="comprar pintura", reason="la compré", day=AHORA.date(), hour="08:30", now=AHORA
    )
    _add(v, "fui a la ferretería", "08:45")
    r = entry.combinar_en_vault(
        v,
        matches=["comprar pintura", "ferretería"],
        body="Compré la pintura en la ferretería.",
        now=AHORA,
    )
    assert r.ok, r.mensaje
    assert "(08:30-08:45) Compré la pintura en la ferretería." in _ahora(v)
