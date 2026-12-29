---
name: ofrecer
description: "Ofrecer al usuario inferencias que cambiarían cómo trabaja el equipo y actualizar su estado tras la respuesta."
x-tuku-enabled: false
x-tuku-origin: "tuku"
---

SKILL deshabilitado por ahora, necesita refactor: no ejecutes sus pasos; solo anota la invocación omitida en BITACORA.md, cierra su tarea con `tuku agents done estratega` si aplica, y termina. #Tuku-REFACTOR

# Ofrecer una inferencia

Una inferencia que cambiaría cómo trabaja el equipo con el usuario («revisa los planes el lunes temprano») no se escribe en el libro de estilo por tu cuenta: se la ofreces primero.

## Procedimiento

1. Cambia el estado de la inferencia en `APRENDIDO.md` a `ofrecida` y deja la pregunta en `PIZARRA.md` para el ASISTENTE, quien se la hace al usuario con sus palabras.

2. Tras la respuesta del usuario:
   - Si dice que **sí**, la regla pasa al capítulo [El autor](../../../../../LIBRO-DE-ESTILO.md#el-autor) del libro de estilo (mediante el ASISTENTE) y cambias su estado en `APRENDIDO.md` a `aceptada`.
   - Si dice que **no**, cambias su estado en `APRENDIDO.md` a `descartada`.
