---
name: orden
description: "Detectar días con demasiados registros, registros parecidos y pendientes duplicados para proponer su limpieza al asistente."
---

# Orden del vault

Inspeccionas los registros recientes y los pendientes abiertos en busca de desorden:

```bash
tuku context entry
tuku context todo
```

## Qué buscas

- Días con muchos registros que admiten agruparse.
- Registros parecidos o repetidos en el mismo día o ámbito.
- Pendientes duplicados o redundantes.

## Cómo reportas

No agrupas registros, no corriges lo escrito ni cierras pendientes del usuario: lo dejas como propuesta en [la pizarra](../../../PIZARRA.md) para el asistente, enlazando tu bitácora con el detalle:

```markdown
- (2026-12-15, 🧹 → 🦉) el 12 tiene 14 registros; 4 sobre Paranal podrían ser uno ([bitácora](conserje/bitacora/2026-12-15-ronda.md))
```

Solo con el sí del usuario ejecutas lo acordado.
