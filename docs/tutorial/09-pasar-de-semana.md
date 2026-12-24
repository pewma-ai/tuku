# 9. Pasar de semana

> `AHORA.md` se copia solo al histórico: lo reciente queda a la vista y lo viejo sale, ya guardado en `reportes/bitacoras/`.

No hay nada que abrir ni cerrar. `AHORA.md` conserva `archive_weeks` semanas; cada comando que escribe copia el día a `reportes/bitacoras/AAAA.md`, y el primero fuera de la ventana quita lo más viejo. Leer no copia ni quita.

## Un lunes cualquiera

> [!tip] Dile a tu agente, el lunes
> Partí revisando la bodega, llegó el pedido de resmas.

> [!check] Qué debería pasar
> - `AHORA.md` tiene el día de hoy arriba de todos, con el registro. El agente no avisó de nada ni pidió abrir una semana.
> - Los días del 17 al 21 siguen en `AHORA.md`, debajo.
> - `reportes/bitacoras/2026.md` ya tiene esos días copiados, bajo `## Agosto` y `### 2026-08-17`, aunque la semana del 17 todavía cabe en la ventana.

## Cuando una semana sale de la ventana

> [!tip] Dile a tu agente, el lunes siguiente
> Recibí las resmas que faltaban, quedó todo en la bodega.

> [!check] Qué debería pasar
> - `reportes/bitacoras/2026.md` tiene los registros del lunes 17 al domingo 23, cada día bajo `### AAAA-MM-DD`, con `from: 2026-01-01` y `to: 2026-12-31` en su encabezado.
> - `AHORA.md` ya no tiene los días del 17 al 23. Trae primero tu registro de hoy, y debajo la semana del 24.
> - Los links de la bitácora abren las páginas de sus ámbitos.
> - `PENDIENTES.md` conserva las filas abiertas, cada una una sola vez.
> - El recuadro «Pendientes de los próximos 7 días» marca como atrasados los que pasaron de plazo.

`tuku` archiva lo que escribiste con sus links recalculados. Los pendientes se quedan: no son de una semana.

## Leer lo archivado

> [!tip] Dile a tu agente
> ¿Qué pasó con la cotización de Los Robles?

> [!check] Qué debería pasar
> - El agente cuenta la llamada de don Rodolfo y el envío de la cotización, aunque ya estén en `reportes/bitacoras/`.
> - Ningún archivo cambió.

La página de cada ámbito lista su actividad de los últimos `scope_days` días, con enlace a la bitácora.

Siguiente: [10. Lo que nadie pidió](10-lo-que-nadie-pidio.md).
