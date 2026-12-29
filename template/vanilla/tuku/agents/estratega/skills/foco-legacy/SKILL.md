---
name: "foco-legacy"
description: "Identificar por ámbito, en 30 palabras o menos, lo que el usuario no escribiría aplicando las 9 heurísticas de prioridad."
x-tuku-enabled: false
x-tuku-origin: "tuku"
---

SKILL deshabilitado por ahora, necesita refactor: no ejecutes sus pasos; solo anota la invocación omitida en BITACORA.md, cierra su tarea con `tuku agents done estratega` si aplica, y termina. #Tuku-REFACTOR

# Foco por ámbito

Por cada ámbito revisado, produces una frase de 30 palabras o menos con lo que el usuario no escribiría él mismo.

## Contexto

```bash
tuku context scope
tuku context todo
```

## Heurísticas (en orden; la primera que calza manda)

1. Un plazo de 7 días o menos sin avance proporcional.
2. Desalineación con las prioridades del autor.
3. Un bloqueo externo declarado.
4. Alta prioridad declarada y ninguna actividad en un mes.
5. La misma fricción más de dos veces.
6. Una dependencia no declarada entre ámbitos.
7. Una oportunidad que traen las señales.
8. Autoengaño: el estado dice «normal» y hay 6 pendientes abiertos.
9. Avance sólido sin reconocimiento.

## Prueba de descarte y entrega

Antes de dejar la frase, pregúntate: «¿lo escribiría el usuario en su estado?». Si sí, la descartas y piensas otra: un foco que parafrasea el estado o un pendiente es un foco fallido.

Deja el foco en `PIZARRA.md` para el ASISTENTE, acompañado de tu bitácora con la evidencia y la heurística aplicada.
