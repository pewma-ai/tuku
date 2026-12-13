# 2. Pendientes

> Un compromiso abierto: un registro `**Pendiente:**` y una fila en `PENDIENTES.md`, escritos por un solo comando.

> [!tip] Dictado, lunes 10:20
> Quedé de enviarle la cotización a don Rodolfo el martes.

```bash
TUKU_NOW="2026-08-10 10:20" tuku todo open --body "enviar la cotización a Colegio Los Robles" --due 2026-08-11
```

> [!check] Qué debe quedar
> - En `AHORA.md`: `- [personal](ambitos/personal/personal.md): (10:20) **Pendiente:** enviar la cotización a Colegio Los Robles`.
> - En `PENDIENTES.md`, una fila `con fecha`, que vence `2026-08-11` y fue creada el `2026-08-10`.
> - En `ambitos/PENDIENTES-AMBITOS.md`, el pendiente bajo `Personal`, que la página de `personal` transcluye.

El texto va en infinitivo: es el mismo en el registro y en la fila, y así el cierre los encuentra.

> [!tip] Dictado, sin hora
> Emilia tiene reunión de apoderados el jueves a las siete.

```bash
TUKU_NOW="2026-08-10 18:05" tuku todo open --at 2026-08-10 --body "asistir a la reunión de apoderados de Emilia" --due "2026-08-13 19:00"
```

> [!check] Qué debe quedar
> - El registro `**Pendiente:** asistir a la reunión de apoderados de Emilia`, sin hora.
> - Su fila vence `2026-08-13 19:00`.
> - Arriba de los días, la ventana «Pendientes de los próximos 7 días» la lista, y aparece el día `## Jueves 13 de agosto` con su bloque «Pendientes del día».

La ventana y el bloque del jueves los derivan los comandos desde `PENDIENTES.md`. Todavía llevan el formato anterior, `- [ámbito](ruta) - texto`.

Siguiente: [3. Ámbitos](03-ambitos.md).
