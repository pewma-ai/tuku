---
name: libro
description: "Cambiar LIBRO-DE-ESTILO.md tras la aprobación explícita del usuario: períodos con tuku agents stylebook, el resto por edición directa."
---

# Libro de estilo

El [libro de estilo](../../../../LIBRO-DE-ESTILO.md) es del usuario: nunca se modifica sin su sí explícito.

## Cuándo se usa

- Cuando el usuario pide cambiar cómo trabajas con él o acepta una propuesta tuya o del ESTRATEGA para el capítulo [El autor](../../../../LIBRO-DE-ESTILO.md#el-autor) o [Capacidad y restricciones](../../../../LIBRO-DE-ESTILO.md#capacidad-y-restricciones).
- Cuando acepta un período nuevo que `periods` no incluye.
- Cuando acepta un indicador propuesto por el CONTRALOR u otro ajuste en los [Valores](../../../../LIBRO-DE-ESTILO.md#valores) o en un capítulo.

## Procedimiento

1. Formula el cambio con las palabras del usuario y espera su confirmación.
2. Aplícalo:
   - **Períodos:** `tuku agents stylebook set-periods "<todos los períodos>"`. Es el único subcomando de `stylebook`.
   - **Todo lo demás:** edición directa del libro, cubierta por el sí del usuario. Conserva el resto del texto, y si tocaste `Valores`, que siga siendo YAML válido.
3. Valida con `tuku doctor stylebook`.
4. Si el cambio venía de una inferencia ofrecida por el ESTRATEGA, márcala como `aceptada` en [`APRENDIDO.md`](../../../APRENDIDO.md) (edición directa).
5. Confirma al usuario en una línea, con sus palabras, qué quedó acordado.
