"""Los Valores del libro de estilo: el bloque YAML que leen `tuku` y el agente."""

from __future__ import annotations

from pathlib import Path

import pytest

from tuku.config import (
    ValoresInvalidos,
    leer_preferencias,
    problemas_de_valores,
    valores_del_libro,
)
from tuku.doctor import revisar_valores

LIBRO = """# Libro de estilo

## Registro

> [!example] Ejemplo
> - [personal](p.md): (09:40) Pagué en Previred.

## Valores

```yaml
scope_default: casa
context_since_days: 5
horizons: [este turno, fin de mes]
scope_suggestion: {mentions: 3, days: 10}
```
"""


def test_los_valores_del_libro_mandan_y_lo_que_falta_es_de_fabrica() -> None:
    p = leer_preferencias(texto=LIBRO)
    assert p.ambito_por_defecto == "casa"
    assert p.context_since_days == 5
    assert p.horizontes == ("este turno", "fin de mes")
    assert p.sugerencia == (3, 10)
    assert p.window_days == 7 and p.archive_weeks == 2


def test_un_libro_sin_valores_usa_los_de_fabrica() -> None:
    assert valores_del_libro("# Libro\n") == {}
    assert leer_preferencias(texto="# Libro\n").horizontes[0] == "esta semana"


def test_un_bloque_que_no_es_yaml_se_rechaza_y_doctor_lo_dice() -> None:
    roto = "## Valores\n\n```yaml\nwindow_days: [7\n```\n"
    with pytest.raises(ValoresInvalidos):
        valores_del_libro(roto)
    assert not revisar_valores(roto).sano
    assert leer_preferencias(texto=roto).window_days == 7


def test_un_valor_invalido_es_error_y_rige_el_de_fabrica() -> None:
    assert problemas_de_valores({"window_days": "siete"})
    libro = "## Valores\n\n```yaml\nwindow_days: siete\narchive_weeks: 3\n```\n"
    p = leer_preferencias(texto=libro)
    assert (p.window_days, p.archive_weeks) == (7, 3)
    assert "window_days" in revisar_valores(libro).salida


def test_doctor_revisa_el_formato_de_cada_valor_y_las_claves(tmp_path: Path) -> None:
    vault = tmp_path
    (vault / "ambitos" / "personal").mkdir(parents=True)
    libro = (
        "## Valores\n\n```yaml\nwindow_day: 7\nhorizons: []\nscope_default: casa\n"
        "scope_suggestion: {menciones: 2}\n```\n"
    )
    salida = revisar_valores(libro, vault).salida
    assert "`window_day` no es un valor" in salida
    assert "`horizons` debe ser una lista" in salida
    assert "`scope_default: casa` no es un ámbito" in salida
    assert "`scope_suggestion` debe ser" in salida
    bien = "## Valores\n\n```yaml\nscope_default: personal\nwindow_days: 7\n```\n"
    assert revisar_valores(bien, vault).sano


def test_se_exige_un_vault_y_se_nombra_lo_que_falta(tmp_path: Path) -> None:
    from tuku.config import VaultInvalido, archivo_vault, exigir_vault

    with pytest.raises(VaultInvalido) as exc:
        archivo_vault(tmp_path, "LIBRO-DE-ESTILO.md")
    assert "no parece un vault de TUKU" in str(exc.value)

    with pytest.raises(VaultInvalido, match="no es un vault de TUKU"):
        exigir_vault(tmp_path)
    with pytest.raises(VaultInvalido):
        exigir_vault(tmp_path / "no-existe")

    (tmp_path / "AHORA.md").write_text("", encoding="utf-8")
    exigir_vault(tmp_path)  # un vault incompleto se acepta


def test_author_es_un_texto_opcional() -> None:
    libro = "## Valores\n\n```yaml\nauthor: jpgil\n```\n"
    assert leer_preferencias(texto=libro).autor == "jpgil"
    assert leer_preferencias(texto="# Libro\n").autor is None
