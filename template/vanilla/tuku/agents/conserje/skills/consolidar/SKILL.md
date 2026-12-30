---
name: consolidar
description: "Revisar diariamente los registros de ayer para sugerir consolidar múltiples entradas del mismo ámbito o proyecto."
x-tuku-gate: "tuku agents gate consolidar"
x-tuku-origin: "tuku"
---

# Consolidar registros de ayer

`tuku agents gate consolidar` cuenta a diario los registros de ayer y te llama solo si un ámbito tiene 3 o más, o dos iguales. Inspeccionas únicamente los registros de **ayer**, en los ámbitos que nombra:

```bash
tuku context entry --day ayer
```

## Qué buscas

- Un ámbito o proyecto con **3 o más entradas** dentro de ayer que admiten juntarse en un solo registro.
- Registros parecidos o repetidos dentro de ayer en el mismo ámbito.

## Cómo reportas

Solo dejas la sugerencia: no consolidas ni editas registros. Si detectas candidatos, anotas el detalle en tu bitácora y dejas el aviso en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`:

```markdown
- (2026-12-15, 🧹 → usuario) ayer quedaron 4 registros sobre Colegio Los Robles que podrían consolidarse en uno ([bitácora](conserje/bitacora/2026-12-15-consolidar.md))
```

Si ayer no hay entradas candidatas, cierras sin dejar nada en `PIZARRA.md`.
