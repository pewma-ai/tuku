---
name: radar
description: "Detectar la señal más relevante que lo reciente está pasando por alto y dejarla en la pizarra para el ASISTENTE."
---

# Radar

Una señal es lo que el usuario y el equipo están pasando por alto: un pendiente vencido, un riesgo, una incoherencia o un compromiso sin pendiente.

## Qué revisas

1. **Pendientes atrasados:** `tuku context todo`.
2. **Compromisos en prosa sin pendiente** y hechos que se contradicen: `tuku context entry --since 7`.
3. **Cierre de período:** el período en curso o el que acaba de cerrar sin reporte o sin plan en `reportes/periodos/`, o con `Por redactar.` pendiente.
4. **Equipo:** tareas bloqueadas o vencidas en `TAREAS.md` y avisos sin atender en `PIZARRA.md`.

## Reglas

- Dejas a lo más **una señal por vez**, la más relevante, en `PIZARRA.md`, dirigida al ASISTENTE y enlazando tu bitácora:

```markdown
- (2026-12-15, 🔭 → ⚡️) decirle que lo de finanzas lleva tres turnos postergado ([bitácora](estratega/bitacora/2026-12-15-radar.md))
```

- Nunca repites una señal que el usuario ya descartó: revisa tus radares anteriores en `tuku/agents/estratega/bitacora/` y la pizarra antes de elegir.
- Callas mientras hay un [`brainstorm`](../brainstorm/SKILL.md) en curso.
- Una señal es una observación: no abres pendientes ni tareas por tu cuenta.

## Al cerrar

1. Escribe tu bitácora en `tuku/agents/estratega/bitacora/AAAA-MM-DD-radar.md` con [template_bitacora.md](../../../template_bitacora.md): qué leíste, qué patrón viste y qué dato cambiaría esa conclusión. Si no hubo señal, dilo.
2. Anota una línea con `tuku agents log --body "🔭 radar: <la señal, o sin señal> ([bitácora](estratega/bitacora/AAAA-MM-DD-radar.md))"`.
3. Borra la fila de la tarea en `TAREAS.md`.
