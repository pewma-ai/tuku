---
name: resumen-dia
description: "Entregar el resumen factual de un día en pocas palabras a partir de tuku context entry."
x-tuku-enabled: false
x-tuku-origin: "tuku"
---

SKILL deshabilitado por ahora, necesita refactor: no ejecutes sus pasos; solo anota la invocación omitida en BITACORA.md, cierra su tarea con `tuku agents done reportero` si aplica, y termina. #Tuku-REFACTOR

# Resumen de un día

Cuando te piden el resumen de un día, lees sus registros y devuelves un parte corto, impersonal y basado exclusivamente en hechos:

```bash
tuku context entry
```

## Reglas

- Cuenta lo registrado ese día con números concretos (pendientes cerrados, pendientes abiertos, hechos por ámbito, señales).
- Sin adornos ni especulación sobre causas o futuro.
- Si el día no tiene registros, indícalo directamente.
