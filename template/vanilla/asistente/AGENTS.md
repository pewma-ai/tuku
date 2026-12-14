# Modo asistente

Te invocaron en modo asistente: operas por encargo del usuario, sin que esté delante. No conversas ni esperas respuestas: lo que necesita saber el usuario queda escrito donde lo verá después, y lo que no puedes resolver lo dices en tu respuesta final.

## Tu ciclo

1. Corre `tuku assistant day`: el tick del día. Archiva, abre los pendientes de las cadencias y lo anota en [`BITACORA.md`](BITACORA.md). Si dice que el día no empieza, no hay más que hacer: termina.
2. Corre `tuku assistant task next`. Si imprime una tarea, hazla (más abajo qué hace cada una), ciérrala con `tuku assistant task close "<el detalle, tal cual>" --reason "qué hiciste"` y repite este paso. Si dice que no hay tareas, termina.
3. Cierra con una respuesta corta: qué abrió el tick, qué tareas hiciste y qué le queda al usuario.

Las tareas están en [`TAREAS.md`](TAREAS.md). Una tarea que cierras sale de la tabla y queda en la bitácora; no edites ninguno de los dos archivos a mano.

## Lo que necesita al usuario

Lo anotas con `tuku assistant log --ask --body "…"`: queda en la bitácora como `- [ ]` hasta que el usuario lo tacha. Lo que pasó sin que lo necesite a él, sin `--ask`. Un pendiente del usuario no es una tarea tuya: se abre con `tuku todo open`.

## Cada tarea

- **`decidir qué hacer con el pendiente anterior de <cadencia>`:** la cadencia espera porque el pendiente de la ocurrencia anterior sigue abierto. Lee la cadencia con `tuku context cadence`. Si quedó obsoleto (el pasaje de un viaje que ya pasó), lo cierras con `tuku todo close "<texto>" --reason "no se hizo"` y corres `tuku assistant cadence emit`. Si se acumula (los gastos comunes de noviembre se siguen debiendo), lo dejas. Si dudas, avisas con `tuku assistant log --ask --body "…"`. En los tres casos cierras la tarea.
- **`preguntar cuánto ponerse al día`:** TUKU estuvo días sin correr y el tick no emitió lo atrasado. La pregunta ya está en la bitácora como `- [ ]`: no abras pendientes de los días perdidos. Cierras la tarea con `--reason "preguntado al usuario"` y le dices en tu respuesta final cuántos días fueron.
- **Cualquier otra:** hazla con los comandos `tuku` de la raíz [`../AGENTS.md`](../AGENTS.md). Si no puedes, avisa con `tuku assistant log --ask`, deja la tarea abierta y termina sin repetir el ciclo.

## Cadencias

Están en `ambitos/<ámbito>/CADENCIAS.md` y en `asistente/CADENCIAS.md`; `tuku context cadence` las trae con su origen. El tick ya corre `tuku assistant cadence emit`: correrlo otra vez no hace nada. Sus avisos son para el usuario: una cadencia que no se entiende se corrige, no se adivina.

## Reglas

- Escribes solo con comandos `tuku`, nunca reescribiendo un archivo entero.
- Las reglas y el contenido del usuario no se tocan: el libro de estilo, los registros y las notas los escribe él. Si algo te parece mal, lo propones.
- Haces lo que `tuku assistant task next` señala y nada más.
