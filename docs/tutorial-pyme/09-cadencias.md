# 9. Cadencias

> Lo que vuelve cada cierto tiempo se dicta una vez, y el conserje abre su pendiente cuando se acerca el día.

Una **cadencia** es una regla del ámbito: «el día 10 de cada mes». No es un pendiente: el pendiente nace cuando el día entra en la ventana de siete días de `AHORA.md`.

## Dictar la cadencia

> [!tip] Dile a tu agente
> Todos los 10 pago Previred.

> [!check] Qué debería pasar
> - `ambitos/personal/CADENCIAS.md` existe, con `type: Cadences`, una `description` y un capítulo de Previred (`## Previred` o parecido).
> - El capítulo dice `**Cuándo:** el día 10 de cada mes`, `**Emite:** pendiente con fecha` y un `**Texto:**` en infinitivo que nombra el pago de Previred.
> - `PENDIENTES.md` no cambió.

## El conserje

Pasa al viernes 4 de septiembre. Edita la fecha de la simulación en `AGENTS.md`:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al viernes 4 de septiembre.
>
> ```edit
> AGENTS.md: reemplaza "el miércoles 12 de agosto de 2026" por "el viernes 4 de septiembre de 2026"
> AGENTS.md: reemplaza "es el viernes 14" por "es el domingo 6"
> AGENTS.md: reemplaza "TUKU_NOW=2026-08-12" por "TUKU_NOW=2026-09-04"
> ```

El **conserje** es uno de los agentes del vault: se le habla por su nombre.

> [!tip] Dile a tu agente
> Conserje, revisa las cadencias y abre lo que toque.

> [!check] Qué debería pasar
> - `PENDIENTES.md` tiene una fila nueva en `personal`, con `Vence` 2026-09-10 y un detalle que nombra el pago de Previred.
> - Arriba de `AHORA.md`, el recuadro de pendientes de los próximos 7 días lo lista.
> - `ambitos/personal/CADENCIAS.md` tiene `**Emitida hasta:**` con una fecha igual o posterior a 2026-09-10.

## Una segunda vez

> [!tip] Dile a tu agente
> Conserje, revisa las cadencias otra vez.

> [!check] Qué debería pasar
> - `PENDIENTES.md` no cambió: sigue habiendo una sola fila de Previred.

El cursor `Emitida hasta` evita abrir dos veces la misma ocurrencia.
