# 5. Revisar

> `tuku context` lee lo que hay y `tuku doctor` señala lo que no calza. Ninguno escribe.

```bash
TUKU_NOW="2026-08-11 16:10" tuku context todo
```

> [!check] Qué debe salir
> `- con fecha, vence 2026-08-13 19:00: asistir a la reunión de apoderados de Emilia (personal)`

```bash
TUKU_NOW="2026-08-11 16:10" tuku doctor
```

> [!check] Qué debe salir
> `doctor: el vault está sano.`

Sin `TUKU_NOW`, `doctor` usa el reloj real y avisa que el 10 de agosto quedó fuera de la ventana de `AHORA.md`. Cualquier comando que escriba sin `TUKU_NOW` archivaría esos días en `bitacoras/`.

> [!warning] Edita a mano
> Rompe un registro y mira qué dice `doctor`.
>
> ```edit
> AHORA.md: reemplaza "**Señal:** pierdo ventas" por "**señal** pierdo ventas"
> deshacer
> ```

> [!check] Qué debe salir
> `AHORA.md:21: error: **señal** está mal escrita. Escríbela exactamente **Señal:**, como en el libro de estilo.`
>
> Cada hallazgo dice la línea, qué está mal y cómo queda bien. Un agente lo arregla con esa salida y el [libro de estilo](vault-inicial/LIBRO-DE-ESTILO.md), sin más contexto.

Siguiente: [6. Con un agente](06-con-un-agente.md).
