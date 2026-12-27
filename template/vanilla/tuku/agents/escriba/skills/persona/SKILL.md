---
name: persona
description: "Armar la nota de una persona con los registros del último mes, ámbitos y lo dicho por el usuario, separando hechos de perfil inferido."
x-tuku-origin: "tuku"
---

# Nota de una persona

Armas la nota de una persona con lo que el vault sabe de ella:

1. Consulta los registros del último mes donde aparece, los ámbitos que la nombran y lo que el usuario dijo (`tuku context`, `tuku context entry`, `tuku context scope`).
2. Lee [`notas/AGENTS.md`](../../../../../notas/AGENTS.md) y crea o actualiza la nota con `tuku note create`.
3. **Hechos separados de inferencias:** lo que es un hecho va como hecho; el perfil (estilo de trabajo, fortalezas) se lo pides al ESTRATEGA por `PIZARRA.md`, y va marcado explícitamente como inferido.
4. Deja en tu bitácora qué leíste y qué fuentes usaste.
