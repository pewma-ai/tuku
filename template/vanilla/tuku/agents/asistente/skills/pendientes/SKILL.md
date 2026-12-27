---
name: "pendientes"
description: "Abrir, actualizar, cerrar y borrar pendientes del usuario con tuku todo, y resolver tareas del equipo sobre pendientes de cadencias."
x-tuku-origin: "tuku"
---

# Pendientes

## Comandos

```bash
tuku todo open --body "<texto>" --scope <ámbito> [--due <fecha> | --horizon <horizonte>] [--at "<cuándo>"]
tuku todo update "<texto o fragmento>" [--due <fecha> | --horizon <horizonte>] [--scope <ámbito>]
tuku todo close "<texto del pendiente>" [--reason "<qué pasó>"]
tuku todo delete "<texto o fragmento>"
```

## Reglas

- **Pedido vs compromiso en prosa:** pedido explícito («anota», «recuérdame») → `tuku todo open` inmediato. Compromiso en prosa («tengo que», «quedé de») → registrar hecho y proponer pendiente; abrir solo tras el sí (el `**Pendiente:**` queda como único registro).
- **Formato:** acción en infinitivo («asistir a la reunión de Emilia», no «Reunión de Emilia»). Fecha y hora van en `--due` (`"AAAA-MM-DD HH:MM"`), nunca en el texto.
- **Plazos relativos:** traducir «próximo turno» o «cuando esté en Santiago» a fecha usando el ritmo del vault, o preguntar al usuario. Si indica cuándo se comprometió, pasar `--at`.
- **Cerrar (`close`):** repetir el texto exacto del pendiente abierto; si cuenta cómo terminó, pasarlo en `--reason` (queda como único registro en [`AHORA.md`](../../../../../AHORA.md)).
- **Borrar (`delete`):** usar para duplicados o errores que deben eliminarse de [`PENDIENTES.md`](../../../../../PENDIENTES.md) sin dejar rastro en [`AHORA.md`](../../../../../AHORA.md).

## Tareas de cadencias

- **`decidir qué hacer con el pendiente anterior de <cadencia>`:** correr `tuku context cadence`. Si quedó obsoleto → `tuku todo close "<texto>" --reason "no se hizo"` + `tuku agents cadences`. Si se acumula → dejar abierto. Si hay duda → preguntar al usuario en [`PIZARRA.md`](../../../PIZARRA.md). Al terminar, borrar la fila en [`TAREAS.md`](../../../TAREAS.md).
