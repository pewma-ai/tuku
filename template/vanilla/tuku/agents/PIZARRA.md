---
type: Board
description: "Mensajería y conocimiento volátil entre agentes y entre agentes y el usuario."
---

> [!note] Reglas de la Pizarra
> - Escribir con `tuku agents message --from AGENTE --to AGENTE|usuario --body "…"`, que deja `- (AAAA-MM-DD HH:MM, 🧹 → ⚡️) mensaje`. `→ usuario` lo transmite y borra ⚡️.
> - Todo mensaje tiene destinatario.
> - Pedido del usuario: al borrar, dejar `→ usuario` con el resultado para que ⚡️ informe.
> - Mensaje de otro agente: no borrar; responder al emisor `hecho: … ([bitácora](…))`. El emisor borra ambos al leer.
> - `x-tuku-reviewed` lo lleva Tuku: no editar.
