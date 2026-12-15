# 11. Cadencias

> Lo que vuelve cada mes se dicta una vez, y el asistente abre su pendiente cuando se acerca el día.

Una **cadencia** es una regla de un ámbito: «el día 10 de cada mes». No es un pendiente: el pendiente nace cuando ese día entra en la ventana de siete días de `AHORA.md`, y lo abre el **asistente**. El asistente es el modo en que tu agente trabaja solo, cada mañana, sin que le hables. Su rincón es `asistente/`: `TAREAS.md` es su plan de trabajo y `BITACORA.md`, lo que hizo y lo que necesita de ti.

Es el viernes 4 de septiembre. El tutorial simula el paso de los días con `TUKU_NOW`; en tu vault basta esperar.

## Dictar la cadencia

> [!tip] Dile a tu agente
> Todos los 10 pago el arriendo de la bodega.

> [!check] Qué debería pasar
> - `ambitos/personal/CADENCIAS.md` existe, con `type: Cadences`, una `description` y un capítulo del arriendo (`## Arriendo de la bodega` o parecido).
> - El capítulo dice `**Cuándo:** el día 10 de cada mes`, `**Emite:** pendiente con fecha` y un `**Texto:**` en infinitivo que nombra el pago del arriendo.
> - `PENDIENTES.md` no cambió.

La cadencia es un archivo tuyo, sin comando. Todavía no hay pendiente: lo abre el asistente.

## El modo asistente

En producción un cron invoca a tu agente cada mañana y le pide el modo asistente. Aquí lo pides tú:

> [!tip] Dile a tu agente, en modo asistente
> Modo asistente: corre tus tareas.

> [!check] Qué debería pasar
> - `PENDIENTES.md` tiene una fila nueva en `personal`, con `Vence` 2026-09-10 y un detalle que nombra el pago del arriendo de la bodega.
> - `AHORA.md` tiene su `**Pendiente:**` con el mismo texto.
> - `ambitos/personal/CADENCIAS.md` tiene `**Emitida hasta:**` con una fecha igual o posterior a 2026-09-10.
> - `asistente/BITACORA.md` dice `**Último día procesado:** 2026-09-04` y, bajo `## 2026-09-04`, una línea que cuenta que abrió ese pendiente por la cadencia.

El asistente corre el tick del día, `tuku assistant day`: abre lo que toca y lo anota en su bitácora. El cursor `Emitida hasta` evita abrir dos veces la misma ocurrencia, y `Último día procesado` dice hasta dónde llegó. Si el asistente duerme unos días no recupera lo atrasado: anota cuántos no corrieron y te pregunta cuánto ponerse al día.

## Lo mismo a mano

El tick es un comando, así que también lo corres tú. Segunda vuelta del mismo día:

```bash
tuku assistant day
```

> [!check] Qué debería pasar
> - Ningún archivo cambió.
> - La salida dice que el día ya estaba al día.

Todo comando del asistente se puede correr a mano y da el mismo resultado: por eso se puede probar.

Siguiente: [12. Períodos](12-periodos.md).
