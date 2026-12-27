---
name: pendientes
description: "Abrir, actualizar y cerrar pendientes del usuario con tuku todo, y resolver tareas del equipo sobre pendientes de cadencias."
---

# Pendientes

Un pendiente nace de un pedido o de un compromiso. Un pedido («anota», «recuérdame», «que no se me olvide») se abre al momento. Un compromiso dicho en prosa («tengo que», «hay que», «quedé de») se propone, y se abre con el sí del usuario. Antes de la primera escritura de la sesión, lee el capítulo [Pendientes](../../../../../LIBRO-DE-ESTILO.md#pendientes) del libro de estilo.

## Comandos

```bash
tuku todo open --body "<texto>" --scope <ámbito> [--due <fecha> | --horizon <horizonte>]
tuku todo update "<texto o fragmento>" [--due <fecha> | --horizon <horizonte>] [--scope <ámbito>]
tuku todo close "<texto del pendiente>" [--reason "<qué pasó>"]
tuku todo delete "<texto o fragmento>"
```

## Reglas de pendientes

1. **Un compromiso en prosa se propone y se espera.** En ese turno registras el hecho y preguntas; `tuku todo open` corre después del sí. «Quedé de enviársela el martes» propone abrir «enviar la cotización a Colegio Los Robles», con `--due` el martes. Es pendiente desde el sí, y el `**Pendiente:**` es su único registro.
2. **Un plazo que no es una fecha se traduce o se pregunta.** «Cuando esté en Santiago» o «el próximo turno» se vuelven una fecha con lo que el vault sabe del ritmo del usuario, o se le pregunta.
3. **Al cerrar, el texto se repite tal cual** el del pendiente abierto. Si el usuario cuenta cómo terminó («lo hizo Carmen», «se la envié por correo»), va como explicación en `--reason`, y el cierre es su único registro.
4. **Cuándo se prometió.** Si el usuario dice cuándo adquirió el compromiso («hoy en la mañana quedé de…»), va en `--at`; sin él, el registro queda con la hora de ahora.
5. **El texto es la acción, en infinitivo:** «asistir a la reunión de apoderados de Emilia», y no «Reunión de apoderados de Emilia». El día y la hora van en `--due` (`--due "2026-08-13 19:00"`), nunca en el texto.
6. **Borrar vs cerrar:** usa `tuku todo delete` cuando el usuario pide borrar o descartar un pendiente sin dejar registro en la bitácora (por ejemplo un duplicado o algo ya reportado antes). Usa `tuku todo close` cuando quiere dejar constancia del cierre en `AHORA.md`.

## Tareas del equipo sobre pendientes

- **`decidir qué hacer con el pendiente anterior de <cadencia>`:** la cadencia espera porque el pendiente de la ocurrencia anterior sigue abierto. Lee la cadencia con `tuku context cadence`. Si quedó obsoleto (el pasaje de un viaje que ya pasó), lo cierras con `tuku todo close "<texto>" --reason "no se hizo"` y corres `tuku agents cadences`. Si se acumula (los gastos comunes de noviembre se siguen debiendo), lo dejas. Si dudas, dejas la pregunta para el usuario en `PIZARRA.md`. En los tres casos cierras la tarea borrando su fila de `TAREAS.md`.
