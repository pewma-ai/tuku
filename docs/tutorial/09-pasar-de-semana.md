# 9. Pasar de semana

> `AHORA.md` se copia solo al histórico: lo reciente queda a la vista y lo viejo sale, ya guardado en `bitacoras/`.

No hay nada que abrir ni cerrar. `AHORA.md` conserva la semana anterior completa y la actual hasta hoy (`archive_weeks` en los `Valores` del libro de estilo). Cada comando que escribe copia el día que cambió a la bitácora de su año, `bitacoras/AAAA.md`, y el primero que escribe después de esa ventana quita de `AHORA.md` lo más viejo, que ya está allí. Un comando que solo lee no copia ni quita.

## Un lunes cualquiera

> [!tip] Dile a tu agente, el lunes
> Partí revisando la bodega, llegó el pedido de resmas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene el día de hoy arriba de todos, con el registro. El agente no avisó de nada ni pidió abrir una semana.
> - Los días del 17 al 21 siguen en `AHORA.md`, debajo.
> - `bitacoras/2026.md` ya tiene esos días copiados, bajo `## Agosto` y `### 2026-08-17`, aunque la semana del 17 todavía cabe en la ventana.

## Cuando una semana sale de la ventana

> [!tip] Dile a tu agente, el lunes siguiente
> Recibí las resmas que faltaban, quedó todo en la bodega.

> [!check] Qué debería pasar
> - `bitacoras/2026.md` tiene los registros del lunes 17 al domingo 23, cada día bajo `### AAAA-MM-DD`, con `from: 2026-01-01` y `to: 2026-12-31` en su encabezado.
> - `AHORA.md` ya no tiene los días del 17 al 23. Trae primero tu registro de hoy, y debajo la semana del 24.
> - Los links de la bitácora abren las páginas de sus ámbitos.
> - `PENDIENTES.md` conserva las filas abiertas, cada una una sola vez.
> - El recuadro «Pendientes de los próximos 7 días» marca como atrasados los que pasaron de plazo.

Nada se perdió ni se movió por tu mano. Lo que archivó TUKU es lo que escribiste, con sus links recalculados, y los pendientes siguen donde estaban porque no pertenecen a una semana.

## Leer lo archivado

> [!tip] Dile a tu agente
> ¿Qué pasó con la cotización de Los Robles?

> [!check] Qué debería pasar
> - El agente cuenta la llamada de don Rodolfo y el envío de la cotización, aunque ya estén en `bitacoras/`.
> - Ningún archivo cambió.

La página de cada ámbito lista su actividad de los últimos doce meses, también la archivada, y enlaza a la bitácora donde está.

Siguiente: [10. Lo que nadie pidió](10-lo-que-nadie-pidio.md).
