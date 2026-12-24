"""Los enlaces y el Markdown que `sitio/construir.py` adapta para el sitio."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[2] / "sitio" / "construir.py"
spec = importlib.util.spec_from_file_location("construir", SCRIPT)
assert spec and spec.loader
construir = importlib.util.module_from_spec(spec)
spec.loader.exec_module(construir)

PAGES = construir.pages()


@pytest.mark.parametrize(
    ("source", "target", "expected"),
    [
        ("docs/principios.md", "brief.md#los-tres-ejes", "brief.md#los-tres-ejes"),
        ("README.md", "docs/brief.md", "brief.md"),
        ("docs/tutorial/README.md", "../tutorial-pyme/README.md", "../tutorial-pyme/README.md"),
        (
            "docs/tuku.md",
            f"{construir.REPO}/blob/devel/template/vanilla/LIBRO-DE-ESTILO.md",
            "vault/libro-de-estilo.md",
        ),
        ("README.md", "LICENSE", f"{construir.REPO}/blob/devel/LICENSE"),
        ("README.md", "https://pewma.ai", "https://pewma.ai"),
    ],
)
def test_enlaces(source: str, target: str, expected: str) -> None:
    assert construir.rewrite_target(target, source, PAGES) == expected


def test_enlace_a_un_archivo_inexistente_detiene_la_construccion() -> None:
    with pytest.raises(SystemExit, match="no-existe"):
        construir.rewrite_target("no-existe.md", "README.md", PAGES)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Pregunta:\n- uno\n- dos", "Pregunta:\n\n- uno\n- dos"),
        ("> Pregunta:\n> - uno", "> Pregunta:\n>\n> - uno"),
        ("#todo: completar", "\\#todo: completar"),
        ("`[a](no-existe.md)`", "`[a](no-existe.md)`"),
        ("```\n[a](no-existe.md)\n#x\n```", "```\n[a](no-existe.md)\n#x\n```"),
    ],
)
def test_markdown(text: str, expected: str) -> None:
    assert construir.rewrite(text, "README.md", PAGES) == expected


def test_el_vault_de_prueba_queda_fuera() -> None:
    assert not [path for path in PAGES if "vault-inicial" in path]


def test_la_portada_omite_los_datos_de_contacto() -> None:
    readme = (SCRIPT.parents[1] / "README.md").read_text(encoding="utf-8")
    home = construir.without_contact_data(readme)
    assert "@gmail.com" not in home and "linkedin" not in home and "orcid" not in home
    assert "## Licencia" in home


def test_el_menu_incluye_todas_las_paginas() -> None:
    menu = construir.toml(construir.navigation(PAGES))
    assert not [page for page in PAGES.values() if f'"{page}"' not in menu]


def test_instalar_y_actualizar_salen_de_la_portada_a_su_pagina() -> None:
    readme = (SCRIPT.parents[1] / "README.md").read_text(encoding="utf-8")
    home, split = construir.split_home(readme)
    assert "curl" not in home and "## Cómo funciona" in home
    assert "curl" in split["instalar.md"]
    assert split["actualizar.md"].startswith("# Actualizar\n")
    target = construir.rewrite_target("../README.md#instalar", "docs/brief.md", PAGES)
    assert target == "instalar.md"


def test_la_apertura_se_intercala_en_la_portada() -> None:
    home = "# TUKU\n\nQué es.\n\nQué es y para quién, en el brief.\n\n## Cómo funciona\n"
    opening = "Promesa.\n\n## Empieza aquí\n\n- uno\n"
    assert construir.with_opening(home, opening) == (
        "# TUKU\n\nPromesa.\n\nQué es.\n\n## Empieza aquí\n\n- uno\n\n## Cómo funciona\n"
    )
