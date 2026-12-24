# 11. Cadencias

> Lo que vuelve cada mes se dicta una vez, y el conserje abre su pendiente cuando se acerca el día.

Una **cadencia** es una regla de un ámbito: «el día 10 de cada mes». No es un pendiente: el pendiente nace cuando ese día entra en la ventana de siete días de `AHORA.md`, y lo abre el **conserje**, uno de los agentes del vault. Se le habla por su nombre.

Es el viernes 4 de septiembre.

## Dictar la cadencia

> [!tip] Dile a tu agente
> Todos los 10 pago el arriendo de la bodega.

> [!check] Qué debería pasar
> - `ambitos/personal/CADENCIAS.md` existe, con `type: Cadences`, una `description` y un capítulo del arriendo (`## Arriendo de la bodega` o parecido).
> - El capítulo dice `**Cuándo:** el día 10 de cada mes`, `**Emite:** pendiente con fecha` y un `**Texto:**` en infinitivo que nombra el pago del arriendo.
> - `PENDIENTES.md` no cambió.

La cadencia es un archivo tuyo, sin comando. Todavía no hay pendiente.

## El conserje

> [!tip] Dile a tu agente
> Conserje, revisa las cadencias y abre lo que toque.

> [!check] Qué debería pasar
> - `PENDIENTES.md` tiene una fila nueva en `personal`, con `Vence` 2026-09-10 y un detalle que nombra el pago del arriendo de la bodega.
> - Arriba de `AHORA.md`, el recuadro de pendientes de los próximos 7 días lo lista.
> - `ambitos/personal/CADENCIAS.md` tiene `**Emitida hasta:**` con una fecha igual o posterior a 2026-09-10.

El conserje corre `tuku agents cadences`: abre lo que toca. El cursor `Emitida hasta` evita abrir dos veces la misma ocurrencia.

## Una segunda vez

> [!tip] Dile a tu agente
> Conserje, revisa las cadencias otra vez.

> [!check] Qué debería pasar
> - `PENDIENTES.md` no cambió: sigue habiendo una sola fila del arriendo.

Siguiente: [12. Períodos](12-periodos.md).
