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
**Texto:** ejecutar skill [`ronda-del-dia`](conserje/skills/ronda-del-dia/SKILL.md)

### 2. Revisión de cadencias de agentes

**Cuándo:** cada día
**Emite:** tarea
**Texto:** ejecutar skill [`revisar-cadencias`](conserje/skills/revisar-cadencias/SKILL.md)

### 3. Consolidar registros de ayer

**Cuándo:** cada día
**Emite:** tarea
**Texto:** ejecutar skill [`consolidar`](conserje/skills/consolidar/SKILL.md)

### 4. Limpieza y doctor del vault

**Cuándo:** cada viernes temprano
**Emite:** tarea
**Texto:** ejecutar skill [`limpiar`](conserje/skills/limpiar/SKILL.md)

## 🔭 ESTRATEGA

### 1. Plan del período

**Cuándo:** al abrir cada período productivo (sin considerar vacaciones, descanso, fin de semana, feriados, etc.)
**Emite:** tarea
**Texto:** ejecutar skill [`plan`](estratega/skills/plan/SKILL.md)

### 2. Radar

**Cuándo:** cada jueves
**Emite:** tarea
**Texto:** ejecutar skill [`radar`](estratega/skills/radar/SKILL.md)

### 3. Sugerir cadencias

**Cuándo:** cada miércoles
**Emite:** tarea
**Texto:** ejecutar skill [`sugerir-cadencias`](estratega/skills/sugerir-cadencias/SKILL.md)

### 4. Resumir lo aprendido

**Cuándo:** el día 1 de cada mes
**Emite:** tarea
**Texto:** ejecutar skill [`resumir-aprendido`](estratega/skills/resumir-aprendido/SKILL.md)

## 📊 CONTRALOR

### 1. Reporte del período

**Cuándo:** al abrir cada período productivo (sin considerar vacaciones, descanso, fin de semana, feriados, etc.)
**Emite:** tarea
**Texto:** ejecutar skill [`reporte`](contralor/skills/reporte/SKILL.md)
