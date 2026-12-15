"""Unitarios de `tuku.todo`: la tabla única de `PENDIENTES.md`, sobre texto en memoria."""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from tuku import todo  # noqa: E402

VACIA = f"# Pendientes\n\n{todo.CABECERA}\n| --- | --- | --- | --- | --- |\n"

pytestmark = pytest.mark.unitario

HOY = date(2026, 8, 5)

P = "[personal](ambitos/personal/personal.md)"


def _con(*lineas: str) -> str:
    return VACIA + "".join(f"{linea}\n" for linea in lineas)


# --- parsear ----------------------------------------------------------------


def test_parsear_reconoce_aperturas_y_cierres_y_es_estricto_con_la_ontologia_cerrada() -> None:
    marca = todo.parsear(f"- {P}: (14:20) **Pendiente:** comprar una maleta")
    assert marca is not None
    assert (marca.marca, marca.ambito, marca.cuerpo) == (
        todo.ABRE,
        "personal",
        "comprar una maleta",
    )

    marca = todo.parsear("- (19:05) **Pendiente:** ~~comprar una maleta~~ ya la compré")
    assert marca is not None and marca.marca == todo.CIERRA and marca.ambito is None
    assert (marca.cuerpo, marca.explicacion) == ("comprar una maleta", "ya la compré")

    marca = todo.parsear(f"- {P}: **Pendiente:** ~~avisar de los GGCC~~")
    assert marca is not None
    assert (marca.marca, marca.ambito, marca.cuerpo) == (
        todo.CIERRA,
        "personal",
        "avisar de los GGCC",
    )

    for linea in [
        "",
        "no es una línea de registro",
        "- (14:20) un registro cualquiera sin marca",
        "- (14:20) **pendiente:** comprar una maleta",
        "- (14:20) **Pendiente** sin dos puntos",
        "- (19:05) (Hecho): ~~avisar de los GGCC~~",
    ]:
        assert todo.parsear(linea) is None, linea


def test_abrir_copia_el_cuerpo_literal_es_idempotente_y_con_fecha_va_a_vence() -> None:
    marca = todo.parsear(f"- {P}: (14:20) **Pendiente:** avisar de los GGCC")
    assert marca is not None

    una = todo.abrir(VACIA, marca, created=HOY)

    assert f"| esta semana |  | 2026-08-05 |  | {P} | avisar de los GGCC |" in una
    assert todo.cuerpos(una, "esta semana") == ["avisar de los GGCC"]
    assert todo.abrir(una, marca, created=HOY) == una, "un registro repetido no abre dos veces"

    marca = todo.Marca(todo.ABRE, "personal", "pagar la sesión")

    fila = todo.filas(
        todo.abrir(VACIA, marca, horizon=todo.CON_FECHA, due="2026-08-12", created=HOY)
    )[0]
    assert (fila.horizonte, fila.vence) == (todo.CON_FECHA, "2026-08-12")

    with pytest.raises(todo.SinTabla):
        todo.abrir("# Pendientes\n\nsin tabla acá.\n", marca, created=HOY)


def test_cerrar_borra_la_fila_y_solo_si_hay_pareja_literal() -> None:
    abre = todo.Marca(todo.ABRE, "personal", "avisar de los GGCC")
    cierra = todo.Marca(todo.CIERRA, "personal", "avisar de los GGCC")
    con_fila = todo.abrir(VACIA, abre, created=HOY)

    texto, hubo_pareja = todo.cerrar(con_fila, cierra)
    assert hubo_pareja and todo.filas(texto) == []
    assert todo.CABECERA in texto, "se perdió la cabecera de la tabla"

    sin_pareja = todo.Marca(todo.CIERRA, "personal", "comprar una maleta")
    assert todo.cerrar(VACIA, sin_pareja) == (VACIA, False)

    casi = todo.Marca(todo.CIERRA, "personal", "avisar los GGCC")
    assert todo.cerrar(con_fila, casi) == (con_fila, False), "el emparejamiento es literal"


# --- lectura de la tabla ----------------------------------------------------


