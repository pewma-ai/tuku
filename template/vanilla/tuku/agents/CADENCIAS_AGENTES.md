---
type: Cadences
description: "Cadencias operativas del equipo de agentes, agrupadas por agente y disparadas por el CONSERJE."
---

# Cadencias de agentes

> [!note] Cómo funciona
> Agrupadas bajo `## 🧹 AGENTE`, tareas numeradas (`### 1. …`). Al cerrar una tarea, `tuku` agenda la próxima en [TAREAS.md](TAREAS.md); 🧹 revisa que no falte ninguna. El procedimiento vive en cada skill.
> `Cuándo` con fecha: `cada día`, `cada 2 días`, `cada viernes`, `los días 1 y 15 de cada mes`, con `a las 07:00 y 13:00` si importa la hora. Entre paréntesis, comentarios.

## 🧹 CONSERJE

### 1. Ronda del día

**Cuándo:** cada día (desde `day_starts`)
**Emite:** tarea
**Texto:** ejecutar skill [`ronda-del-dia`](conserje/skills/ronda-del-dia/SKILL.md)

### 2. Revisión de cadencias de agentes

**Cuándo:** cada día (junto con la ronda)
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

**Cuándo:** cada 2 días a las 12:00
**Emite:** tarea
**Texto:** ejecutar skill [`radar`](estratega/skills/radar/SKILL.md)

### 3. Sugerir cadencias

**Cuándo:** cada miércoles
**Emite:** tarea
**Texto:** ejecutar skill [`sugerir-cadencias`](estratega/skills/sugerir-cadencias/SKILL.md)

### 4. Actualizar modelo de usuario

**Cuándo:** los días 1 y 15 de cada mes
**Emite:** tarea
**Texto:** ejecutar skill [`actualizar-modelo-usuario`](estratega/skills/actualizar-modelo-usuario/SKILL.md)

## 📊 REPORTERO

### 1. Reporte del período

**Cuándo:** al abrir cada período productivo (sin considerar vacaciones, descanso, fin de semana, feriados, etc.)
**Emite:** tarea
**Texto:** ejecutar skill [`reporte`](reportero/skills/reporte/SKILL.md)

## 🛠️ CUÑADO

> [!info] Sección de usuario
> Cadencias propias de las skills a medida del cuñado.
