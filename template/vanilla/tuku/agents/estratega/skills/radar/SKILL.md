---
name: "radar"
description: "Detectar la señal más relevante pasada por alto en lo reciente y dejarla en PIZARRA.md como 🔭 → usuario."
x-tuku-gate: "tuku agents gate radar"
x-tuku-origin: "tuku"
---

# Radar

Señal = riesgo, incoherencia, pendiente crítico vencido, compromiso sin pendiente o frente estratégico/personal postergado que el usuario y el equipo están pasando por alto.

## Fuentes a cruzar (leer en paralelo en 1-2 turnos)

1. **Contexto base:** `tuku context`, si no está ya cargado (trae prioridades, pendientes atrasados y próximos días) + `tuku context entry --since 7` para actividad reciente y compromisos sin pendiente.
2. **Reportes y equipo:** solo el período en curso y el último cerrado en `reportes/periodos/` (buscar `Por redactar.` o señales a vigilar); [`TAREAS.md`](../../../TAREAS.md) y [`PIZARRA.md`](../../../PIZARRA.md).
3. **Sin repeticiones:** solo los **últimos 2** archivos de `reportes/radar/`.
- **No leer:** [`AHORA.md`](../../../../../AHORA.md), [`RESUMEN-AMBITOS.md`](../../../../../ambitos/RESUMEN-AMBITOS.md), `tuku context todo`, [`BITACORA.md`](../../../BITACORA.md) ni [`APRENDIDO.md`](../../../APRENDIDO.md) (solo abrir `APRENDIDO.md` si detectas una tensión nueva para anotar).

## Reglas

- **Máximo una señal por corrida (solo si vale la pena):** elegir la de mayor impacto y publicarla en [`PIZARRA.md`](../../../PIZARRA.md) como `🔭 → usuario` enlazando el reporte (si no hay señal valiosa, no escribir en `PIZARRA.md`):
  `- (AAAA-MM-DD, 🔭 → usuario) <señal concreta con evidencia> ([radar](../../reportes/radar/AAAA-MM-DD-radar.md))`
- **Silencio en brainstorm:** no emitir radar mientras hay un [`brainstorm`](../brainstorm/SKILL.md) en curso.
- **Reporte telegráfico (`reportes/radar/AAAA-MM-DD-radar.md`, máx. ~25 líneas):** `type: "Report"` (reglas en [`reportes/AGENTS.md`](../../../../../reportes/AGENTS.md)); incluir solo: señal principal (o «sin señal»), 3-4 bullets de evidencia, 2-3 opciones en una línea con recomendación, y qué dato cambiaría la conclusión. Omitir sección larga de fuentes.
- **Cierre ligero:** un solo `tuku agents log` al terminar; no correr `tuku doctor`.
