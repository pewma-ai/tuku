"""`tuku regenerate`: valida el canónico antes de escribir, y cada tema regenera lo suyo."""

from __future__ import annotations

from pathlib import Path

from conftest import AHORA
from tuku import init, regenerate
from tuku.cli import EXITO, main
from tuku.regenerate import TEMAS, regenerar

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent
A_MANO = "- [personal](ambitos/personal/personal.md): (10:00) escrito a mano"
VISTA = Path("ambitos") / "RESUMEN-AMBITOS.md"
PAGINA = Path("ambitos") / "personal" / "personal.md"


def _desfasado(tmp_path: Path) -> Path:
    """Un vault donde cada derivado está atrasado respecto de su fuente."""
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    ahora = v / "AHORA.md"
    ahora.write_text(
        ahora.read_text(encoding="utf-8") + f"\n## Martes 11 de agosto\n{A_MANO}\n",
        encoding="utf-8",
    )
    (v / VISTA).unlink()
    return v


def test_los_temas_son_tres_y_sin_tabla_se_rechaza(tmp_path: Path) -> None:
    assert TEMAS == ("todo", "scope", "index")
    (tmp_path / "PENDIENTES.md").write_text("sin tabla", encoding="utf-8")
    r = regenerar(tmp_path)
    assert not r.ok
    assert "PENDIENTES.md" in r.mensaje


def test_cada_tema_regenera_lo_suyo_y_deja_lo_demas(tmp_path: Path) -> None:
    v = _desfasado(tmp_path / "todo")
    regenerar(v, tema="todo")
    assert (v / VISTA).is_file()
    assert "escrito a mano" not in (v / PAGINA).read_text(encoding="utf-8")

    v = _desfasado(tmp_path / "scope")
    regenerar(v, tema="scope")
    assert "escrito a mano" in (v / PAGINA).read_text(encoding="utf-8")
    assert not (v / VISTA).exists()

    v = _desfasado(tmp_path / "todos")
    regenerar(v)
    assert (v / VISTA).is_file()
    assert "escrito a mano" in (v / PAGINA).read_text(encoding="utf-8")


def test_cada_tema_es_idempotente_y_el_cli_los_acepta(tmp_path: Path) -> None:
    v = _desfasado(tmp_path)
    for tema in TEMAS:
        regenerar(v, tema=tema)
        regenerar(v, tema=tema)
        assert "al día" in regenerar(v, tema=tema).mensaje
        assert main(["regenerate", tema, "--vault", str(v)], now=AHORA) == EXITO


def test_cada_canonico_rehace_solo_los_temas_que_dependen_de_el() -> None:
    assert regenerate.temas_afectados(["PENDIENTES.md"]) == ["todo"]
    assert regenerate.temas_afectados(["AHORA.md"]) == ["todo", "scope"]
    assert regenerate.temas_afectados(["reportes/bitacoras/bitacora-2026-08-03.md"]) == [
        "scope"
    ]
    assert regenerate.temas_afectados(["ambitos/"]) == ["todo", "scope"]
    assert regenerate.temas_afectados(["notas/x.md", "LIBRO-DE-ESTILO.md"]) == []


def test_regenerate_todo_pone_la_ventana_y_la_segunda_corrida_no_cambia_nada(
    tmp_path: Path,
) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    tabla = v / "PENDIENTES.md"
    tabla.write_text(
        tabla.read_text(encoding="utf-8")
        + "| con fecha | 2026-08-14 | 2026-08-01 |  |  | pagar la patente |\n"
        + "| esta semana |  | 2026-08-12 |  |  | ordenar el escritorio |\n",
        encoding="utf-8",
    )
    assert main(["regenerate", "todo", "--vault", str(v)], now=AHORA) == EXITO

    texto = (v / "AHORA.md").read_text(encoding="utf-8")
    assert "> [!todo]- Pendientes de los próximos 7 días" in texto
    assert "*(Ago/14)* pagar la patente" in texto
    assert "## Viernes 14 de agosto" not in texto, "un día sin registros no nace"

    antes = {p: p.read_bytes() for p in v.rglob("*.md")}
    assert main(["regenerate", "todo", "--vault", str(v)], now=AHORA) == EXITO
    assert {p: p.read_bytes() for p in v.rglob("*.md")} == antes


