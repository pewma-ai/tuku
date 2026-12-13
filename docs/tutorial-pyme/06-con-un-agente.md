# 6. Con un agente

> Lo mismo, dictado. El agente lee `AGENTS.md`, decide el comando y lo corre con `TUKU_NOW`.

Abre un agente (Claude Code, Codex, agy) en una copia nueva del [vault inicial](vault-inicial/). El [`AGENTS.md`](vault-inicial/AGENTS.md) le dice su rol, la tabla de comandos, que el hoy es el lunes 10 de agosto de 2026 y que lo pase en `TUKU_NOW`.

> [!tip] Dile a tu agente
> Hola.

> [!check] Qué debería pasar
> La respuesta es la revisión de inicio: lo nuevo y lo que vence. El primer día no hay nada que revisar.

Después, dicta el lunes con tus palabras, tomando las frases de los capítulos [1](01-registrar.md) a [4](04-cerrar.md). Cada `check` de esos capítulos vale igual: el agente propone, tú dices que sí, y lo escrito queda como ahí.

> [!check] Qué debería pasar, además
> - El agente habla con tus palabras: «quedó anotado para el martes», y no «la fila de PENDIENTES.md».
> - Nunca edita `AHORA.md` ni `PENDIENTES.md` a mano: pregúntale qué corrió.
> - Propone el pendiente de «quedé de enviársela el martes» y el ámbito de Colegio Los Robles, y espera tu sí.

**Este capítulo todavía no se ha corrido con un agente**: los anteriores se verificaron comando por comando con [`recorrido.sh`](recorrido.sh).
