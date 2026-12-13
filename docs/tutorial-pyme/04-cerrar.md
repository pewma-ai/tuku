# 4. Cerrar

> Cerrar es el mismo `**Pendiente:**` con el texto tachado, y a continuación cómo terminó.

> [!tip] Dictado, martes 16:05
> Listo, le mandé la cotización a don Rodolfo por correo.

```bash
TUKU_NOW="2026-08-11 16:05" tuku todo close "enviar la cotización a Colegio Los Robles" --reason "se la envié por correo"
```

> [!check] Qué debe quedar
> - Bajo el martes: `- [colegio-los-robles](ambitos/colegio-los-robles/colegio-los-robles.md): (16:05) **Pendiente:** ~~enviar la cotización a Colegio Los Robles~~ se la envié por correo`.
> - La fila ya no está en `PENDIENTES.md`, ni el pendiente en la vista de `Colegio Los Robles`.
> - El registro del lunes que lo abrió sigue ahí: se abrió otro día.

El cierre cae en el ámbito de la fila que cierra. El texto se repite tal cual; sin `--reason`, queda solo lo tachado. Si se abre y se cierra el mismo día, queda solo el cierre.

Siguiente: [5. Revisar](05-revisar.md).
