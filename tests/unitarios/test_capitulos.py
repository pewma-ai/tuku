"""Los capítulos `##` con una sola tabla que leen los comandos."""

from __future__ import annotations

from tuku import capitulos

TEXTO = """---
type: Style Guide
---

# Libro

Antes del primer capítulo.

## Uno

| A | B |
| --- | --- |
| `x` | 1 |

### Subtítulo libre

Prosa.

## Dos

```markdown
## No soy un capítulo

| fila | de ejemplo |
```

![Otro](reglas/otro.md) y de nuevo ![Otro](reglas/otro.md)

| C |
| --- |
| `y` |

Separada por prosa.

| D |
| --- |
"""


def test_los_capitulos_se_piden_por_nombre_y_traen_sus_tablas() -> None:
    nombres = [c.nombre for c in capitulos.separar(TEXTO)]
    assert nombres == ["Uno", "Dos"], (
        "una valla no abre capítulo y lo anterior a `##` no es de nadie"
    )
    assert capitulos.capitulo(TEXTO, "Tres") is None
    assert capitulos.capitulo(TEXTO, "Uno").linea == 9  # type: ignore[union-attr]

    dos = capitulos.capitulo(TEXTO, "Dos")
    assert dos is not None and dos.tablas() == [[["C"], ["`y`"]], [["D"]]], (
        "la prosa separa las tablas y la valla no cuenta"
    )
