# Guía de estilo de PEWMA.AI

La identidad visual de [pewma.ai](https://pewma.ai) y de los sitios de sus proyectos. Vale para cualquier medio; cómo se implementa en la documentación está en [Aplicación en Zensical](guia-de-estilo-zensical.md).

## El carácter

PEWMA.AI se presenta como una página bien impresa: papel claro, tinta oscura, una sola letra y un color de tierra que aparece poco.

- **La letra lleva la identidad.** Tamaño, peso y espacio ordenan la página antes que cajas, sombras o íconos.
- **Un acento.** El terracota señala un título o algo que se puede pulsar.
- **Cada adorno dice algo.** Un color, un filete o una cursiva tiene un significado fijo, el mismo en todas las páginas.

## Color

### Base

| Nombre | Valor | Uso |
| --- | --- | --- |
| Papel | `#FDFDFD` | Fondo de la página |
| Tinta | `#2C3E50` | Título principal, negritas, código |
| Pizarra | `#596A7B` | Texto corrido, menús, texto secundario |
| Terracota | `#D35400` | Títulos de sección, filetes |

### Apoyo

| Nombre | Valor | Uso |
| --- | --- | --- |
| Arcilla | `#B34700` | Terracota para leer y pulsar: enlaces, botones, página activa |
| Greda | `#FBF3EC` | Fondo de la voz de una persona |
| Lino | `#F8F5F0` | Fondo de código, buscador y encabezado de una hoja |
| Arena | `#E3DBD0` | Bordes, líneas de tablas, subrayado de enlaces |

### Estado

| Nombre | Valor | Fondo | Uso |
| --- | --- | --- | --- |
| Ocre | `#8A6100` | `#FBF5E6` | Precaución |
| Granate | `#9B2C2C` | `#FAEEEC` | Peligro, falla |
| Oliva | `#5C6632` | `#F4F5EA` | Logro |

### Contraste

El texto normal necesita al menos 4,5:1 sobre su fondo, y el texto grande, 3:1 ([WCAG 2.2, nivel AA](https://www.w3.org/TR/WCAG22/#contrast-minimum)). Texto grande es desde 24 px, o desde 18,7 px en negrita.

| Combinación | Contraste | Sirve para |
| --- | --- | --- |
| Pizarra sobre papel | 5,5:1 | Todo texto |
| Arcilla sobre papel | 5,4:1 | Todo texto |
| Arcilla sobre greda | 5,0:1 | Todo texto |
| Terracota sobre papel | 4,1:1 | Texto grande y filetes |

Por eso hay dos terracotas: `#D35400` se mira, `#B34700` se lee.

## Tipografía

**Merriweather** para todo, con Georgia de reserva. **JetBrains Mono** solo para código, comandos y nombres de archivo.

Se cargan los pesos 300 a 700, la cursiva y el eje de tamaño óptico (`opsz`), que adapta el dibujo de la letra al tamaño en que se usa. Sin el archivo de la cursiva, el navegador la imita inclinando la redonda.

Los tamaños son proporciones del texto corrido, que mide 17 px en pantalla.

| Elemento | Tamaño | Peso | Color | Detalle |
| --- | --- | --- | --- | --- |
| Título principal | 2,2 | 400 | Tinta | Espaciado 0,02 em y filete terracota corto debajo |
| Sección | 1,2 | 700 | Terracota | Mayúsculas, espaciado 0,07 em |
| Subsección | 1,1 | 700 | Tinta | Minúsculas |
| Bajada | 1,15 | 300 | Pizarra | Una o dos líneas bajo el título principal |
| Texto | 1 | 300 | Pizarra | Interlineado 1,8 |
| Negrita | 1 | 700 | Tinta | Más oscura que el texto que la rodea |
| Código | 0,82 | 400 | Tinta | Sobre lino |

- **Medida:** unos 75 caracteres por línea.
- **Aire:** antes de una sección va cerca del triple del espacio que la separa de su texto.
- **Alineación:** a la izquierda. Se centra solo el cierre de una página.
- **Mayúsculas:** en secciones y botones, puestas por el estilo; el texto fuente se escribe normal.
- **Cifras en tablas:** de ancho fijo, para que las columnas calcen.

En una portada con poco texto, como la de pewma.ai, los títulos crecen: 2,4 el principal y 1,4 las secciones.

## Componentes

### Enlaces y botones

Un enlace va en arcilla con un subrayado fino color arena, que toma el color del enlace al pasar el cursor.

Un botón va en arcilla con letra blanca, negrita, mayúsculas y esquinas de 4 px; al pasar el cursor cambia a tinta. Lleva una sola acción, con un verbo: «Conversemos», «Instalar Tuku». Una segunda opción al lado va como enlace.

### Recuadros

| Recuadro | Forma | Qué dice |
| --- | --- | --- |
| Voz | Fondo greda, filete izquierdo terracota, cursiva | Lo que una persona dice |
| Hoja | Fondo blanco, borde arena, nombre sobre lino | El contenido de un archivo |
| Nota | Filete izquierdo pizarra, sin fondo | Una aclaración o un resultado esperado |
| Alerta | Filete y título en su color de estado, sobre su fondo | Precaución, peligro o logro |

El título va arriba, pequeño y en negrita. Los recuadros van sin ícono y sin sombra.

### Tablas

Solo líneas horizontales: tinta arriba, arena entre filas y al final.

### Cierre

Una página que invita a algo termina con una frase centrada, más grande que el texto, y un botón debajo. Es el final de pewma.ai, con el botón «Conversemos».

## Antes de publicar

- El terracota está solo en títulos y filetes; lo que se pulsa va en arcilla.
- Cada color está en las tablas de esta guía.
- La cursiva es la de Merriweather.
- El texto normal cumple 4,5:1.
- La página se lee en un teléfono sin desplazarse hacia los lados.

## Por alinear en pewma.ai

- Cargar la cursiva de Merriweather: hoy el navegador la imita.
- Pasar a arcilla el botón «Conversemos» y las frases destacadas del texto, que usan terracota.
