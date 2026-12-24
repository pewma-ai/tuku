---
type: "Design"
title: "Buenas prácticas de Python"
description: "Intención del autor de escribir las buenas prácticas del código de TUKU, como el uso de pydantic."
status: "borrador"
progress: 0
Created: "2026-12-24"
Updated: "2026-12-24"
---

# Buenas prácticas de Python

Pendiente para otra sesión.

Intención: escribir las buenas prácticas del código Python de TUKU, por ejemplo modelar los datos con `pydantic`. El código vivirá dentro del vault y el autor podrá modificarlo, así que las prácticas guían tanto al que desarrolla TUKU como al agente que cambia un script.

Punto de partida:

- Las [reglas de implementación](../../DEVEL.md#reglas-de-implementación-src) ya fijan las capas, el idioma del código y la lectura de configuración.
- `pydantic` está declarado en [`pyproject.toml`](../../pyproject.toml) y `src/` todavía no lo importa.
