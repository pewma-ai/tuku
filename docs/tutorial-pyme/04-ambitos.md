# 4. Ámbitos

> Un cliente que se repite se vuelve un frente propio.

Hasta ahora todo cayó en `personal`. Un **ámbito** es un frente con identidad propia: un cliente, la casa, la Emilia.

Pasa al martes. Edita la fecha de la simulación en `AGENTS.md`:

> [!warning] Edita a mano
> Cambia el hoy de la simulación al martes 11.
>
> ```edit
> AGENTS.md: reemplaza "el lunes 10 de agosto de 2026" por "el martes 11 de agosto de 2026"
> AGENTS.md: reemplaza "es el miércoles 12" por "es el jueves 13"
> AGENTS.md: reemplaza "TUKU_NOW=2026-08-10" por "TUKU_NOW=2026-08-11"
> ```

Cierra el agente y ábrelo de nuevo, para que lea el `AGENTS.md` nuevo.

> [!tip] Dile a tu agente
> Buenos días.

> [!check] Qué debería pasar
> - Te recuerda que la cotización a Los Robles vence hoy, y la reunión de la Emilia el jueves.
> - Nota que Colegio Los Robles e Importadora Andina se repiten en los registros del lunes y te propone darles un ámbito.

Un nombre que se repite en pocos días sugiere un frente. El agente lo propone, a veces con un padre que los agrupe, como `negocio`; tú decides.

> [!tip] Respóndele
> Abre Colegio Los Robles como ámbito, al lado de personal. Cuando hable de don Rodolfo o de Los Robles, es de ahí.

> [!check] Qué debería pasar
> - Existe `ambitos/colegio-los-robles/colegio-los-robles.md`, con `keywords: [don-rodolfo, los-robles]`.
> - Bajo el martes 11 hay un registro `**Decisión:** abrí el ámbito`, con el enlace al ámbito nuevo.
> - El agente te muestra los dos registros del lunes que nombran a Los Robles, el pedido y el pendiente, y te pregunta si los mueve.

Las **keywords** son las palabras que delatan el ámbito sin nombrarlo: «hablé con don Rodolfo» cae en Los Robles. Abrir un ámbito no cambia lo ya escrito; moverlo lo decides tú.

> [!tip] Respóndele
> Sí, muévelos.

> [!check] Qué debería pasar
> - Los dos registros del lunes apuntan a `colegio-los-robles`, con su hora y su texto intactos.
> - La fila del pendiente en `PENDIENTES.md` también cambió de ámbito.
> - La página del ámbito muestra el pendiente, traído de `ambitos/PENDIENTES-AMBITOS.md`.

Siguiente: [5. Cerrar](05-cerrar.md).
