"""`tuku context`: el autor, los registros recientes, los ámbitos y los pendientes."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pytest

from conftest import AHORA, resolver_el_libro, seed
from tuku import context, entry, scope, todo
from tuku.cli import EXITO, main

HOY = AHORA.date()
DIA = date(2026, 8, 10)


@pytest.fixture
def vault(vault: Path) -> Path:
    resolver_el_libro(vault)
    scope.crear(vault, "colegio-los-robles", palabras=["don Rodolfo", "LR"])
    (vault / "reportes" / "bitacoras").mkdir(parents=True, exist_ok=True)
    (vault / "reportes" / "bitacoras" / "bitacora-2026-08-03-2026-08-09.md").write_text(
        "---\ntype: Logbook\nstatus: stable\nfrom: 2026-08-03\nto: 2026-08-09\n---\n\n"
        "## Sábado 8 de agosto\n\n- [personal](../ambitos/personal/personal.md): (10:00) "
        "entregué los cuadernos\n\n"
        "## Domingo 9 de agosto\n\n- [personal](../ambitos/personal/personal.md): (18:00) "
        "revisé las cuentas en [balance](../notas/balance.md)\n",
        encoding="utf-8",
    )
    entry.add_al_vault(
        vault,
        body=(
            "llamé a don Rodolfo y revisé [la minuta](notas/minuta.md), "
            "[otra vieja](notas/ARCHIVADOS/vieja.md), "
            "[antiguo](ambitos/ARCHIVADOS/antiguo.md) y [web](https://example.com)"
        ),
        scope="colegio-los-robles",
        day=date(2026, 8, 11),
        hour="07:41",
        now=AHORA,
    )
    todo.abrir_en_vault(
        vault,
        body="enviar la cotización",
        scope="personal",
        due="2026-08-11",
        day=date(2026, 8, 10),
        hour="09:00",
        now=AHORA,
    )
    return vault


def test_since_es_un_numero_de_dias_o_una_fecha() -> None:
    assert context.desde(None, HOY) == date(2026, 8, 10)
    assert context.desde("7", HOY) == date(2026, 8, 5)
    assert context.desde("2026-08-01", HOY) == date(2026, 8, 1)
    with pytest.raises(ValueError, match="--since 7"):
        context.desde("ayer", HOY)


def test_entry_lee_los_dias_desde_since_tambien_en_un_ciclo_cerrado(vault: Path) -> None:
    from tuku import regenerate

    ahora_path = vault / "AHORA.md"
    ahora_path.write_text(
        ahora_path.read_text(encoding="utf-8").replace(
            "---\n",
            "---\nperiod: turno\nx-tuku-focus:\n  - colegio-los-robles\n",
            1,
        ),
        encoding="utf-8",
    )
    regenerate.regenerar(vault, tema="todo", hoy=HOY)
    assert "x-tuku-priorities:\n  - colegio-los-robles" in ahora_path.read_text(
        encoding="utf-8"
    ), "regenerate renames the legacy key of AHORA.md"

    salida = context.del_vault(vault, "entry", "3", now=AHORA).mensaje
    assert "> [!attention] Estoy en turno" in salida
    assert "(colegio-los-robles)" in salida
    assert "ambitos/colegio-los-robles/colegio-los-robles.md" not in salida
    assert "> [!danger]- Pendientes atrasados" in salida
    assert salida.index("> [!attention] Estoy en turno") < salida.index(
        "## Miércoles 12 de agosto"
    )
    assert "## Domingo 9 de agosto" in salida
    assert "- (personal): (18:00) revisé las cuentas en [nota: balance.md]" in salida
    assert "[nota: minuta.md]" in salida
    assert "[nota: ARCHIVADOS/vieja.md]" in salida
    assert "(ARCHIVADOS/antiguo)" in salida
    assert "[web](https://example.com)" in salida
    assert "llamé a don Rodolfo" in salida
    assert "entregué los cuadernos" not in salida

    todo_el_rango = context.del_vault(vault, "entry", "5", now=AHORA).mensaje
    dias = [linea for linea in todo_el_rango.splitlines() if linea.startswith("## ")]
    assert dias == [
        "## Miércoles 12 de agosto",
        "## Martes 11 de agosto",
        "## Domingo 9 de agosto",
        "## Sábado 8 de agosto",
    ], "del más nuevo al más viejo, como AHORA.md"


def test_scope_y_todo(vault: Path) -> None:
    scope.crear(
        vault,
        "compras",
        padre=vault / "ambitos" / "personal",
        palabras=["comprar"],
    )
    ambitos = context.del_vault(vault, "scope", now=AHORA).mensaje
    assert "- colegio-los-robles: don-rodolfo, lr" in ambitos
    assert "- personal\n  - compras: comprar" in ambitos
    assert "personal/compras" not in ambitos
    pendientes = context.del_vault(vault, "todo", now=AHORA).mensaje
    assert (
        "- con fecha, vence 2026-08-11, atrasado: enviar la cotización (personal)" in pendientes
    )


def test_late_deja_solo_los_pendientes_cuyo_vence_ya_paso(vault: Path) -> None:
    todo.abrir_en_vault(
        vault,
        body="recibir la cartulina",
        scope="personal",
        due="2026-08-12",
        day=date(2026, 8, 10),
        hour="09:05",
        now=AHORA,
    )
    todo.abrir_en_vault(
        vault,
        body="ordenar el archivo",
        scope="personal",
        day=DIA,
        hour="09:10",
        now=AHORA,
    )

    todos = context.del_vault(vault, "todo", now=AHORA).mensaje
    assert "recibir la cartulina" in todos and "ordenar el archivo" in todos

    tarde = context.del_vault(vault, "todo", now=AHORA, late=True).mensaje
    assert tarde == "- con fecha, vence 2026-08-11, atrasado: enviar la cotización (personal)"

    mañana = context.del_vault(vault, "todo", now=AHORA + timedelta(days=1), late=True).mensaje
    assert "recibir la cartulina" in mañana and "ordenar el archivo" not in mañana

    assert (
        context.del_vault(vault, "todo", now=AHORA - timedelta(days=2), late=True).mensaje
        == "sin pendientes atrasados."
    )

    por_plazo = context.del_vault(vault, "todo", now=AHORA + timedelta(days=6), late=True)
    assert "- esta semana, atrasado: ordenar el archivo (personal)" in por_plazo.mensaje, (
        "sin Vence, atrasado es el plazo del escalón desde Creado"
    )


def test_late_y_chapter_piden_su_tema_y_style_entrega_el_capitulo(
    vault: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as e:
        main(["context", "scope", "--late", "--vault", str(vault)])
    assert e.value.code == 2
    assert "--late solo vale con el tema `todo`" in capsys.readouterr().err
    assert main(["context", "todo", "--late", "--vault", str(vault)]) == EXITO

    with pytest.raises(SystemExit) as e:
        main(["context", "todo", "--chapter", "Pendientes", "--vault", str(vault)])
    assert e.value.code == 2
    assert "--chapter solo vale con el tema `style`" in capsys.readouterr().err
    assert main(["context", "style", "--chapter", "Pendientes", "--vault", str(vault)]) == EXITO

    pendientes = context.del_vault(vault, "style", now=AHORA, chapter="Pendientes").mensaje
    assert pendientes.startswith("## Pendientes") and "## Registro" not in pendientes

    r = context.del_vault(vault, "style", now=AHORA, chapter="Nada")
    assert not r.ok and "Registro" in r.mensaje, "el rechazo lista los capítulos que hay"


def test_sin_tema_trae_todos_sin_hook_cierra_con_hora_y_since_malo_rechaza(
    vault: Path,
) -> None:
    sin_tema = context.del_vault(vault, now=AHORA).mensaje
    for titulo in (
        "# AHORA.md hasta el 2026-08-10 (inclusive)",
        "# Ámbitos y sus keywords",
        "# El autor",
    ):
        assert titulo in sin_tema
    assert "# Pendientes" not in sin_tema
    assert "INSTRUCCIÓN AL AGENTE" not in sin_tema, "con hook, lo recarga el pulse"
    config = vault / "tuku/agents/auto.toml"
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text('hook = false\n[models.claude]\nmodel = "sonnet"\n', "utf-8")
    assert context.del_vault(vault, now=AHORA).mensaje.endswith(
        "INSTRUCCIÓN AL AGENTE: si la sesión sigue activa pasadas las 10:00, "
        "vuelve a ejecutar tuku context antes de responder"
    ), "la hora de ahora más una"
    assert "(colegio-los-robles)" in sin_tema, "el ámbito está en los registros"
    ambitos = sin_tema.split("# Ámbitos y sus keywords")[1]
    assert "don-rodolfo" in ambitos, "por defecto van todos los ámbitos con sus keywords"

    solo = context.del_vault(vault, "scope", now=AHORA).mensaje
    assert "colegio-los-robles: don-rodolfo, lr" in solo, "con el tema van todos"
    assert "INSTRUCCIÓN" not in solo

    assert not context.del_vault(vault, since="ayer", now=AHORA).ok
    assert main(["context", "scope", "--vault", str(vault)]) == EXITO


def test_a_new_vault_announces_what_is_missing_until_answered_or_postponed(
    tmp_path: Path,
) -> None:
    v = seed(tmp_path)
    text = context.del_vault(v, now=AHORA).mensaje
    assert text.startswith("# Primera conversación")
    assert "Quién soy, Cuánto intervienen, Mi ritmo" in text
    assert "## Capacidad y restricciones" in text and "# AHORA.md" in text
    assert (v / context.INTERVIEW_SKILL).is_file()

    book = v / "LIBRO-DE-ESTILO.md"
    text = book.read_text(encoding="utf-8")
    for name in ("Quién soy", "Cuánto intervienen", "Mi ritmo"):
        text = text.replace(f"**{name}:** (falta:", f"**{name}:** (más adelante, 2026-08-12:")
    book.write_text(text, encoding="utf-8")
    said = context.del_vault(v, now=AHORA).mensaje
    assert "Primera conversación" not in said
    assert "Cómo me hablan: (falta:" in said, "lo demás se pregunta cuando haga falta"


def test_entry_day_returns_only_that_day_and_validates_usage(vault: Path) -> None:
    # AHORA es miércoles 2026-08-12; ayer es 2026-08-11.
    ayer = context.del_vault(vault, "entry", now=AHORA, day="ayer")
    assert ayer.ok
    assert "Martes 11 de agosto" in ayer.mensaje
    assert "Miércoles 12 de agosto" not in ayer.mensaje
    exact = context.del_vault(vault, "entry", now=AHORA, day="2026-08-12")
    assert exact.ok and "Miércoles 12 de agosto" in exact.mensaje
    assert "Martes 11 de agosto" not in exact.mensaje
    vacio = context.del_vault(vault, "entry", now=AHORA, day="2026-08-01")
    assert vacio.ok and "sin registros el 2026-08-01" in vacio.mensaje
    assert not context.del_vault(vault, "entry", now=AHORA, day="invalido").ok
    with pytest.raises(SystemExit):
        main(["context", "todo", "--day", "ayer", "--vault", str(vault)], now=AHORA)


def test_user_model_is_part_of_the_context_once_written(vault: Path) -> None:
    assert "# Modelo del usuario" not in context.del_vault(vault, now=AHORA).mensaje
    assert context.del_vault(vault, "user", now=AHORA).mensaje == "sin modelo de usuario."

    path = vault / context.USER_MODEL_FILE
    path.write_text(
        path.read_text(encoding="utf-8") + "\n**Rol:** vende insumos escolares.\n",
        encoding="utf-8",
    )
    sin_tema = context.del_vault(vault, now=AHORA).mensaje
    assert "# Modelo del usuario\n\nRol: vende insumos escolares." in sin_tema
    assert "Cómo regenerar" not in sin_tema


def test_el_contexto_cabe_en_un_hook_y_deja_lo_nuevo_y_lo_proximo(tmp_path: Path) -> None:
    vault = tmp_path
    propio = "Soy profesora y atiendo la librería. " * 38
    (vault / "LIBRO-DE-ESTILO.md").write_text(f"# Libro\n\n## El autor\n\n{propio}\n", "utf-8")
    pendientes = "\n".join(f"> - pagar la cuenta número {n} del local" for n in range(200))
    registros = "\n".join(
        f"- 10:{n:02} registro {n} " + "muy largo " * 40 for n in range(59, 9, -1)
    )
    (vault / "AHORA.md").write_text(
        "# Actividad diaria\n\n> [!todo]- Pendientes\n> <!-- Autogenerado -->\n"
        f"{pendientes}\n\n## Miércoles 12 de agosto\n\n{registros}\n",
        "utf-8",
    )
    texto = context.del_vault(vault, now=AHORA).mensaje
    assert 8500 < len(texto) <= context.LIMITE
    assert propio.strip() in texto and "Autogenerado" not in texto
    assert "registro 59 " in texto and "registro 10 " not in texto
    assert "número 0 " in texto and "número 199 " not in texto
    assert texto.endswith("`tuku context scope`.")


def test_sin_tema_agrupa_por_dia_y_ambito_sin_formato_ni_hora_de_registros(
    tmp_path: Path,
) -> None:
    salud = "[salud](ambitos/salud/salud.md)"
    (tmp_path / "AHORA.md").write_text(
        "# Actividad diaria\n\n> [!todo]- Pendientes de los próximos 7 días\n"
        f"> - *(Ago/13 10:00)* {salud}: ir al *dentista*\n"
        f"> - *(Ago/13)* {salud}: comprar `ibuprofeno`\n"
        f"> - *(Ago/14)* {salud}: caminar\n> - *(Ago/14 09:00)* llamar a Carmen\n\n"
        "## Miércoles 12 de agosto\n\n"
        f"- {salud}: (10:20-11:05) **Señal:** corrí con _Emilia_ en `**/snake_case_x`\n"
        "- (tarde) dormí 5 * 2 horas\n"
        "- [casa](ambitos/casa/casa.md): (09:00) **Pendiente:** ~~regar~~\n"
        f"- {salud}: (08:00) desayuné\n",
        "utf-8",
    )
    texto = context.del_vault(tmp_path, now=AHORA).mensaje
    assert (
        "> - Ago/13\n>   - (salud)\n"
        ">     - (10:00) ir al dentista\n>     - comprar ibuprofeno\n"
        "> - Ago/14\n>   - (salud): caminar\n>   - (09:00) llamar a Carmen\n"
    ) in texto
    assert (
        "- Miércoles 12 de agosto\n"
        "  - (salud)\n    - Señal: corrí con Emilia en **/snake_case_x\n    - desayuné\n"
        "  - dormí 5 * 2 horas\n"
        "  - (casa): Pendiente: ~~regar~~\n"
    ) in texto
    con_tema = context.del_vault(tmp_path, "entry", now=AHORA).mensaje
    assert "(salud): (10:20-11:05) **Señal:**" in con_tema, "con el tema va el detalle"


def test_lo_que_se_copia_del_contexto_ubica_el_registro_y_el_pendiente() -> None:
    from tuku import entry, todo_core

    ahora = "## Miércoles 12 de agosto\n\n- (10:20) **Señal:** falla `tuku fix` en _Linux_\n"
    for fragmento in (
        "Señal: falla tuku fix en Linux",
        "**Señal:** falla `tuku",
        "ñal:** falla",
    ):
        assert entry.ubicar(ahora, fragmento) is not None, fragmento
    assert todo_core.clave("correr `tuku fix` **hoy**") == todo_core.clave(
        "correr tuku fix hoy"
    )
