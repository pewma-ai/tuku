---
name: ofrecer
description: "Ofrecer al usuario inferencias que cambiarían cómo trabaja el equipo y actualizar su estado tras la respuesta."
---

# Ofrecer una inferencia

Una inferencia que cambiaría cómo trabaja el equipo con el usuario («revisa los planes el lunes temprano») no se escribe en el libro de estilo por tu cuenta: se la ofreces primero.

## Procedimiento

1. Marca la inferencia como ofrecida:

```bash
tuku assistant learn mark "<la regla>" --status ofrecida
```

Esto deja en [`BITACORA.md`](../../../BITACORA.md) la pregunta como `- [ ]`, y el asistente se la hace al usuario con sus palabras.

2. Tras la respuesta del usuario:
   - Si dice que **sí**, la regla pasa al capítulo [El autor](../../../../LIBRO-DE-ESTILO.md#el-autor) del libro de estilo (mediante el asistente) y la marcas como aceptada:

```bash
tuku assistant learn mark "<la regla>" --status aceptada
```

   - Si dice que **no**, la marcas como descartada:

```bash
tuku assistant learn mark "<la regla>" --status descartada
```