def test_filas_horizontes_y_duplicados() -> None:
    texto = _con(
        "| esta semana |  |  |  | una cosa |",
        "| con fecha | 2026-08-12 |  |  | otra cosa |",
    )
    assert todo.horizontes(texto) == ["esta semana", "con fecha"]
    assert [f.cuerpo for f in todo.filas(texto)] == ["una cosa", "otra cosa"]
    assert todo.filas(texto, "con fecha")[0].vence == "2026-08-12"
    assert todo.duplicados(texto) == []

    repetido = _con(
        "| esta semana |  |  |  | avisar de los GGCC |",
        "| con fecha | 2026-08-12 |  |  | avisar de los GGCC |",
    )
    assert todo.duplicados(repetido) == ["avisar de los GGCC"]

    assert (todo.filas(VACIA), todo.horizontes(VACIA), todo.duplicados(VACIA)) == ([], [], [])


# --- vocabulario de horizontes ---------------------------------------------


def test_el_horizonte_se_normaliza_y_la_escalera_es_la_del_autor() -> None:
    assert todo.canonico("Esta Semana") == "esta semana"
    assert todo.canonico("  esta semana  ") == "esta semana"
    assert todo.canonico("algún día") == "algún día"

    assert todo.escalera_de(["esta quincena", "próxima quincena"]) == (
        "esta quincena",
        "próxima quincena",
        "con fecha",
    )
    assert todo.escalera_de(["esta semana", "con fecha"]) == ("esta semana", "con fecha")
    assert todo.escalera_de([]) == todo.ESCALERA

    escalera = todo.escalera_de(["esta quincena", "fin de temporada"])
    tabla = todo.abrir(
        VACIA,
        todo.Marca(todo.ABRE, "personal", "pagar la patente"),
        horizon="con fecha",
        due="2026-08-20",
        created=HOY,
        escalera=escalera,
    )
    tabla = todo.abrir(
        tabla,
        todo.Marca(todo.ABRE, "personal", "llamar al fletero"),
        horizon="esta quincena",
        created=HOY,
        escalera=escalera,
    )
    assert [f.horizonte for f in todo.filas(tabla)] == ["esta quincena", "con fecha"]


# --- marcas sin su consecuencia --------------------------------------------

AHORA_CON_MARCAS = (
    "## Martes 11 de agosto\n"
    f"- {P}: (10:25) **Pendiente:** enviar la cotización a Los Robles\n"
    f"- {P}: (11:00) **Pendiente:** llamar al banco\n"
    f"- {P}: (12:00) **Pendiente:** ~~llamar al banco~~ ya hablé\n"
)


def _tabla(*cuerpos: str) -> str:
    filas = "".join(f"| esta semana |  | 2026-08-05 | {P} | {c} |\n" for c in cuerpos)
    return f"{todo.CABECERA}\n| --- | --- | --- | --- | --- |\n{filas}"


def test_sin_consecuencia_encuentra_aperturas_y_cierres_sin_aplicar() -> None:
    def faltan(*cuerpos: str) -> list[tuple[str, str]]:
        return [
            (c.cuerpo, c.marca)
            for c in todo.sin_consecuencia(AHORA_CON_MARCAS, _tabla(*cuerpos))
        ]

    assert faltan() == [("enviar la cotización a Los Robles", todo.ABRE)]
    assert faltan("enviar la cotización a Los Robles") == [], "abrir y cerrar el mismo ciclo"
    assert faltan("enviar la cotización a Los Robles", "llamar al banco") == [
        ("llamar al banco", todo.CIERRA)
    ]
    assert (
        todo.sin_consecuencia("## Martes 11 de agosto\n", _tabla("pagar la patente")) == []
    ), "un pendiente arrastrado de otro ciclo no se reporta"


# --- el cierre: la marca a la vista y el cuerpo tachado ----------------------


def test_el_cierre_es_el_pendiente_tachado_con_su_explicacion() -> None:
    assert todo.cierre("avisar de los GGCC") == "**Pendiente:** ~~avisar de los GGCC~~"
    assert todo.cierre("avisar de los GGCC", "  lo hizo Carmen ") == (
        "**Pendiente:** ~~avisar de los GGCC~~ lo hizo Carmen"
    )
    assert todo.canonizar("  **Pendiente:** avisar  ") == "**Pendiente:** avisar"


