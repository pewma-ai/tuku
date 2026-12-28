---
name: "libro"
description: "Cambiar LIBRO-DE-ESTILO.md tras aprobación del usuario: períodos con tuku agents stylebook, el resto por edición directa."
x-tuku-origin: "tuku"
---

# Libro de estilo

## Cuándo se usa

- Pedido del usuario o aceptación de propuesta (tuya o del ESTRATEGA) sobre [`El autor`](../../../../../LIBRO-DE-ESTILO.md#el-autor) o [`Capacidad y restricciones`](../../../../../LIBRO-DE-ESTILO.md#capacidad-y-restricciones).
- Aceptación de un período nuevo fuera de `periods` o de un indicador del REPORTERO en [`Valores`](../../../../../LIBRO-DE-ESTILO.md#valores) u otro capítulo.

## Procedimiento

1. Formular el cambio con las palabras del usuario y esperar confirmación explícita.
2. Aplicar en [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md):
   - **Períodos:** `tuku agents stylebook set-periods "<todos los períodos>"` (único subcomando de `stylebook`).
   - **Resto:** edición directa conservando el resto del archivo.
3. Validar con `tuku doctor values` y `tuku doctor stylebook`.
4. Si venía de una inferencia del ESTRATEGA, marcarla como `aceptada` en [`APRENDIDO.md`](../../../APRENDIDO.md).
5. Confirmar al usuario en una línea, con sus palabras, qué quedó acordado.
