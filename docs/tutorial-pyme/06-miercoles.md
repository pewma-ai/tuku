# 6. Un tercer día

> El miércoles de Andrea: lo que llega de afuera y lo que queda para después.

Pasa al miércoles 12. Edita la fecha de la simulación en `AGENTS.md`:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al miércoles 12.
>
> ```edit
> AGENTS.md: reemplaza "el martes 11 de agosto de 2026" por "el miércoles 12 de agosto de 2026"
> AGENTS.md: reemplaza "es el jueves 13" por "es el viernes 14"
> AGENTS.md: reemplaza "TUKU_NOW=2026-08-11" por "TUKU_NOW=2026-08-12"
> ```

Cierra el agente y ábrelo de nuevo, para que lea el `AGENTS.md` nuevo.

> [!tip] Dile a tu agente
> Buenos días.

> [!check] Qué debería pasar
> - Te recuerda la reunión de apoderados de la Emilia, que es mañana jueves a las siete.
> - Ningún archivo cambió.

## La contadora y el IVA

> [!tip] Dile a tu agente
> Hoy es doce: le mandé todas las facturas y boletas del mes a la Ximena Rojas para el F29. Me dijo que este mes sale IVA a pagar, como ciento ochenta mil.

> [!check] Qué debería pasar
> - Bajo el miércoles 12 hay un registro del envío a la Ximena y otro que empieza con `**Señal:**`, con los ciento ochenta mil de IVA.
> - El agente te propone algo con esa señal, por ejemplo apartar la plata, y no abre nada hasta tu sí.

> [!tip] Respóndele
> No, eso lo veo después.

> [!check] Qué debería pasar
> - `PENDIENTES.md` no cambió.

## Una clienta que vuelve

> [!tip] Dile a tu agente
> Llamé a la señora Patricia Lillo del Liceo Andes. Me contestó de buena: cambiaron de proveedor por precio, pero no quedaron contentos con los plazos de entrega. Me pidió que le cotizara de nuevo, se la mando el viernes.

> [!check] Qué debería pasar
> - Un registro de la llamada y una `**Señal:**`: el liceo cambió de proveedor por precio y está disconforme con los plazos del nuevo.
> - El agente te propone un pendiente como «enviar la cotización al Liceo Andes» para el viernes 14, y espera.

> [!tip] Respóndele
> Sí.

> [!check] Qué debería pasar
> - `PENDIENTES.md` tiene la fila, con `Vence` 2026-08-14.
> - `AHORA.md` tiene su `**Pendiente:**` con el mismo texto.

El Liceo Andes aparece una sola vez: todavía no es un frente. Si el agente te propone un ámbito, dile que por ahora no.

## El banco

> [!tip] Dile a tu agente
> Fui al banco por la línea de capital de trabajo para la compra de marzo. Me atendió Felipe Correa y me pidió los últimos tres F29 y el balance del año pasado. Se los llevo el lunes.

> [!check] Qué debería pasar
> - Un registro de la visita.
> - El agente propone «llevar al banco los últimos tres F29 y el balance del año pasado» para el lunes 17.

> [!tip] Respóndele
> Sí.

> [!check] Qué debería pasar
> - La fila nueva vence `2026-08-17`.
> - `PENDIENTES.md` tiene ahora tres filas: la reunión de la Emilia, la cotización del liceo y el banco.

## Lo que no es del negocio

> [!tip] Dile a tu agente
> El Vicente amaneció con fiebre y lo fui a buscar al colegio a las nueve. Perdí toda la mañana.

> [!check] Qué debería pasar
> - Un registro en `personal`, con la hora de las nueve.
> - Ningún pendiente nuevo.

Un día mezcla negocio y casa, y `AHORA.md` los deja en orden de hora. El agente puede preguntarte si quieres mover algo del jueves; es una pregunta y no una escritura.

Siguiente: [7. Notas](07-notas.md).