# --- los links y los espacios no cuentan al buscar un pendiente --------------

CON_LINK = "avisar a [Carmen](notas/carmen.md) de los GGCC"
SIN_LINK = "avisar a Carmen de los GGCC"


def test_los_links_y_los_espacios_no_cuentan_al_buscar_un_pendiente() -> None:
    assert todo.clave(CON_LINK) == todo.clave(SIN_LINK)
    assert todo.clave("ver [[carmen|Carmen]] hoy") == "ver Carmen hoy"
    assert todo.clave("ver [[carmen]] hoy") == "ver carmen hoy"
    assert todo.clave("pagar  la\tluz ") == todo.clave("pagar la luz")
    assert todo.clave("Pagar la luz") != todo.clave("pagar la luz")

    sin = todo.Marca(todo.ABRE, "personal", SIN_LINK)
    con = todo.Marca(todo.ABRE, "personal", CON_LINK)
    cierra_con = todo.Marca(todo.CIERRA, "personal", CON_LINK)
    cierra_sin = todo.Marca(todo.CIERRA, "personal", SIN_LINK)

    una = todo.abrir(VACIA, sin, created=HOY)
    assert todo.abrir(una, con, created=HOY) == una

    for fila, cierre in [(sin, cierra_con), (con, cierra_sin)]:
        texto, hubo_pareja = todo.cerrar(todo.abrir(VACIA, fila, created=HOY), cierre)
        assert hubo_pareja and todo.filas(texto) == []

    assert todo.duplicados(_tabla(CON_LINK, SIN_LINK)) == [SIN_LINK]

    ahora = f"- {P}: (10:00) **Pendiente:** {CON_LINK}\n"
    assert todo.sin_consecuencia(ahora, _tabla(SIN_LINK)) == []
    faltan = todo.sin_consecuencia(
        f"- {P}: (11:00) **Pendiente:** ~~{SIN_LINK}~~\n", _tabla(CON_LINK)
    )
    assert [(c.cuerpo, c.marca) for c in faltan] == [(SIN_LINK, todo.CIERRA)]

    con_espacios = todo.Marca(todo.ABRE, "personal", "pagar  la\tluz ")
    base = todo.abrir(VACIA, todo.Marca(todo.ABRE, "personal", "pagar la luz"), created=HOY)
    assert todo.abrir(base, con_espacios, created=HOY) == base
    sin_fila, hubo_pareja = todo.cerrar(
        base, todo.Marca(todo.CIERRA, "personal", "pagar   la luz")
    )
    assert hubo_pareja and todo.cuerpos(sin_fila) == []

    tabla = _tabla(SIN_LINK)
    nueva, hubo = todo.reemplazar_cuerpo(tabla, CON_LINK, "avisar a Carmen mañana")
    assert hubo
    assert todo.cuerpos(nueva) == ["avisar a Carmen mañana"]
    assert f"| esta semana |  | 2026-08-05 | {P} |" in nueva
    assert todo.reemplazar_cuerpo(tabla, "otra cosa", "x") == (tabla, False)


def test_un_pipe_en_el_cuerpo_no_rompe_la_tabla() -> None:
    texto = todo.abrir(VACIA, todo.Marca(todo.ABRE, "personal", "luz | agua"), created=HOY)
    texto = todo.abrir(texto, todo.Marca(todo.ABRE, "personal", "comprar pan"), created=HOY)
    assert sorted(todo.cuerpos(texto)) == ["comprar pan", "luz | agua"]
    sin_fila, hubo_pareja = todo.cerrar(
        texto, todo.Marca(todo.CIERRA, "personal", "luz | agua")
    )
    assert hubo_pareja and todo.cuerpos(sin_fila) == ["comprar pan"]


# --- lint: lo que reporta `tuku doctor todo` -----------------------------------

