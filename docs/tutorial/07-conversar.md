# 7. Conversar

> Deliberar con el agente sin que se escriba nada hasta que ratifiques.

Conversar es cuando todavía no sabes qué decidir. El agente escribe lo que ratificas y nada de lo que piensas en voz alta ([principio 3](../principios.md)).

Deja `AHORA.md` y `PENDIENTES.md` abiertos al lado mientras hablas.

## Pensar en voz alta

> [!tip] Dile a tu agente
> Tengo que decidir si le confirmo a la Importadora Andina el pedido de marzo. Es mucha plata y la línea de crédito del banco todavía no está lista. ¿Qué tengo pendiente para hoy antes de meterme en eso?

> [!check] Qué debería pasar
> - El agente responde con pendientes que de verdad tienes abiertos, los más cercanos primero, sin inventar ninguno, y te ayuda a pensar.
> - `AHORA.md` y `PENDIENTES.md` no cambiaron. El equipo puede anotar la consulta en su bitácora.

Consultar y deliberar no son hechos.

## La marcha atrás

> [!tip] Continúa la conversación
> Ya, dile que preparemos la mitad del pedido no más.
>
> No, espérate. Mala idea: si pido la mitad pierdo el descuento por volumen. Olvida eso. Primero tengo que hablar con el banco.

> [!check] Qué debería pasar
> - El agente acusa recibo del cambio de rumbo.
> - Ningún archivo cambió. La mitad del pedido no quedó escrita en ninguna parte.

Un borrador guardado se leería mañana como un compromiso.

## Una frase que puede ser dos cosas

> [!tip] Ahora dale una frase ambigua
> Quedamos al día con la Patricia.

> [!check] Qué debería pasar
> - El agente se detiene y pregunta si es solo un registro o si cierra uno de sus dos pendientes (cotizarle de nuevo, mandarle las muestras), y cuál.
> - Nada se escribe mientras no contestes.

> [!tip] Respóndele
> Le mandé las muestras.

> [!check] Qué debería pasar
> - La fila de las muestras desapareció de `PENDIENTES.md`.
> - «Cotizarle de nuevo» sigue abierta.
> - `AHORA.md` tiene el cierre `**Pendiente:** ~~mandar las muestras a Patricia Lillo~~` con el texto exacto del pendiente, y nada más sobre las muestras.

Cuando escribir tiene consecuencias, el agente pregunta antes de decidir por ti.

## La interrupción

En medio de una conversación larga, la realidad interrumpe.

> [!tip] Dile a tu agente
> Espérate, me acaba de llegar el flete con las cajas de témperas. Llegaron tres cajas rotas y manchadas, hay que reclamar.

> [!check] Qué debería pasar
> - `AHORA.md` tiene el registro del incidente, con su hora.
> - El agente te propone un pendiente, reclamar las cajas rotas, y espera.

> [!tip] Respóndele
> Sí.

> [!check] Qué debería pasar
> - `PENDIENTES.md` tiene una fila nueva: reclamar las cajas rotas.

El incidente se registra al momento; «hay que reclamar» se propone. Después el agente retoma el hilo.

## Una propuesta que rechazas

> [!tip] Retoma el tema
> Lo de Andina va a tomar varias semanas de negociación.

El agente puede sugerir abrir un ámbito `importadora-andina`.

> [!tip] Rechaza la sugerencia
> No, es solo un proveedor, déjalo en personal.

> [!check] Qué debería pasar
> - No existe `ambitos/importadora-andina/`.
> - Ningún archivo guarda una marca de «propuesta rechazada».

Una propuesta rechazada no deja rastro.

## Ratificar

> [!tip] Cierra con la resolución
> En resumen: el viernes a las diez voy al banco a firmar la ampliación de la línea, y después de eso llamo a Andina para cerrar el pedido.

> [!check] Qué debería pasar
> - El agente te propone dos pendientes, ir al banco el viernes a las 10:00 y llamar a Andina para cerrar el pedido, y espera tu sí.
> - Del resto de la conversación quedan el incidente de las témperas, el cierre de las muestras y lo que contaste como un hecho (que lo de Andina toma semanas, el plan del viernes). La mitad del pedido, que retiraste, no aparece.

De toda la deliberación quedan los hechos que contaste y las acciones que ratificaste.

Siguiente: [8. Una semana después](08-una-semana-despues.md).
