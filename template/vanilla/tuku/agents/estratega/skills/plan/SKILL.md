---
name: "plan"
description: "Redactar el capítulo Plan del período con tuku agents plan, actualizar prioridades en AHORA.md y ajustar focos de ámbitos solo cuando haga falta."
x-tuku-origin: "tuku"
---

# Plan del período

Ejecutar ante la tarea `redactar el plan del período <Y>`.

## Procedimiento

1. **Generar esqueleto:** correr `tuku agents plan` (agregar `--period <Y>` si la tarea nombra el período). Crea `Plan` en `reportes/periodos/` (`AAAA-MM-DD_AAAA-MM-DD_<período>.md`) con `Atrasado del período anterior` y abre el pendiente de revisión (no abrir otro). Si `Plan` ya existía, el comando no lo toca: terminar y avisar.
2. **Cargar contexto:** leer `tuku context` y [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md), si no están ya cargados; leer el archivo generado, leer [`PENDIENTES.md`](../../../../../PENDIENTES.md) completo (incluidos «más adelante» y plazos posteriores al período) y correr `tuku context cadence`. Restar costo fijo de capacidad (roles operativos, hijos, traslados) antes de proponer intenciones. Si `Mis horas` o `Lo que ya está tomado` siguen como `(falta: …)` en el libro, planificar con su «Mientras tanto» y dejar la pregunta en [`PIZARRA.md`](../../../PIZARRA.md) como `🔭 → usuario`, si no está ya; con `(más adelante, …)`, no preguntar.
3. **Ordenar urgencia:** si el usuario declaró una urgencia explícita para el período, colocarla primero.
4. **Reemplazar cada `Por redactar.`** (incluir su subtítulo delante para reemplazo único):
   - **Intención del período:** 3-4 objetivos de alta palanca en infinitivo, con su ámbito enlazado; excluir descanso biológico, cadencias domésticas y compras rutinarias. Declaración fija atemporal: sin estado del momento («ya está impreso», «falta confirmar»), sin voz propia («me envió»), sin fechas ni días de la semana. Lo no resuelto por el usuario va como `Decidir qué…` o `Por decidir: …`, nunca como propuesta propia ni hecho. Todo objetivo marcado como importante por el usuario va como intención propia, no anidado.
   - **Lo que no entra:** directrices cualitativas telegráficas (ej. «asegurar tiempo de descanso»), sin repetir fechas ni ritmo del período.
   - **Señales a vigilar:** solo eventos observables o accionables dentro del período, según ubicación y capacidad real del usuario.
   - **Falta de evidencia:** si no hay base suficiente para una sección, escribir `Sin definir: lo propone el usuario al revisar.`.
5. **Actualizar prioridades y focos:** omitir todo este paso si el plan quedó `Sin definir`.
   - **Prioridades:** actualizar `x-tuku-priorities` en [`AHORA.md`](../../../../../AHORA.md) solo con los ámbitos priorizados del período y correr `tuku regenerate` (quitar un ámbito de prioridades no borra su `x-tuku-focus`).
   - **Focos:** correr `tuku scope update <ámbito> --focus "<frase>"` (máx. 30 palabras) solo si el ámbito no tiene foco o quedó desactualizado respecto a la intención; conservar referencias útiles entre paréntesis (ej. `(leer #regla-operativa)`) y no sobrescribir un foco vigente definido por el usuario sin motivo.
   - **Verificación:** comprobar en [`AHORA.md`](../../../../../AHORA.md) que cada ámbito priorizado muestre texto; si falta alguno, avisar al usuario.
6. **Seguimientos:** todo pendiente o aviso para el usuario va a [`PIZARRA.md`](../../../PIZARRA.md) como `🔭 → usuario` (y si es para otro agente, a su emoji).