DIA_CERRADO = (
    "## Martes 11 de agosto\n"
    "- (13:00) **Pendiente:** comprar una maleta\n"
    "- (14:20) **Pendiente:** avisar a [Carmen](notas/carmen.md)\n"
    "- (19:10) **Pendiente:** ~~comprar una maleta~~ listo\n"
    "\n"
    "## Miércoles 12 de agosto\n"
    "- (09:00) **Pendiente:** ~~avisar a Carmen~~ ya le avisé\n"
)


def test_lint_de_la_tabla_sana_y_de_duplicados() -> None:
    assert todo.lint(_con("| esta semana |  |  |  | una cosa |")) == []
    assert todo.lint(VACIA, None) == []

    (hallazgo,) = todo.lint(
        _con(
            "| esta semana |  |  |  | avisar de los GGCC |",
            "| con fecha | 2026-08-12 |  |  | avisar de los GGCC |",
        )
    )
    assert hallazgo.startswith("PENDIENTES.md: error:") and "una sola" in hallazgo


def test_huerfanas_son_las_filas_sin_registro_pendiente_en_ahora_ni_en_la_historia() -> None:
    tabla = _tabla("enviar la cotización", "avisar de los GGCC", "pagar la patente")
    ahora = "## Martes 11 de agosto\n- (09:00) **Pendiente:** enviar la cotización\n"
    bitacora = f"## Lunes 3 de agosto\n- {P}: (08:00) **Pendiente:** avisar de los GGCC\n"

    assert [f.cuerpo for f in todo.huerfanas(tabla, [ahora])] == [
        "avisar de los GGCC",
        "pagar la patente",
    ]
    assert [f.cuerpo for f in todo.huerfanas(tabla, [ahora, bitacora])] == ["pagar la patente"]
    assert todo.huerfanas(_tabla(), [ahora]) == []


def test_lint_acepta_filas_sin_registro_pendiente_en_ahora() -> None:
    ahora = (
        "---\nfrom: 2026-08-10\nto: 2026-08-16\n---\n"
        f"## Martes 11 de agosto\n\n- {P}: (21:12) Ingesta masiva de pendientes.\n"
    )
    assert todo.lint(_tabla("llamar a la administradora"), ahora) == []


def test_lint_nombra_el_comando_que_corrige_cada_hallazgo() -> None:
    ahora = (
        "---\nfrom: 2026-08-10\nto: 2026-08-16\n---\n"
        f"## Martes 11 de agosto\n\n- {P}: (14:20) **Pendiente:** avisar de los GGCC\n"
    )
    (hallazgo,) = todo.lint(VACIA, ahora)
    assert hallazgo.startswith("AHORA.md: error:")
    assert (
        "tuku todo open --scope personal --at '2026-08-11 14:20' --body 'avisar de los GGCC'"
        in hallazgo
    )

    tabla = todo.CABECERA + "\n| --- | --- | --- | --- | --- |\n"
    hallazgos = todo.lint(tabla, DIA_CERRADO)
    assert any("AHORA.md:2:" in h and "tuku fix todo" in h for h in hallazgos), hallazgos

    vistas: dict[str, tuple[str | None, str]] = {
        "ambitos/RESUMEN-AMBITOS.md": ("viejo", "nuevo"),
        "AHORA.md": ("igual", "igual"),
    }
    (hallazgo,) = todo.lint(VACIA, vistas=vistas)
    assert hallazgo.startswith("ambitos/RESUMEN-AMBITOS.md: error:")
    assert "tuku regenerate todo" in hallazgo

    (hallazgo,) = todo.lint(VACIA, vistas={"ambitos/RESUMEN-AMBITOS.md": (None, "x")})
    assert "tuku regenerate todo" in hallazgo


def test_las_aperturas_cerradas_el_mismo_dia_se_detectan_y_se_quitan() -> None:
    hallados = todo.cerrados_el_mismo_dia(DIA_CERRADO)
    assert [(a.linea, a.cuerpo, a.dia) for a in hallados] == [
        (2, "comprar una maleta", "Martes 11 de agosto")
    ]

    texto = todo.quitar_aperturas_cerradas(DIA_CERRADO)
    assert "**Pendiente:** comprar una maleta" not in texto
    assert "**Pendiente:** ~~comprar una maleta~~ listo" in texto
    assert "**Pendiente:** avisar a [Carmen](notas/carmen.md)" in texto
    assert todo.quitar_aperturas_cerradas(texto) == texto
    assert todo.quitar_aperturas_cerradas(DIA_CERRADO, "otro") == DIA_CERRADO


