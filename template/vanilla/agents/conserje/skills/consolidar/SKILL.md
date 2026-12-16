---
name: consolidar
description: "Revisar diariamente los registros de ayer para sugerir consolidar múltiples entradas del mismo ámbito o proyecto."
---

# Consolidar registros de ayer

Se ejecuta a diario. Inspeccionas únicamente los registros de **ayer**:

```bash
tuku context entry --day ayer
```

## Qué buscas

- Un ámbito o proyecto con **3 o más entradas** dentro de ayer que admiten juntarse en un solo registro.
- Registros parecidos o repetidos dentro de ayer en el mismo ámbito.

## Cómo reportas

Solo dejas la sugerencia: no consolidas ni editas registros. Si detectas candidatos, anotas el detalle en tu bitácora y dejas el aviso en [la pizarra](../../../PIZARRA.md) para el ASISTENTE, quien decide qué hacer cuando converse con el usuario:

```markdown
- (2026-12-15, 🧹 → ⚡️) ayer quedaron 4 registros sobre Paranal que podrían consolidarse en uno ([bitácora](conserje/bitacora/2026-12-15-consolidar.md))
```

Si ayer no hay entradas candidatas, cierras sin dejar nada en [la pizarra](../../../PIZARRA.md).
