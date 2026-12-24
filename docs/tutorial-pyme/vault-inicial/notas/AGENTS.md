# Reglas de las notas

Vale para todo lo que cuelga de `notas/`. Una nota guarda lo que vale más allá de un día: una idea, un dato, un acuerdo, una persona.

## Antes de escribir una nota

Lee el capítulo [Nota](../LIBRO-DE-ESTILO.md#nota) del libro de estilo una vez por sesión, antes de crear una: dice qué es una nota y cómo es su frontmatter.

## Reglas de agente de notas

1. **Una nota se crea con `tuku note create`**, que escribe el archivo, su frontmatter y la constancia del día. Con `--scope` solo si pertenece a un ámbito, y sin `--scope` si no (nunca `--scope personal` por defecto); y un `--alias` por cada nombre con que se la nombra: la sigla de una persona, «don Rodolfo». Agrega también `keywords: ["a", "b"]` (en una sola línea) en el frontmatter de toda nota que crees o edites para facilitar su búsqueda.
2. **Una idea cruda queda cruda, pero conectada.** Una captura de pocas líneas se guarda como se dijo, sin síntesis. Se ordena cuando crece.
3. **La primera frase dice qué es y por qué importa:** «Gloria Araneda es la contraparte de Importadora Andina para la mercadería de marzo». Con ella decide quien lee si abre la nota entera.
4. **Antes de crear o ampliar una nota, relee lo que el vault cuenta del tema.** Si es nueva, `tuku context entry --since 28` trae el último mes; si ya existe, `--since` con la fecha de su `updated` trae solo lo posterior. Lo que cuentan entra con su fecha («el 10 de agosto pidió 200 cuadernos»), y no como resumen sin fuente.
5. **En una nota infieres, y lo rotulas como educated guess.** Es tu trabajo: usa tu criterio. En una persona, la sección «Perfil y dinámica de trabajo (educated guess)» dice su estilo operativo (ritmo, autonomía, rigor), cómo se relaciona con el usuario (canales, claridad, cómo responde) y en qué aporta más, y cierra con cuándo recurrir a ella. La inferencia es honesta y profesional, se apoya en interacciones reales con su fecha, y nunca contradice lo registrado ni inventa un cargo. Quien lea distingue así lo contado de lo pensado.
6. **`## Ver además` dice para qué sirve seguir cada enlace.** El texto ya enlaza lo que nombra; esta sección conecta lo que el texto no dice por sí solo, y cada motivo empieza con «para»: «`[Gloria](gloria.md)`: para saber con quién cerrar los plazos de marzo», y no «mencionada en el cuerpo». Las notas forman una red, como un Zettelkasten: antes de crear una, busca en `notas/` las que se relacionan y enlázalas aquí, tenga o no ámbito. Los enlaces van en el `--body`, en una sección `## Ver además` al final, y con `--scope` y `--why` `tuku` suma a esa sección el enlace al ámbito. Se omite solo cuando todavía no hay nada que enlazar.
7. **El ámbito va en `scope`, y en `## Ver además` solo con motivo.** `--scope abasteduc --why "para ver quiénes son las personas estratégicas de abasteduc"` escribe ambos. Sin motivo que dar, solo `--scope`.
8. **Una nota que deja de estar vigente se archiva con `tuku note archive`** (con `--superseded-by RUTA` si otra la reemplaza): la mueve a `notas/ARCHIVADOS/`, marca `status: deprecated` en su frontmatter y recalcula todos los enlaces del vault sin perder historia.