# --- Creado y plazos --------------------------------------------------------

ESCALERA_3 = todo.escalera_de(["esta quincena", "próxima quincena", "este turno"])


def _fila(horizonte: str, creado: str, vence: str = "") -> todo.Fila:
    return todo.Fila(horizonte, vence, creado, None, "algo")


def test_la_fila_sin_creado_se_lee_creada_hoy() -> None:
    (fila,) = todo.filas(_con("| esta semana |  |  | [[personal]] | una cosa |"))
    assert fila.creado_dia is None and todo.plazo(fila, HOY) == HOY + timedelta(days=7)
    assert not todo.atrasada(fila, HOY + timedelta(days=30)), "sin Creado siempre es de hoy"


def test_cada_escalon_vence_por_su_posicion_y_no_por_su_texto() -> None:
    creado = "2026-08-05"
    esperado = {
        "esta quincena": date(2026, 8, 12),
        "próxima quincena": date(2026, 8, 19),
        "este turno": date(2026, 8, 30),
    }
    for horizonte, vence in esperado.items():
        assert todo.plazo(_fila(horizonte, creado), HOY, ESCALERA_3) == vence, horizonte

    assert todo.plazo(_fila("esta semana", creado), HOY) == date(2026, 8, 12)
    assert todo.plazo(_fila("próxima semana", creado), HOY) == date(2026, 8, 19)
    assert todo.plazo(_fila("fin de mes", creado), HOY) == date(2026, 8, 30)
    assert todo.plazo(_fila("fin de mes", "2026-12-10"), HOY) == date(2026, 12, 30)
    assert todo.plazo(_fila("fin de mes", "2028-02-03"), HOY) == date(2028, 2, 28)
    assert todo.plazo(_fila("fin de mes", "2026-08-31"), HOY) == date(2026, 8, 31), (
        "nunca antes de Creado"
    )

    assert todo.plazo(_fila("con fecha", creado), HOY) is None
    assert todo.plazo(_fila("algún día", creado), HOY) is None


def test_atrasada_por_vence_o_por_el_plazo_desde_creado() -> None:
    creado = "2026-08-05"
    assert not todo.atrasada(_fila("esta semana", creado), date(2026, 8, 12))
    assert todo.atrasada(_fila("esta semana", creado), date(2026, 8, 13))
    assert not todo.atrasada(_fila("próxima semana", creado), date(2026, 8, 19))
    assert todo.atrasada(_fila("próxima semana", creado), date(2026, 8, 20))

    con_fecha = _fila("con fecha", creado, vence="2026-08-10")
    assert todo.atrasada(con_fecha, date(2026, 8, 11))
    assert not todo.atrasada(con_fecha, date(2026, 8, 10))
    assert not todo.atrasada(_fila("con fecha", creado), date(2030, 1, 1)), "sin plazo"

    asi = _fila("esta semana", creado, vence="2026-09-01")
    assert not todo.atrasada(asi, date(2026, 8, 20)), "un Vence manda sobre el escalón"


def test_el_plazo_se_calcula_sobre_el_texto_de_la_tabla() -> None:
    tabla = _con(
        "| esta semana |  | 2026-08-01 |  | vieja |",
        "| próxima semana |  | 2026-08-01 |  | media |",
        "| fin de mes |  | 2026-08-01 |  | larga |",
        "| con fecha | 2026-08-20 | 2026-08-01 |  | fechada |",
    )
    hoy = date(2026, 8, 16)
    assert [f.cuerpo for f in todo.filas(tabla) if todo.atrasada(f, hoy)] == ["vieja", "media"]
    assert [f.cuerpo for f in todo.filas(tabla) if todo.atrasada(f, date(2026, 8, 31))] == [
        "vieja",
        "media",
        "larga",
        "fechada",
    ]


