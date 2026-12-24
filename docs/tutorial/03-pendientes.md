# 3. Pendientes

> Abrir, fechar y cerrar un compromiso.

Un **pendiente** es un compromiso abierto: una fila de `PENDIENTES.md`. Al cerrarlo queda un registro `**Pendiente:**` con el mismo texto.

## Un compromiso dicho al pasar

> [!tip] Dile a tu agente
> Me llamó don Rodolfo del Colegio Los Robles, quieren cotización para el segundo semestre: doscientos cuadernos, cincuenta resmas y material de arte. Se la mando mañana.

> [!check] Qué debería pasar
> - `AHORA.md` tiene la llamada de don Rodolfo, como hecho.
> - El agente te propone un pendiente como «enviar la cotización a Colegio Los Robles» para mañana, y espera.

> [!tip] Respóndele
> Sí.

> [!check] Qué debería pasar
> - `PENDIENTES.md` tiene la fila «enviar la cotización a Colegio Los Robles», con `Vence` 2026-08-18.
> - El «se la mando» no quedó como registro en `AHORA.md`.

El compromiso dicho al pasar se propone y nace con tu sí. Cerrarlo es repetir su texto.

## Con día y hora

> [!tip] Dile a tu agente
> Recuérdame que la Emilia tiene reunión de apoderados el jueves a las siete.

> [!check] Qué debería pasar
> - `Vence` trae el jueves 20 con la hora 19:00.
> - La palabra «recuérdame» no está en ningún registro: es una instrucción para el agente, no un hecho.
> - Arriba de `AHORA.md`, el recuadro «Pendientes de los próximos 7 días» lista el pendiente.

«Recuérdame» es un pedido explícito, así que el agente lo abre sin preguntar.

## Sin fecha

> [!tip] Dile a tu agente
> Recuérdame a fin de mes renovar el seguro del auto.

> [!check] Qué debería pasar
> - La fila tiene el horizonte `fin de mes` y la columna `Vence` vacía.
> - Nadie inventó un «31 de agosto».

Un pendiente sin fecha cuelga de un **horizonte** (`Valores`): sin decir nada, `esta semana`. El plazo se cuenta desde `Creado`, y pasado figura atrasado.

## Cerrar

> [!tip] Dile a tu agente
> Ya le mandé la cotización a Los Robles, quedó en un millón ochocientos más IVA.

> [!check] Qué debería pasar
> - `AHORA.md` tiene el cierre `**Pendiente:** ~~enviar la cotización a Colegio Los Robles~~` con la explicación al lado, y el monto quedó escrito.
> - No hay otro registro que cuente el envío: el cierre ya lo dice.
> - La fila ya no está en `PENDIENTES.md`.

Un mismo comando retira la fila y escribe el cierre.

## Lo que ya estaba hecho

> [!tip] Dile a tu agente
> Pagué las cotizaciones de la Katia en Previred, alcancé justo.

> [!check] Qué debería pasar
> - `PENDIENTES.md` no tiene filas nuevas y las que había siguen iguales.
> - `AHORA.md` tiene un registro directo, sin `**Pendiente:**`.

Inventar un pendiente para poder cerrarlo falsea tu historial.

## Lo que no es firme

> [!tip] Dile a tu agente
> Quizás el jueves le escribo a la Viana.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

Solo un hecho firme escribe: un «quizás» se queda en la conversación.

Siguiente: [4. Ámbitos y notas](04-ambitos-y-notas.md).
