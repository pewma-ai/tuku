---
name: libro
description: "Actualizar LIBRO-DE-ESTILO.md con tuku assistant stylebook tras la aprobación explícita del usuario."
---

# Libro de estilo

El [libro de estilo](../../../../LIBRO-DE-ESTILO.md) es del usuario: nunca se modifica sin su sí explícito. Todo cambio que haces sobre el libro pasa por `tuku assistant stylebook` (consulta `tuku assistant stylebook -h` para ver sus subcomandos y parámetros).

## Cuándo se usa

- Cuando el usuario pide cambiar cómo trabajas con él o acepta una propuesta tuya o del estratega para el capítulo [El autor](../../../../LIBRO-DE-ESTILO.md#el-autor).
- Cuando acepta un período nuevo que `periods` no incluye: `tuku assistant stylebook set-periods "<todos>"`.
- Cuando acepta un indicador propuesto por el contralor u otro ajuste en los valores o capítulos del libro.

## Procedimiento

1. Formula el cambio propuesto con las palabras del usuario y espera su confirmación.
2. Ejecuta el subcomando correspondiente de `tuku assistant stylebook`.
3. Si el cambio venía de una inferencia ofrecida por el estratega, avísale o deja constancia para marcarla como `aceptada` en [`APRENDIDO.md`](../../../APRENDIDO.md).
4. Confirma al usuario en una línea, con sus palabras, qué quedó acordado.
