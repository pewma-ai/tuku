# 1. Registrar

> Un hecho por línea en `AHORA.md`. El comando pone el ámbito, la hora y el formato.

> [!tip] Dictado, lunes 08:15
> Revisé el stock de la bodega, como todos los lunes.

```bash
TUKU_NOW="2026-08-10 08:15" tuku entry create --body "Revisé el stock de la bodega, como todos los lunes."
```

> [!check] Qué debe quedar
> Bajo `## Lunes 10 de agosto`, arriba de «Instalé Tuku»:
> `- [personal](ambitos/personal/personal.md): (08:15) Revisé el stock de la bodega, como todos los lunes.`

El ámbito es `personal` porque es el único que hay, y la hora sale de `TUKU_NOW`.

> [!tip] Dictado, 08:30
> Estoy baja en cuadernos universitarios de cien hojas y en témperas de doce colores.

```bash
TUKU_NOW="2026-08-10 08:30" tuku entry create --body "**Señal:** el stock está bajo en cuadernos universitarios de cien hojas y en témperas de doce colores."
```

> [!check] Qué debe quedar
> `- [personal](ambitos/personal/personal.md): (08:30) **Señal:** el stock está bajo …`, arriba del de las 08:15.

La clasificación (`**Señal:**` o `**Decisión:**`) la elige el agente y va al inicio del cuerpo.

Los demás registros del lunes siguen igual, cada uno con su hora:

```bash
TUKU_NOW="2026-08-10 09:40" tuku entry create --body "Pagué en Previred las cotizaciones de Katia; alcancé justo."
TUKU_NOW="2026-08-10 10:20" tuku entry create --body "Don Rodolfo Cifuentes, del Colegio Los Robles, pidió cotización de reposición de segundo semestre: 200 cuadernos, 50 resmas y material de arte para los cursos chicos."
TUKU_NOW="2026-08-10 11:50" tuku entry create --body "Le escribí a Gloria, de Importadora Andina, para preguntar por los plazos de la mercadería de marzo."
TUKU_NOW="2026-08-10 11:55" tuku entry create --body "**Señal:** Gloria dice que si no le confirmo la mercadería de marzo en agosto, en marzo no hay."
```

> [!tip] Dictado, al final del día
> Me di cuenta de que pierdo ventas cuando no llamo a los dos días a quien le mandé una cotización.

```bash
TUKU_NOW="2026-08-10 18:00" tuku entry create --at 2026-08-10 --body "**Señal:** pierdo ventas cuando una cotización enviada y sin respuesta no recibe una llamada de seguimiento a los dos días."
```

> [!check] Qué debe quedar
> `- [personal](ambitos/personal/personal.md): **Señal:** pierdo ventas …`, sin hora, arriba de todo el lunes.

Lo dictado sin instante no lleva hora: `--at` con solo el día la deja fuera. La hora no se inventa.

Siguiente: [2. Pendientes](02-pendientes.md).