def test_regenerate_index_genera_indices_preserva_frontmatter_y_es_idempotente(
    tmp_path: Path,
) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    (v / "index.md").write_text(
        '---\nokf_version: "0.3"\ntitle: Mi Vault\ndescription: Custom desc.\n---\n\nviejo\n',
        encoding="utf-8",
    )
    notas = v / "notas"
    notas.mkdir(exist_ok=True)
    (notas / "AGENTS.md").write_text("# Reglas\n", encoding="utf-8")
    (notas / "alpha.md").write_text(
        '---\ntype: Note\nscope: personal\ndescription: "Primera nota."\n---\n# Alpha\n',
        encoding="utf-8",
    )
    (v / "ambitos" / "ARCHIVADOS" / "viejo").mkdir(parents=True)
    (v / "ambitos" / "ARCHIVADOS" / "viejo" / "viejo.md").write_text(
        "---\ntype: Scope\nstatus: deprecated\n---\n# viejo\n", encoding="utf-8"
    )
    agentes = v / "tuku" / "agents"
    agentes.mkdir(exist_ok=True)
    for nombre, desc in (
        ("CADENCIAS_AGENTES.md", "Cadencias de agentes."),
        ("APRENDIDO.md", "Aprendizajes de agentes."),
    ):
        ruta = agentes / nombre
        if not ruta.exists():
            ruta.write_text(f"---\ndescription: {desc}\n---\n# {nombre}\n", encoding="utf-8")

    r1 = regenerar(v, tema="index")
    assert r1.ok and "index.md" in r1.mensaje and "notas/index.md" in r1.mensaje

    raiz = (v / "index.md").read_text(encoding="utf-8")
    assert "title: Mi Vault\ndescription: Custom desc." in raiz
    assert "# Operación diaria" in raiz and "[AHORA.md](AHORA.md)" in raiz
    assert "[personal](ambitos/personal/personal.md)" in raiz
    assert "viejo" not in raiz.partition("# Ámbitos")[2].partition("# ")[0]
    assert "[notas/](notas/) (1 nota)" in raiz
    assert "# Agentes" in raiz
    assert "[tuku/agents/CADENCIAS_AGENTES.md](tuku/agents/CADENCIAS_AGENTES.md)" in raiz
    assert "[tuku/agents/APRENDIDO.md](tuku/agents/APRENDIDO.md)" in raiz
    assert (
        "* `tuku/agents/<AGENTE>/AGENTS.md` - rol, personalidad y límites de cada agente."
        in raiz
    )
    assert (
        "* `tuku/agents/<AGENTE>/skills/*` - procedimientos y comandos específicos "
        "de cada agente." in raiz
    )
    assert (
        "* `tuku/agents/<AGENTE>/bitacora/*` - registro de tareas agénticas ejecutadas "
        "por cada agente." in raiz
    )
    assert "[LIBRO-DE-ESTILO.md](LIBRO-DE-ESTILO.md)" in raiz

    indice_notas = (notas / "index.md").read_text(encoding="utf-8")
    assert "type:" not in indice_notas
    assert "* [alpha](alpha.md) - (`personal`) Primera nota." in indice_notas
    assert "AGENTS.md" not in indice_notas

    assert "al día" in regenerar(v, tema="index").mensaje
    assert main(["doctor", "note", "--vault", str(v)], now=AHORA) == EXITO
    assert main(["doctor", "frontmatter", "--vault", str(v)], now=AHORA) == EXITO


def test_scope_changes_update_the_index_and_keep_the_chapter_list(tmp_path: Path) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    chapters = [
        x for x in (v / "index.md").read_text("utf-8").splitlines() if x.startswith("  * ")
    ]

    def index() -> str:
        return (v / "index.md").read_text("utf-8")

    assert main(["scope", "create", "casa", "--vault", str(v)]) == EXITO
    assert "(ambitos/casa/casa.md)" in index()
    assert chapters and all(line in index() for line in chapters)

    assert main(["scope", "rename", "casa", "hogar", "--vault", str(v)]) == EXITO
    assert "(ambitos/hogar/hogar.md)" in index() and "casa/casa.md" not in index()

    assert main(["scope", "move", "hogar", "--parent", "personal", "--vault", str(v)]) == EXITO
    assert "  * [hogar](ambitos/personal/hogar/hogar.md)" in index()

    assert main(["scope", "archive", "hogar", "--vault", str(v)]) == EXITO
    assert "hogar" not in index() and "ARCHIVADOS" not in index()


def test_the_index_lists_active_scopes_and_links_as_okf(tmp_path: Path) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    for scope, status in (("casa", "pausado"), ("obra", "activo")):
        assert main(["scope", "create", scope, "--vault", str(v)]) == EXITO
        page = v / "ambitos" / scope / f"{scope}.md"
        text = page.read_text("utf-8").replace('status: "activo"', f'status: "{status}"')
        if scope == "obra":
            text = text.replace("---\n", '---\nx-tuku-focus: "techar"\n', 1)
        page.write_text(text, "utf-8")
    (v / "notas").mkdir(exist_ok=True)
    (v / "notas" / "a b.md").write_text("---\ntype: Note\n---\n", "utf-8")
    (v / "reportes" / "radar").mkdir(parents=True, exist_ok=True)

    regenerar(v, tema="index")

    root = (v / "index.md").read_text("utf-8")
    assert "(ambitos/obra/obra.md) - Foco: techar" in root and "casa" not in root
    assert "* [notas/](notas/) (1 nota)" in root
    assert "  * [reportes/radar/](reportes/radar/)" in root
    notes = (v / "notas" / "index.md").read_text("utf-8")
    assert notes.startswith("# Notas") and "* [a b](a%20b.md)" in notes


def test_creating_and_renaming_a_note_updates_both_indexes(tmp_path: Path) -> None:
    v = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)

    def read(rel: str) -> str:
        return (v / rel).read_text("utf-8")

    assert main(["note", "create", "Uno", "--body", "x", "--vault", str(v)], now=AHORA) == EXITO
    assert "* [notas/](notas/) (1 nota)" in read("index.md")
    assert "(uno.md)" in read("notas/index.md")

    assert main(["note", "rename", "Uno", "Dos", "--vault", str(v)], now=AHORA) == EXITO
    assert "(dos.md)" in read("notas/index.md") and "uno.md" not in read("notas/index.md")
