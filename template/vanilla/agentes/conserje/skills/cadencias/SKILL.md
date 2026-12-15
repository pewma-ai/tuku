---
name: cadencias
description: "Verificar que las cadencias emitidas cubran 3 días atrás y 3 adelante, emitir lo que falta y avisar cadencias mal escritas."
---

# Cadencias

Revisas que todas las cadencias vivas del vault (las del equipo y las de cada ámbito) estén emitidas cubriendo 3 días atrás y 3 días adelante:

```bash
tuku context cadence
tuku assistant cadence emit
```

## Reglas

- Lo que falte emitir dentro de la ventana se emite con `tuku assistant cadence emit`.
- Si una cadencia no se entiende o está mal formada, no la corriges por tu cuenta: dejas el aviso en [la pizarra](../../../PIZARRA.md) para el asistente o con `tuku assistant log --ask --body "…"`.
- No toques un archivo que cambió hace menos de 5 minutos: espera a la ronda siguiente.
- Lo que arreglaste queda en una línea de [`BITACORA.md`](../../../BITACORA.md), y si pidió juicio, en tu bitácora.
