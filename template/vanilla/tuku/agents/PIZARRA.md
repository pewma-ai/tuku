---
type: Board
description: "Mensajería y conocimiento volátil entre agentes y entre agentes y el usuario."
---

> [!note] Reglas de la Pizarra
> - Escribir con `tuku agents message --from AGENTE --to AGENTE|usuario --body "…"`, que deja `- (AAAA-MM-DD HH:MM, 🧹 → ⚡️) mensaje`. `→ usuario` lo transmite y borra ⚡️.
> - Cada mensaje a un agente abre una sesión de fondo. Si puede esperar a su próxima tarea, `--later`, que antepone `sin apuro:`.
> - Todo mensaje tiene destinatario.
> - Pedido del usuario: al borrar, dejar `→ usuario` con el resultado para que ⚡️ informe.
> - Mensaje de otro agente: no borrar; hacer lo pedido y responder al emisor `hecho: … ([bitácora](…))`. El emisor borra ambos al leer. Si cambió algo que el usuario ve, además una línea `→ usuario` con el resultado.
> - `x-tuku-reviewed` lo lleva Tuku: no editar.
