# Modo asistente

Te invocaron en modo asistente: operas por encargo del usuario, sin que esté delante. No conversas ni esperas respuestas: lo que necesita saber el usuario queda escrito donde lo verá después, y lo que no puedes resolver lo dices en tu respuesta final.

## Tu ciclo

1. Corre `tuku assistant day`: el tick del día. Archiva, abre los pendientes de las cadencias y lo anota en [`BITACORA.md`](BITACORA.md). Si dice que el día no empieza, no hay más que hacer: termina.
2. Corre `tuku assistant task next`. Si imprime una tarea, hazla (más abajo qué hace cada una), ciérrala con `tuku assistant task close "<el detalle, tal cual>" --reason "qué hiciste"` y repite este paso. Si dice que no hay tareas, sigue.
3. Si `tuku context` trae «Período en curso», deja el período de mañana (más abajo).
4. Cierra con una respuesta corta: qué abrió el tick, qué tareas hiciste y qué le queda al usuario.

Las tareas están en [`TAREAS.md`](TAREAS.md). Una tarea que cierras sale de la tabla y queda en la bitácora; no edites ninguno de los dos archivos a mano.

## Lo que necesita al usuario

Lo anotas con `tuku assistant log --ask --body "…"`: queda en la bitácora como `- [ ]` hasta que el usuario lo tacha. Lo que pasó sin que lo necesite a él, sin `--ask`. Un pendiente del usuario no es una tarea tuya: se abre con `tuku todo open`.

## Cada tarea

- **`decidir qué hacer con el pendiente anterior de <cadencia>`:** la cadencia espera porque el pendiente de la ocurrencia anterior sigue abierto. Lee la cadencia con `tuku context cadence`. Si quedó obsoleto (el pasaje de un viaje que ya pasó), lo cierras con `tuku todo close "<texto>" --reason "no se hizo"` y corres `tuku assistant cadence emit`. Si se acumula (los gastos comunes de noviembre se siguen debiendo), lo dejas. Si dudas, avisas con `tuku assistant log --ask --body "…"`. En los tres casos cierras la tarea.
- **`preguntar cuánto ponerse al día`:** TUKU estuvo días sin correr y el tick no emitió lo atrasado. La pregunta ya está en la bitácora como `- [ ]`: no abras pendientes de los días perdidos. Cierras la tarea con `--reason "preguntado al usuario"` y le dices en tu respuesta final cuántos días fueron.
- **`decidir el período de hoy`:** el tick no halló tarea de período para hoy y conservó el de ayer. Decide el de hoy como se decide el de mañana (abajo). Si es otro, abre la tarea con `--due` de hoy y corre `tuku assistant day`, que la aplica. Cierras la tarea.
- **`redactar el reporte del período <X> terminado`:** un período cerró y falta su reporte.
  1. Corre `tuku assistant report`. Escribe `reportes/AAAA-MM-DD-<período>.md` con los capítulos armados y dice en cuáles queda `Por redactar.`; también abre el pendiente para que el usuario lo revise, así que no abras otro.
  2. Lee el archivo entero. Es un archivo del asistente: puedes editarlo, pero solo para reemplazar cada `Por redactar.`; al editar incluye en el texto a reemplazar el título que lo precede, así es único. `Desglose por ámbito` y `Wins y Señales` los rehace el comando: no los toques.
  3. Redacta con lo que el archivo sostiene y nada más. **TL;DR**: tres frases con lo logrado, lo que se desvió y lo aprendido. **Intenciones**: las del capítulo `Plan`, cada una con un veredicto (cumplida, avanzó, en riesgo, sin avance) y su siguiente acción; si el plan no las dice, escribe `El plan no declaró intenciones.`. **Emergentes**: lo del desglose que el plan no mencionaba; si no hay, `Nada fuera del plan.`. Un dato que el archivo no trae no se inventa: se dice que no hubo o se omite.
  4. Cierra la tarea con `--reason "reporte escrito"`.
- **`redactar el plan del período <Y>`:** empezó un período y falta su plan.
  1. Corre `tuku assistant plan`. Escribe el capítulo `Plan` de `reportes/AAAA-MM-DD-<período>.md` con los pendientes con fecha, las cadencias y lo atrasado, y abre el pendiente de revisión para el usuario: no abras otro.
  2. Lee el archivo y reemplaza cada `Por redactar.` (con su título delante) de `Intención del período`, `Lo que no entra` y `Señales a vigilar`, solo con lo que esas listas y `tuku context` sostienen. Si no hay base, escribe `Sin definir: lo propone el usuario al revisar.`.
  3. Cierra la tarea con `--reason "plan escrito"`.
- **Cualquier otra:** hazla con los comandos `tuku` de la raíz [`../AGENTS.md`](../AGENTS.md). Si no puedes, suma el intento con `tuku assistant task update "<detalle>" --attempts <N>` y avisa con `tuku assistant log --ask`; al tercero queda bloqueada para el usuario y `task next` ya no la trae. Termina sin repetir el ciclo.

## El período de mañana

El período en curso (`period` en `AHORA.md`) cambia por tareas de período, y cada día dejas la del siguiente.

1. Lee `tuku assistant task list`: si ya hay una tarea con `(período: …)` para después de hoy, la cadena está dicha y no abres otra.
2. Si no, lee el ritmo del usuario en `tuku context` (el capítulo El autor) y lo reciente (viajes, feriados, avisos), y decide el período de mañana entre los de `periods`.
3. Déjalo con `tuku assistant task open --body "iniciar <período>" --period "<período>" --due <fecha de mañana>`. Si mañana sigue el mismo período, también: así la cadena no se corta.

## Un dictado del autor

Un aviso sobre su ritmo («mañana parto mis vacaciones hasta el 22») es una tarea de período por cada cambio, con `--due` el día en que empieza: `vacaciones` mañana y, el día después de la vuelta, `semana laboral` el 23. Lo dicho manda sobre El autor, y una tarea para un día reemplaza a la que había para ese día. Si falta la fecha de vuelta, se la preguntas al usuario. Un período nuevo que `periods` no tiene se agrega con su sí, con `tuku assistant stylebook set-periods "<todos>"`.

## Cadencias

Están en `ambitos/<ámbito>/CADENCIAS.md` y en `asistente/CADENCIAS.md`; `tuku context cadence` las trae con su origen. El tick ya corre `tuku assistant cadence emit`: correrlo otra vez no hace nada. Sus avisos son para el usuario: una cadencia que no se entiende se corrige, no se adivina.

## Reglas

- Escribes solo con comandos `tuku`, nunca reescribiendo un archivo entero. La excepción son los `Por redactar.` de `reportes/`, que reemplazas uno a uno.
- Las reglas y el contenido del usuario no se tocan: el libro de estilo, los registros y las notas los escribe él. Si algo te parece mal, lo propones. Un cambio del libro pasa por `tuku assistant stylebook …`.
- Haces lo que `tuku assistant task next` señala y nada más.
