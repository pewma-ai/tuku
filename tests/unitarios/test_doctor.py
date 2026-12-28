"""`tuku doctor`: el reporte, los archivos y el frontmatter de un vault, y cada tema."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from conftest import AHORA
from tuku import doctor, entry, init, todo
from tuku.cli import EXITO, main
from tuku.doctor import (
    Revision,
    ausente,
    formatear,
    revisar_archivos,
    revisar_frontmatter,
    tipo_declarado,
)

RAIZ_REPO = Path(__file__).resolve().parent.parent.parent

SANA = Revision("values", "values: 5 valores revisados.", True)
AVISO = Revision("stylebook", "stylebook: aviso: le falta un capítulo.", True, aviso=True)
ROTA_LINK = Revision("link", "AHORA.md:1: error: x.\nlink: 1 error(es).", False)


def test_el_reporte_solo_trae_hallazgos_y_avisos_sin_verbose() -> None:
    assert formatear([SANA, SANA]) == "doctor: el vault está sano."
    assert formatear([SANA, SANA], verbose=True) == (
        f"{SANA.salida}\n{SANA.salida}\ndoctor: el vault está sano."
    )
    assert formatear([SANA, AVISO]) == (
        "stylebook: aviso: le falta un capítulo.\ndoctor: el vault está sano."
    )

    salida = formatear([SANA, ROTA_LINK, AVISO])
    assert "values:" not in salida
    assert "AHORA.md:1: error: x." in salida and "stylebook: aviso" in salida
    assert "doctor: 1 revisión(es) con hallazgos: link." in salida
    assert "Arregla cada hallazgo" in salida

    assert "values:" in formatear([SANA, ROTA_LINK], verbose=True)


def _vault(tmp: Path, archivos: dict[str, str]) -> Path:
    for relativo, contenido in archivos.items():
        destino = tmp / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")
    return tmp


COMPLETO = {
    "AHORA.md": "---\ntype: Logbook\n---\n",
    "PENDIENTES.md": "---\ntype: Todo\n---\n",
    "LIBRO-DE-ESTILO.md": "---\ntype: Style Guide\n---\n",
    "AGENTS.md": "# Reglas, sin frontmatter a propósito\n",
    "ambitos/personal/personal.md": "---\ntype: Scope\n---\n",
    "ambitos/AGENTS.md": "# Reglas, sin frontmatter a propósito\n",
}
VALIDOS = ["Logbook", "Scope", "Style Guide", "Todo"]


def test_el_vault_sembrado_y_una_pregunta_del_lint_no_fallan(tmp_path: Path) -> None:
    sembrado = init.init(tmp_path / "limpio", home=RAIZ_REPO, now=AHORA)
    r = doctor.revisar_vault(sembrado)
    assert r.ok
    assert r.mensaje.splitlines()[-1] == "doctor: el vault está sano."
    assert "files:" not in r.mensaje

    vault = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    entry.add_al_vault(
        vault,
        body="**Cachureo:** ordené los cables",
        scope="personal",
        day=date(2026, 8, 11),
        hour="12:05",
        now=AHORA,
    )
    corto = doctor.revisar_vault(vault)
    largo = doctor.revisar_vault(vault, verbose=True)
    assert corto.ok and largo.ok
    assert "pregunta" in corto.mensaje and "Cachureo" in corto.mensaje
    assert "values:" not in corto.mensaje and "values:" in largo.mensaje
    assert corto.mensaje.endswith("doctor: el vault está sano.")


def test_un_vault_completo_esta_sano_y_uno_con_defectos_los_nombra(tmp_path: Path) -> None:
    vault = _vault(tmp_path, COMPLETO)

    assert revisar_archivos(vault).sano
    revision = revisar_frontmatter(vault, tipos_validos=VALIDOS)
    assert revision.sano
    assert "AGENTS.md" not in revision.salida

    sin_type = revisar_frontmatter(
        _vault(tmp_path / "a", {**COMPLETO, "notas/suelta.md": "# Sin frontmatter\n"}),
        tipos_validos=VALIDOS,
    )
    assert not sin_type.sano
    assert "notas/suelta.md" in sin_type.salida and "no declara `type`" in sin_type.salida

    raro = revisar_frontmatter(
        _vault(tmp_path / "b", {**COMPLETO, "ambitos/raro.md": "---\ntype: Cosa\n---\n"}),
        tipos_validos=VALIDOS,
    )
    assert not raro.sano and "`type: Cosa`" in raro.salida

    faltante = {k: v for k, v in COMPLETO.items() if k != "AGENTS.md"}
    sin_archivo = revisar_archivos(_vault(tmp_path / "c", faltante))
    assert not sin_archivo.sano
    assert "AGENTS.md: error: falta el archivo." in sin_archivo.salida


def test_el_type_solo_cuenta_en_el_frontmatter_y_una_revision_ausente_falla() -> None:
    assert tipo_declarado("# Prosa\n\ntype: Config\n") is None
    assert tipo_declarado("---\ntype: Config\n---\n\ncuerpo\n") == "Config"

    revision = ausente("todo", "PENDIENTES.md")
    assert not revision.sano and "falta PENDIENTES.md" in revision.salida


def test_cada_tema_de_doctor_es_el_nombre_de_una_revision(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    vault = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    for tema in doctor.TEMAS:
        assert main(["doctor", tema, "--vault", str(vault)], now=AHORA) == EXITO, tema
        assert capsys.readouterr().out.strip() == f"doctor {tema}: sin hallazgos."


def test_doctor_scope_reporta_solo_el_lint_de_ambitos(tmp_path: Path) -> None:
    vault = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    pagina = vault / "ambitos" / "personal" / "personal.md"
    pagina.write_text("x [[roto]]\n", encoding="utf-8")

    con_tema = doctor.revisar_vault(vault, tema="scope")
    assert "wikilink" not in con_tema.mensaje, "el wikilink es del tema link"
    assert "wikilink" in doctor.revisar_vault(vault, tema="link").mensaje


def test_el_bloque_de_pendientes_atrasado_por_el_calendario_es_un_aviso(tmp_path: Path) -> None:
    vault = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    resultado = todo.abrir_en_vault(
        vault,
        body="pagar el seguro",
        scope="personal",
        due="2026-08-13 09:00",
        day=date(2026, 8, 11),
        hour="12:05",
        now=AHORA,
    )
    assert resultado.ok, resultado.mensaje
    assert doctor.revisar_vault(vault, tema="todo", hoy=date(2026, 8, 11)).ok

    pasados = doctor.revisar_vault(vault, tema="todo", hoy=date(2026, 8, 20))
    assert pasados.ok, pasados.mensaje
    assert "aviso" in pasados.mensaje and "tuku regenerate todo" in pasados.mensaje


def test_agent_skills_follow_convention_and_dispatch_checks_skill_files(tmp_path: Path) -> None:
    vault = init.init(tmp_path / "v", home=RAIZ_REPO, now=AHORA)
    expected = {
        "asistente": {"registrar", "pendientes", "libro", "ritmo", "entrevista"},
        "conserje": {
            "ronda-del-dia",
            "revisar-cadencias",
            "consolidar",
            "limpiar",
        },
        "reportero": {"reporte", "resumen-dia", "medir"},
        "estratega": {
            "actualizar-modelo-usuario",
            "brainstorm",
            "foco-legacy",
            "ofrecer",
            "plan",
            "radar",
            "sugerir-cadencias",
        },
        "escribiente": {"nota", "buscar", "idea", "persona", "reparar-links"},
        "cuñado": set(),
    }
    for agent, skills in expected.items():
        skills_dir = vault / "tuku" / "agents" / agent / "skills"
        assert skills_dir.is_dir(), agent
        found = {p.parent.name for p in skills_dir.glob("*/SKILL.md")}
        assert found == skills, agent
        for skill in found:
            text = (skills_dir / skill / "SKILL.md").read_text(encoding="utf-8")
            assert f"name: {skill}\n" in text or f'name: "{skill}"\n' in text
            assert "description:" in text
            assert 'x-tuku-origin: "tuku"\n' in text

    bad_skill = vault / "tuku" / "agents" / "asistente" / "skills" / "registrar" / "SKILL.md"
    bad_skill.write_text(
        bad_skill.read_text(encoding="utf-8") + "\n`tuku inventado foo`\n",
        encoding="utf-8",
    )
    res = doctor.revisar_vault(vault, tema="dispatch", comandos=frozenset({"entry create"}))
    assert not res.ok
    assert "tuku/agents/asistente/skills/registrar/SKILL.md" in res.mensaje
    assert "`tuku inventado foo`" in res.mensaje


def test_skill_origin_validation_in_frontmatter(tmp_path: Path) -> None:
    ok_vault = _vault(
        tmp_path / "ok",
        {
            **COMPLETO,
            "tuku/agents/asistente/skills/a/SKILL.md": (
                '---\nname: "a"\nx-tuku-origin: "tuku"\n---\n'
            ),
            "tuku/agents/cuñado/skills/b/SKILL.md": (
                '---\nname: "b"\nx-tuku-origin: "user"\n---\n'
            ),
            "tuku/agents/cuñado/skills/c/SKILL.md": '---\nname: "c"\n---\n',
        },
    )
    assert revisar_frontmatter(ok_vault, tipos_validos=VALIDOS).sano

    bad_vault = _vault(
        tmp_path / "bad",
        {
            **COMPLETO,
            "tuku/agents/cuñado/skills/x/SKILL.md": (
                '---\nname: "x"\nx-tuku-origin: "otro"\n---\n'
            ),
            "tuku/agents/cuñado/skills/y/SKILL.md": '---\nname: "y"\nx-tuku-origin:\n---\n',
        },
    )
    rev = revisar_frontmatter(bad_vault, tipos_validos=VALIDOS)
    assert not rev.sano
    assert "tuku/agents/cuñado/skills/x/SKILL.md: error: `x-tuku-origin: otro`" in rev.salida
    assert '"tuku"' in rev.salida and '"user"' in rev.salida
    assert 'tuku/agents/cuñado/skills/y/SKILL.md: error: `x-tuku-origin: ""`' in rev.salida


def test_a_user_chapter_that_grew_too_long_is_a_warning() -> None:
    short = "## El autor\n\n> " + "x" * 2000 + "\n\n- **Quién soy:** Marcela.\n"
    long = "## El autor\n\n- **Quién soy:** " + "x" * 1600 + "\n"

    assert not doctor.revisar_stylebook(short, short).aviso
    found = doctor.revisar_stylebook(long, long)
    assert found.sano and found.aviso
    assert "`## El autor`" in found.salida
