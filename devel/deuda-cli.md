---
type: "Design"
title: "Deuda del CLI: lo que falta decidir"
description: "La validación del `type` y las incoherencias del CLI que esperan decisión."
status: "borrador"
progress: 0
Created: "2026-12-24"
Updated: "2026-12-29"
origin: "Contraste de docs/tuku.md con el código (9e6ce67)"
---

# Deuda del CLI: lo que falta decidir

[`docs/tuku.md`](../docs/tuku.md) describe lo que el comando hace. Aquí queda lo que todavía dice otra cosa. Cada punto sale de la lista al corregirse.

## Por implementar

- **Validar el `type`.** [`doctor.py`](../src/tuku/doctor.py) toma los tipos válidos del capítulo «Formato OKF» del libro de estilo, que ya no existe, así que solo exige que `type` exista. Falta decidir si la lista vuelve al libro, pasa al código o se borra la validación.

## Incoherencias por decidir

- **`tuku agents due --json`** contradice las [reglas de implementación](../DEVEL.md#reglas-de-implementación-src): una sola salida en prosa, sin `--json`.
- **Hora de una tarea sin hora.** `tuku agents day` la completa con `day_starts`; `due` y `take` asumen las 06:00. Difieren si el autor cambia `day_starts`.
