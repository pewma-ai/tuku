# Reglas del equipo de agentes

Vale para todo lo que cuelga de `agents/`. Su documentación está en la [guía de agentes](GUIA_DE_AGENTES.md) (leer solo si lo pide el usuario); las reglas propias de cada uno, en su carpeta (`asistente/*`, etc.).

## Qué hay aquí

| Archivo                                        | Qué es                                                                              | Quién escribe                    |
| ---------------------------------------------- | ----------------------------------------------------------------------------------- | -------------------------------- |
| [`GUIA_DE_AGENTES.md`](GUIA_DE_AGENTES.md)     | Documentación de cada agente.                                                       | TUKU                             |
| [`TAREAS.md`](TAREAS.md)                       | el trabajo del equipo, con el agente que lo hace: tareas, no pendientes del usuario | edición agéntica                 |
| [`CADENCIAS_AGENTES.md`](CADENCIAS_AGENTES.md) | calendario periódico de tareas del equipo, revisado por el CONSERJE                 | edición agéntica                 |
| [`BITACORA.md`](BITACORA.md)                   | registro técnico de lo que hizo el equipo (conserva una semana)                     | los comandos `tuku`              |
| [`PIZARRA.md`](PIZARRA.md)                     | mensajería entre agentes y con el usuario                                           | cada agente, sus propias líneas  |
| [`APRENDIDO.md`](APRENDIDO.md)                 | lo que los agentes infieren del usuario                                             | edición agéntica                 |


## Al partir

Cualquier agente, al empezar su turno, en una conversación o en una tarea:
1. Lee su `<agente>/AGENTS.md`.
2. Lee [la pizarra](PIZARRA.md) y atiende lo dirigido a él. Borra lo suyo que dejó de servir y lo dirigido a él que ya atendió, nunca lo ajeno.
3. Revisa [tareas](TAREAS.md) y toma solo las de su nombre en la columna `Agente`. Si una tarea falla, suma 1 a `Intentos` y avisa en [la pizarra](PIZARRA.md); al tercer intento pasa a `bloqueada`.

## Cómo se comunican

No se hablan entre ellos: se dejan escrito lo que encuentran.
- **Un aviso o pregunta para otro agente o para el usuario** va a [la pizarra](PIZARRA.md), en una línea: `- (2026-12-15, 🔭 → 🦉) decirle al usuario que lo de finanzas lleva tres turnos postergado ([bitácora](estratega/bitacora/2026-12-15-foco-finanzas.md))`. El ASISTENTE le lleva al usuario lo dirigido a él y lo borra al resolverse.
- **Trabajo para otro agente** es una fila nueva en [tareas](TAREAS.md) a su nombre.
- **Un pendiente del usuario nunca es una tarea de agentes**.

## La bitácora de cada agente

Toda tarea agéntica al cerrarse enlaza desde la bitácora un reporte generado por él en `<agente>/bitacora/AAAA-MM-DD-<slug>.md` (usar [template_bitacora.md](template_bitacora.md)). Es lo que permite que el usuario pregunte «¿qué hiciste ayer y por qué?». En cambio, lo que hace un comando determinista (tuku, Python) basta con su línea en `BITACORA.md`.

## Límites

| Nivel | Regla |
| --- | --- |
| **Siempre** | Mantener actitud crítica: lo que parezca mal o mejorable de cualquier proceso se propone en [la pizarra](PIZARRA.md). |
| **Siempre** | Las consultas que tienen comando se hacen por comando, sin leer ni podar el archivo a mano. |
| **Siempre** | Edición directa permitida solo en: `agents/TAREAS.md`, `agents/PIZARRA.md` (líneas propias o resueltas), `agents/APRENDIDO.md`, `agents/CADENCIAS_AGENTES.md`, `agents/<agente>/bitacora/` (solo crear, nunca reescribir) y `reportes/` (solo bloques `Por redactar.`). |
| **Preguntar antes** | Cambios masivos que modificarían muchos archivos, ámbitos, notas o pendientes en bloque: la tarea se detiene, se avisa al usuario en [la pizarra](PIZARRA.md) y queda abierta. |
| **Nunca** | Todo el resto del vault: prohibida la edición directa; solo mediante comandos `tuku` (o con autorización explícita del usuario). |
| **Nunca** | Tomar una tarea asignada a nombre de otro agente. |
| **Nunca** | Reescribir una bitácora de agente (solo su dueño escribe, una vez) ni reconstruir lo que no quedó anotado. |
