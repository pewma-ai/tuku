# Reglas de las notas

Vale para todo lo que cuelga de `notas/`.

## Antes de escribir una nota

Lee el capítulo [Nota](../LIBRO-DE-ESTILO.md#nota) del libro de estilo una vez por sesión, antes de crear una: dice qué es una nota y cómo es su frontmatter.

## Reglas de agente de notas

1. **Una nota se crea con `tuku note create`**, que escribe el archivo, su frontmatter y la constancia del día. No se crea a mano.
2. **`## Ver además` dice por qué conviene seguir cada enlace.** El texto de la nota ya enlaza lo que nombra; esta sección conecta lo que el texto no dice por sí solo, y cada enlace lleva el motivo que lo hace útil: «sus plazos condicionan los de esta nota», y no «mencionada en el cuerpo».
3. **El ámbito va en `scope`, y en `## Ver además` solo con motivo.** `--scope abasteduc --why "son las personas estratégicas para abasteduc"` escribe ambos. Sin motivo que dar, solo `--scope`.