# --- actualizar -------------------------------------------------------------


def test_actualizar_cambia_due_horizon_scope_reordena_y_es_idempotente() -> None:
    tabla = (
        f"# Pendientes\n\n{todo.CABECERA}\n| --- | --- | --- | --- | --- | --- |\n"
        f"| esta semana |  | 2026-08-01 | JP | {P} | pagar la patente |\n"
        f"| con fecha | 2026-08-10 | 2026-08-02 | JP | {P} | renovar carnet |\n"
        f"| con fecha | 2026-08-20 | 2026-08-03 | JP | {P} | comprar maleta |\n"
    )
    rutas = {"personal": "ambitos/personal/personal.md", "bodega": "ambitos/bodega/bodega.md"}

    # Change to --due by exact match: moves to `con fecha`, reorders between 08-10 and 08-20
    res = todo.actualizar(tabla, "pagar la patente", due="2026-08-15", rutas=rutas)
    assert res.row is not None
    assert (res.row.horizonte, res.row.vence, res.row.creado, res.row.autor) == (
        todo.CON_FECHA,
        "2026-08-15",
        "2026-08-01",
        "JP",
    )
    assert todo.cuerpos(res.text) == ["renovar carnet", "pagar la patente", "comprar maleta"]

    # Idempotent when nothing changes
    again = todo.actualizar(res.text, "pagar la patente", due="2026-08-15", rutas=rutas)
    assert again.text == res.text and again.row == res.row

    # Change to --horizon by unique case-insensitive substring: clears Vence and moves up
    res2 = todo.actualizar(res.text, "MALETA", horizon="proxima-semana", rutas=rutas)
    assert res2.row is not None
    assert (res2.row.horizonte, res2.row.vence, res2.row.creado, res2.row.autor) == (
        "próxima semana",
        "",
        "2026-08-03",
        "JP",
    )
    assert todo.cuerpos(res2.text) == ["comprar maleta", "renovar carnet", "pagar la patente"]

    # Change --scope preserves horizon, vence, creado, autor
    res3 = todo.actualizar(res2.text, "renovar", ambito="bodega", rutas=rutas)
    assert res3.row is not None
    assert res3.row.ambito == "bodega" and res3.row.vence == "2026-08-10"
    assert "[bodega](ambitos/bodega/bodega.md)" in res3.text


def test_actualizar_sin_columna_autor_y_rechazos_por_ausencia_o_ambiguedad() -> None:
    sin_autor = (
        "# Pendientes\n\n"
        "| Horizonte | Vence | Creado | Ámbito | Detalle |\n"
        "| --- | --- | --- | --- | --- |\n"
        f"| esta semana |  | 2026-08-01 | {P} | revisar contrato A |\n"
        f"| esta semana |  | 2026-08-02 | {P} | revisar contrato B |\n"
    )
    # Ambiguous substring returns row=None and both matches
    amb = todo.actualizar(sin_autor, "revisar contrato", due="2026-08-18")
    assert amb.row is None and amb.text == sin_autor
    assert [f.cuerpo for f in amb.matches] == ["revisar contrato A", "revisar contrato B"]

    # Not found returns row=None and empty matches
    nada = todo.actualizar(sin_autor, "inexistente", due="2026-08-18")
    assert nada.row is None and nada.matches == () and nada.text == sin_autor

    # Exact match wins even if another row contains it as substring
    prefijo = (
        "# Pendientes\n\n"
        "| Horizonte | Vence | Creado | Ámbito | Detalle |\n"
        "| --- | --- | --- | --- | --- |\n"
        f"| esta semana |  | 2026-08-01 | {P} | revisar contrato |\n"
        f"| esta semana |  | 2026-08-02 | {P} | revisar contrato anual |\n"
    )
    exact = todo.actualizar(prefijo, "revisar contrato", due="2026-08-18")
    assert exact.row is not None and exact.row.cuerpo == "revisar contrato"
    assert f"| con fecha | 2026-08-18 | 2026-08-01 | {P} | revisar contrato |" in exact.text
