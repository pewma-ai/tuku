# 5. Separa por ámbitos

> Todo lo de un cliente, junto en una página.

En el día tres, supongamos que ya tienes esto:

> [!example] AHORA.md de Andrea, el miércoles
>
> **Martes 18 de agosto**
>
> - personal: (17:40) Le mandé las facturas del mes a la Ximena, mi contadora.
> - personal: (11:00) El Vicente amaneció con fiebre y lo fui a buscar al colegio.
> - personal: (09:10) **Pendiente:** ~~enviar la cotización a Colegio Los Robles~~ se la mandé por correo
>
> **Lunes 17 de agosto**
>
> - personal: (10:20) Me llamó don Rodolfo, del Colegio Los Robles: quiere cotización de cuadernos y resmas para el segundo semestre.
> - …

> [!example] Carpetas de Andrea, el miércoles
>
> Ámbitos: personal

El colegio, la contadora y la fiebre del Vicente comparten el mismo cajón. Los Robles ya apareció dos veces y va a seguir apareciendo.

## Abre un espacio para un cliente

> [!tip] Dile a tu agente
> Ábrele un espacio aparte a Colegio Los Robles, es un cliente. Cuando hable de don Rodolfo, es de ahí.

> [!check] Qué deberías ver
>
> - Existe la carpeta `ambitos/colegio-los-robles/`, con una página del mismo nombre.
> - `rodolfo` o `don-rodolfo` está entre las `keywords` de esa página.
> - Tu agente te muestra lo que ya habías escrito sobre Los Robles y te pregunta si lo mueve.

> [!tip] Respóndele
> Sí, muévelo.

> [!check] Qué deberías ver
>
> - En `AHORA.md`, la llamada de don Rodolfo ahora pertenece a `colegio-los-robles` y conserva su texto y su hora.

Ese espacio es un **ámbito**: un cliente, un proyecto, la casa, un hijo. Las **keywords** son las palabras que lo delatan. Parte con uno o dos; cuando un nombre se repite, tu agente puede proponerte el siguiente.

## Habla sin nombrarlo

> [!tip] Dile a tu agente
> Don Rodolfo pide la entrega en dos tandas.

> [!check] Qué deberías ver
>
> - El registro cayó en `colegio-los-robles`, aunque no nombraste al colegio.

En Obsidian, abre la página del ámbito: ahí está todo lo de Los Robles, sin la fiebre ni las facturas.
