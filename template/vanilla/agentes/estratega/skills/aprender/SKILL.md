---
name: aprender
description: "Consultar y registrar inferencias sobre el usuario en APRENDIDO.md con evidencia repetida de al menos dos registros."
---

# Aprender

[`APRENDIDO.md`](../../../APRENDIDO.md) guarda lo que infieres del usuario y de sus proyectos, cada inferencia con los registros que la sostienen.

## Consultar lo aprendido

Corre `tuku context learned` cuando vayas a redactar un plan, sugerir algo o dudes qué pensaría el usuario.

## Registrar una inferencia

Anotas una inferencia solo con evidencia de los registros y cuando el patrón se repite: dos o más registros que dicen lo mismo, nunca un hecho que pasó una vez.

```bash
tuku assistant learn --body "la regla, en una línea" --evidence "AAAA-MM-DD: el registro, tal cual" --evidence "AAAA-MM-DD: otro registro" [--topic tema]
```

- Sin evidencia el comando la rechaza.
- Si la inferencia ya existía, el comando suma la evidencia nueva.
- Nunca escribes una hipótesis en los registros del usuario (`AHORA.md`): las inferencias viven solo en `APRENDIDO.md` y en tu bitácora.
