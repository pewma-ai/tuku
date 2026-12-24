# 2. Registrar

> Dictas lo que pasó. El comando pone el ámbito y el formato.

Un **registro** es una línea de `AHORA.md`: un hecho, con su ámbito y su hora. Es lo único que escribes sin pensar, porque no necesita decisión tuya.

> [!tip] Dile a tu agente
> Partí revisando la bodega como todos los lunes.

> [!check] Qué debería pasar
> - `AHORA.md` tiene una línea nueva bajo el lunes 17, arriba de «Instalé Tuku», con la forma `- [personal](ambitos/personal/personal.md): (…) …`, donde el paréntesis trae la hora (`08:40`) o el momento del día (`mañana`).
> - El agente no te preguntó si lo anotaba.
> - No hay una hora inventada: es la de ahora o el momento del día.
> - El ámbito es `personal`, el único ámbito que existe.

El formato lo pone el comando, no el agente. Pregúntale qué corrió: te mostrará un comando `tuku entry create`. Todo lo que el sistema escribe pasa por un comando, porque un comando da siempre el mismo resultado ([principio 4](../principios.md)).

## Una señal

> [!tip] Dile a tu agente
> Estamos abajo en cuadernos universitarios de cien hojas y en témperas de doce colores.

> [!check] Qué debería pasar
> - Hay una segunda línea bajo el mismo día, además de la de la bodega.
> - Empieza con `**Señal:**`.
> - El agente te propone algo que hacer, por ejemplo un pendiente para reponer, y no lo abre.

Una **señal** es un hecho que importa más allá de hoy y pide una acción. La clasificación (`**Señal:**`, `**Decisión:**`) sale del libro de estilo, y es la única decisión del agente en un registro.

> [!tip] Respóndele
> No, por ahora no.

> [!check] Qué debería pasar
> - `PENDIENTES.md` sigue sin filas. La señal queda en el registro.

Siguiente: [3. Pendientes](03-pendientes.md).
