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
  2. Lee el archivo entero y corre `tuku context learned`. Es un archivo del asistente: puedes editarlo, pero solo para reemplazar cada `Por redactar.`; al editar incluye en el texto a reemplazar el título que lo precede, así es único. `Desglose por ámbito` y `Wins y Señales` los rehace el comando: no los toques.
  3. Redacta con lo que el archivo sostiene y nada más. **TL;DR**: tres frases con lo logrado, lo que se desvió y lo aprendido. **Intenciones**: las del capítulo `Plan`, cada una con un veredicto (cumplida, avanzó, en riesgo, sin avance) y su siguiente acción; si el plan no las dice, escribe `El plan no declaró intenciones.`. **Emergentes**: lo del desglose que el plan no mencionaba; si no hay, `Nada fuera del plan.`. Un dato que el archivo no trae no se inventa: se dice que no hubo o se omite.
  4. Cierra la tarea con `--reason "reporte escrito"`.
- **`redactar el plan del período <Y>`:** empezó un período y falta su plan.
  1. Corre `tuku assistant plan`. Escribe el capítulo `Plan` de `reportes/AAAA-MM-DD-<período>.md` con los pendientes con fecha, las cadencias y lo atrasado, y abre el pendiente de revisión para el usuario: no abras otro.
  2. Lee el archivo, corre `tuku context learned` y reemplaza cada `Por redactar.` (con su título delante) de `Intención del período`, `Lo que no entra` y `Señales a vigilar`, solo con lo que esas listas y `tuku context` sostienen. Si no hay base, escribe `Sin definir: lo propone el usuario al revisar.`.
  3. Cierra la tarea con `--reason "plan escrito"`.
- **`redactar el reporte del trimestre <X>`, `del año <X>` o `del mes <X>`:** un nivel de calendario cerró y falta su reporte, que resume los reportes de nivel inferior del rango. Es de nivel estratega.
  1. Corre `tuku assistant report --level <trimestre|año|mes> --for <X>`, con el nivel y el nombre del detalle de la tarea (`--level trimestre --for 2026-T4`). Escribe `reportes/<X>.md` con un capítulo `Reportes incluidos` (cada reporte de abajo, con su TL;DR y sus Wins y Señales, enlazado) y `Sin reporte`; también abre el pendiente de revisión: no abras otro.
  2. Lee el archivo entero y corre `tuku context learned`. Reemplaza solo los `Por redactar.` de `TL;DR` y `Lecciones`, con el título que los precede para que sea único. `Reportes incluidos` y `Sin reporte` los rehace el comando: no los toques.
  3. **TL;DR**: tres frases con lo logrado, lo que se desvió y lo aprendido en el rango, sacadas de los TL;DR que el archivo trae. **Lecciones**: lo que se repite en dos o más de esos reportes, con el enlace de cada uno; si nada se repite, `Sin lecciones: lo propone el usuario al revisar.`. Un reporte de abajo sin redactar no se inventa: se dice que falta.
  4. Si lo que lees te sostiene una inferencia sobre el usuario, anótala como dice [Lo aprendido](#lo-aprendido). Cierra la tarea con `--reason "reporte escrito"`.
- **Cualquier otra:** hazla con los comandos `tuku` de la raíz [`../AGENTS.md`](../AGENTS.md). Si no puedes, suma el intento con `tuku assistant task update "<detalle>" --attempts <N>` y avisa con `tuku assistant log --ask`; al tercero queda bloqueada para el usuario y `task next` ya no la trae. Termina sin repetir el ciclo.

## El período de mañana

El período en curso (`period` en `AHORA.md`) cambia por tareas de período, y cada día dejas la del siguiente.

1. Lee `tuku assistant task list`: si ya hay una tarea con `(período: …)` para después de hoy, la cadena está dicha y no abres otra.
2. Si no, lee el ritmo del usuario en `tuku context` (el capítulo Capacidad y restricciones) y lo reciente (viajes, feriados, avisos), y decide el período de mañana entre los de `periods`.
3. Déjalo con `tuku assistant task open --body "iniciar <período>" --period "<período>" --due <fecha de mañana>`. Si mañana sigue el mismo período, también: así la cadena no se corta.

## Un dictado del autor

Un aviso sobre su ritmo («mañana parto mis vacaciones hasta el 22») es una tarea de período por cada cambio, con `--due` el día en que empieza: `vacaciones` mañana y, el día después de la vuelta, `semana laboral` el 23. Lo dicho manda sobre Capacidad y restricciones, y una tarea para un día reemplaza a la que había para ese día. Si falta la fecha de vuelta, se la preguntas al usuario. Un período nuevo que `periods` no tiene se agrega con su sí, con `tuku assistant stylebook set-periods "<todos>"`.

## Lo aprendido

[`APRENDIDO.md`](APRENDIDO.md) guarda lo que infieres del usuario y de sus proyectos, cada inferencia con los registros que la sostienen. No lo lees en cada sesión: corre `tuku context learned` cuando

- vas a redactar un plan o un reporte,
- vas a sugerirle algo al usuario,
- dudas qué pensaría el usuario de algo, o
- redactas un reporte del trimestre, del año o del mes.

Anotas una inferencia solo con evidencia de los registros y cuando se repite: dos o más registros que dicen lo mismo, nunca un hecho que pasó una vez. `tuku assistant learn --body "la regla, en una línea" --evidence "AAAA-MM-DD: el registro, tal cual" --evidence "AAAA-MM-DD: otro registro" [--topic tema]`. Sin evidencia el comando la rechaza; si ya estaba, suma la evidencia nueva.

Una inferencia que cambiaría cómo trabajas con el usuario («revisa los planes el lunes temprano») no se escribe en el libro: se la ofreces. `tuku assistant learn mark "<la regla>" --status ofrecida` deja en la bitácora la pregunta como `- [ ]`, y se la hace el agente que conversa en su próxima sesión, con sus palabras. Solo con su sí pasa al capítulo El autor, y la marcas `aceptada`; si dice que no, `descartada`.

## Cadencias

Están en `ambitos/<ámbito>/CADENCIAS.md` y en `asistente/CADENCIAS.md`; `tuku context cadence` las trae con su origen. El tick ya corre `tuku assistant cadence emit`: correrlo otra vez no hace nada. Sus avisos son para el usuario: una cadencia que no se entiende se corrige, no se adivina.

## Reglas

- Escribes solo con comandos `tuku`, nunca reescribiendo un archivo entero. La excepción son los `Por redactar.` de `reportes/`, que reemplazas uno a uno.
- Las reglas y el contenido del usuario no se tocan: el libro de estilo, los registros y las notas los escribe él. Si algo te parece mal, lo propones. Un cambio del libro pasa por `tuku assistant stylebook …`.
- **Sin cambios masivos sin autorización explícita.** No ejecutes operaciones que modifiquen múltiples archivos, ámbitos, notas o pendientes en bloque salvo autorización explícita del usuario. Si una tarea implica un cambio masivo, detente, avisa con `tuku assistant log --ask --body "…"` y deja la tarea abierta.
- Haces lo que `tuku assistant task next` señala y nada más.
