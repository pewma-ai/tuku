---
type: Board
description: "Mensajería y conocimiento volátil entre agentes y entre agentes y el usuario."
---

## Reglas de la Pizarra

- Si el pedido lo hizo el usuario, quien borra agrega una línea `→ usuario` con el resultado, para que el ASISTENTE se lo informe.
- Una línea por mensaje: `- (AAAA-MM-DD, 🧹 → ⚡️) el mensaje`, con la carita de quien lo deja y la de quien lo recibe (o `→ usuario` si requiere respuesta del usuario, que el ASISTENTE le transmite). Sin destinatario es para todos. Lo que pide más que una línea enlaza a la bitácora del agente que lo escribió.
- Al atender un mensaje que te dirige otro agente, no lo borres: agrega una línea de vuelta `- (AAAA-MM-DD, receptor → emisor) hecho: … ([bitácora](…))`. El emisor borra su mensaje original y la respuesta cuando la lee.
- Lo dirigido a `→ usuario` lo borra el ASISTENTE al entregarlo.

