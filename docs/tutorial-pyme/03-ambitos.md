# 3. Ámbitos

> Un frente con identidad propia. Se crea con su sí, y lo ya registrado se mueve.

El martes, el agente nota que Colegio Los Robles aparece en dos registros y propone un ámbito. Andrea dice que sí, y que «don Rodolfo» y «Los Robles» lo delatan.

```bash
TUKU_NOW="2026-08-11 09:00" tuku scope create colegio-los-robles --keyword don-rodolfo,los-robles
```

> [!check] Qué debe quedar
> - `ambitos/colegio-los-robles/colegio-los-robles.md`, con `keywords: [don-rodolfo, los-robles]`.
> - Bajo `## Martes 11 de agosto`: `- [colegio-los-robles](ambitos/colegio-los-robles/colegio-los-robles.md): (09:00) **Decisión:** abrí el ámbito`.
> - La salida lista los dos registros del lunes que lo nombran: la cotización pedida y su pendiente.

Andrea decide que los dos son del ámbito:

```bash
TUKU_NOW="2026-08-11 09:01" tuku entry move 2026-08-10 --match "Don Rodolfo" --scope colegio-los-robles
TUKU_NOW="2026-08-11 09:02" tuku entry move 2026-08-10 --match "enviar la cotización" --scope colegio-los-robles
```

> [!check] Qué debe quedar
> - Los dos registros de las 10:20 del lunes apuntan a `colegio-los-robles`, con su hora y su cuerpo intactos.
> - La fila del pendiente en `PENDIENTES.md` también cambió de ámbito: la salida dice «y su fila en PENDIENTES.md».

Siguiente: [4. Cerrar](04-cerrar.md).
