---
name: pendientes
description: "Abrir, actualizar y cerrar pendientes del usuario con tuku todo, y resolver tareas del equipo sobre pendientes de cadencias."
---

# Pendientes

Un pendiente nace de un compromiso o de un pedido: «anota», «recuérdame», «tengo que», «hay que», «que no se me olvide». Antes de la primera escritura de la sesión, lee el capítulo [Pendientes](../../../../LIBRO-DE-ESTILO.md#pendientes) del libro de estilo.

## Comandos

```bash
tuku todo open --body "<texto>" --scope <ámbito> [--due <fecha>]
tuku todo update "<texto o fragmento>" [--due <fecha>] [--horizon <horizonte>] [--scope <ámbito>]
tuku todo close "<texto del pendiente>" [--reason "<qué pasó>"]
```

## Reglas de pendientes

1. **Un compromiso en prosa se propone como pendiente.** «Quedé de enviársela el martes» propone abrir «enviar la cotización a Colegio Los Robles», con `--due` el martes. Es pendiente desde el sí, y el `**Pendiente:**` es su único registro.
2. **Se abre lo que el usuario pidió o aprobó,** y se cierra solo lo que estuvo pendiente.
3. **Un plazo que no es una fecha se traduce o se pregunta.** «Cuando esté en Santiago» o «el próximo turno» se vuelven una fecha con lo que el vault sabe del ritmo del usuario, o se le pregunta.
4. **Al cerrar, el texto se repite tal cual** el del pendiente abierto. Si el usuario cuenta cómo terminó («lo hizo Carmen», «se la envié por correo»), va como explicación, y el cierre es su único registro.
5. **El texto es la acción, en infinitivo:** «asistir a la reunión de apoderados de Emilia», y no «Reunión de apoderados de Emilia». El día y la hora van en `--due` (`--due "2026-08-13 19:00"`), nunca en el texto.

## Tareas del equipo sobre pendientes

- **`decidir qué hacer con el pendiente anterior de <cadencia>`:** la cadencia espera porque el pendiente de la ocurrencia anterior sigue abierto. Lee la cadencia con `tuku context cadence`. Si quedó obsoleto (el pasaje de un viaje que ya pasó), lo cierras con `tuku todo close "<texto>" --reason "no se hizo"` y corres `tuku assistant cadence emit`. Si se acumula (los gastos comunes de noviembre se siguen debiendo), lo dejas. Si dudas, dejas la pregunta para el usuario en [la pizarra](../../../PIZARRA.md). En los tres casos cierras la tarea.
- **`preguntar cuánto ponerse al día`:** TUKU estuvo días sin correr y la ronda no emitió lo atrasado. La pregunta ya está en [la pizarra](../../../PIZARRA.md): no abras pendientes de los días perdidos. Cierras la tarea en [tareas](../../../TAREAS.md) y se lo preguntas al usuario en la próxima conversación, con cuántos días fueron.
