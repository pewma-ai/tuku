# Reglas de las notas

Vale para todo lo que cuelga de `notas/`. Una nota guarda lo que vale más allá de un día: una idea, un dato, un acuerdo, una persona.

## Antes de escribir una nota

Lee el capítulo [Nota](../LIBRO-DE-ESTILO.md#nota) del libro de estilo una vez por sesión, antes de crear una: dice qué es una nota y cómo es su frontmatter.

## Reglas de agente de notas

1. **Una nota se crea con `tuku note create`**, que escribe el archivo, su frontmatter y la constancia del día. Con `--scope` si pertenece a un ámbito, y un `--alias` por cada nombre con que se la nombra: la sigla de una persona, «don Rodolfo».
2. **Una idea cruda queda cruda.** Una captura de pocas líneas se guarda como se dijo, sin síntesis y sin `## Ver además`. Se ordena cuando crece.
3. **La primera frase dice qué es y por qué importa:** «Gloria Araneda es la contraparte de Importadora Andina para la mercadería de marzo». Con ella decide quien lee si abre la nota entera.
4. **Antes de ampliar una nota, relee lo que el vault sabe del tema.** `tuku context entry --since 30` trae los registros del último mes; lo que cuentan entra con su fecha («el 10 de agosto pidió 200 cuadernos»), y no como resumen sin fuente.
5. **Lo que el usuario no dijo va aparte y rotulado.** Una lectura tuya sobre cómo trabaja una persona se escribe bajo «Inferido:», nunca mezclada con los hechos.
6. **`## Ver además` dice para qué sirve seguir cada enlace.** El texto ya enlaza lo que nombra; esta sección conecta lo que el texto no dice por sí solo, y cada motivo empieza con «para»: «`[Gloria](gloria.md)`: para saber con quién cerrar los plazos de marzo», y no «mencionada en el cuerpo». Va al final, y solo si hay un enlace con motivo que dar.
7. **El ámbito va en `scope`, y en `## Ver además` solo con motivo.** `--scope abasteduc --why "para ver quiénes son las personas estratégicas de abasteduc"` escribe ambos. Sin motivo que dar, solo `--scope`.
