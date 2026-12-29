# La guía de estilo de PEWMA.AI en Zensical

Cómo se aplica la [guía de estilo de PEWMA.AI](guia-de-estilo-pewma.md) a una documentación hecha con [Zensical](https://zensical.org). El sitio de Tuku es la implementación de referencia: [`estilo.css`](estilo.css) y [`zensical.toml`](zensical.toml).

## Llevarla a otro proyecto

1. Copia `estilo.css` a la carpeta de páginas (`docs_dir`).
2. Pon esto en `zensical.toml`:

```toml
[project]
extra_css = ["estilo.css"]

[project.theme]
variant = "classic"
language = "es"
font = false

[[project.theme.palette]]
scheme = "default"
primary = "custom"
accent = "custom"

[project.markdown_extensions]
admonition = {}
"pymdownx.quotes" = { callouts = true }
```

- **`variant = "classic"`:** `estilo.css` está probado con esta variante, en Zensical 0.1.8.
- **`font = false`:** `estilo.css` pide las fuentes a Google con cursiva y tamaño óptico. Si Zensical también las pide, trae otra versión con el mismo nombre.
- **`primary` y `accent` en `custom`:** los colores propios se aplican solo con esa combinación.
- **`callouts = true`:** convierte los `> [!tip]` de Obsidian y GitHub en recuadros.

## Qué se escribe y qué se ve

Todo es Markdown común, que también se lee bien en Obsidian y en GitHub.

| Se escribe | Se ve |
| --- | --- |
| `> [!tip] Dile a tu agente` | Voz |
| `> [!example] AHORA.md de Andrea` | Hoja |
| `> [!check]`, `> [!note]`, `> [!info]` y los demás tipos | Nota |
| `> [!warning]` | Alerta en ocre |
| `> [!danger]`, `> [!failure]`, `> [!bug]` | Alerta en granate |
| `> [!success]` | Alerta en oliva |
| `> frase`, sin tipo | Bajada |
| `**[Instalar Tuku](instalar.md)**` al comienzo de un párrafo | Botón |
| `---` y después uno o más párrafos | Cierre centrado |

El cierre de la portada de Tuku se escribe así:

```markdown
---

Si llevas trabajo, casa y proyectos a la vez, el momento de sacarlos de tu cabeza es ahora.

**[Instalar Tuku](instalar.md)**
```

Dos cuidados:

- **`---` se reserva para el cierre:** centra todos los párrafos que lo siguen en la página.
- **La negrita en un enlace se reserva para el botón:** dentro de una frase, un enlace va sin negrita, porque también podría tomar esa forma.

## Cómo está hecho `estilo.css`

- **Los colores tienen nombre:** están arriba, como variables `--pewma-*` con el nombre que les da la guía, y ahí mismo se conectan con las `--md-*` del tema. Los fondos de las alertas y el blanco se escriben donde se usan.
- **Un recuadro se define con tres variables:** `--callout` (título), `--callout-filete` (filete) y `--callout-fondo` (fondo). Un tipo nuevo cambia solo las que necesita:

```css
.md-typeset .admonition[class].question {
  --callout: var(--pewma-ocre);
}
```

- **El `[class]` del selector es necesario:** le da más peso que a los colores que el tema trae para cada tipo.

## Lo que se ve fuera de la página

- **Ícono:** [`favicon.svg`](favicon.svg), la inicial en tinta sobre papel con su filete terracota.
- **Enlace compartido:** [`overrides/main.html`](overrides/main.html) pone título, descripción e imagen ([`og.png`](og.png), 1200 × 630, en Georgia).
- **Página que no existe:** [`overrides/404.html`](overrides/404.html).

## Cambiar el estilo

1. Cambia primero la guía y después `estilo.css`.
2. Mira el resultado con `uv run sitio/construir.py serve`, en <http://localhost:8000>.
3. Revisa la portada, un capítulo del tutorial, la página del comando `tuku` (código y listas largas) y el libro de estilo (notas), también en el ancho de un teléfono.
4. Al subir la versión de Zensical en [`construir.py`](construir.py), repite el paso 3: `estilo.css` depende de las clases del tema.
