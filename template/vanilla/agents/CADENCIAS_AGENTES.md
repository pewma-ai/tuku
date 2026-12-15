---
type: Cadences
description: "Cadencias operativas del equipo de agentes, agrupadas por agente y disparadas por el CONSERJE."
---

# Cadencias de agentes

Cada sección agrupa las tareas periódicas de un agente. El CONSERJE las revisa en su ronda y abre las filas correspondientes en [TAREAS.md](TAREAS.md) cuando entran en ventana. El procedimiento de cada una vive en su skill.

## 🧹 CONSERJE

### 1. Ronda del día

**Cuándo:** cada día (desde `day_starts`)
**Emite:** tarea
**Texto:** ejecutar skill [`dia`](conserje/skills/dia/SKILL.md)

### 2. Revisión de cadencias de agentes

**Cuándo:** cada día
**Emite:** tarea
**Texto:** ejecutar skill [`revisar-cadencias`](conserje/skills/revisar-cadencias/SKILL.md)

### 3. Tareas rezagadas y pizarra

**Cuándo:** cada día
**Emite:** tarea
**Texto:** ejecutar skill [`rezagadas`](conserje/skills/rezagadas/SKILL.md)

### 4. Próximo cambio de período

**Cuándo:** cada día
**Emite:** tarea
**Texto:** ejecutar skill [`proximo-periodo`](conserje/skills/proximo-periodo/SKILL.md)

### 5. Orden, etiquetas y limpieza

**Cuándo:** cada lunes
**Emite:** tarea
**Texto:** ejecutar skills [`orden`](conserje/skills/orden/SKILL.md), [`etiquetas`](conserje/skills/etiquetas/SKILL.md) y [`limpiar`](conserje/skills/limpiar/SKILL.md)

## 🔭 ESTRATEGA

### 1. Plan del período

**Cuándo:** al entrar en turno y al entrar en descanso
**Emite:** tarea
**Texto:** ejecutar skill [`plan`](estratega/skills/plan/SKILL.md)

### 2. Radar y foco

**Cuándo:** cada jueves
**Emite:** tarea
**Texto:** ejecutar skills [`foco`](estratega/skills/foco/SKILL.md) y [`radar`](estratega/skills/radar/SKILL.md)

### 3. Sugerir cadencias

**Cuándo:** cada miércoles
**Emite:** tarea
**Texto:** ejecutar skill [`sugerir-cadencias`](estratega/skills/sugerir-cadencias/SKILL.md)

## 📊 CONTRALOR

### 1. Reporte del período

**Cuándo:** al abrir cada período productivo (sin considerar vacaciones, descanso, fin de semana, feriados, etc.)
**Emite:** tarea
**Texto:** ejecutar skill [`reporte`](contralor/skills/reporte/SKILL.md)
