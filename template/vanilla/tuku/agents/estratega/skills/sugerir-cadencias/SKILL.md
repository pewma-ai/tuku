---
name: sugerir-cadencias
description: "Revisar el último mes de bitácora para detectar rutinas o compromisos repetidos que convenga convertir en cadencias y sugerirlos en la pizarra."
x-tuku-enabled: false
x-tuku-origin: "tuku"
---

SKILL deshabilitado por ahora, necesita refactor: no ejecutes sus pasos; solo anota la invocación omitida en BITACORA.md, cierra su tarea con `tuku agents done estratega` si aplica, y termina. #Tuku-REFACTOR

# Sugerir cadencias

Al encenderla, agrega su cadencia bajo `## 🔭 ESTRATEGA` en [`CADENCIAS_AGENTES.md`](../../../CADENCIAS_AGENTES.md): `cada miércoles`.

Una vez a la semana revisas el último mes de actividad del usuario para detectar hábitos, pagos, entregas o revisiones que se repiten y que aún no están declarados como cadencia.

## Procedimiento

1. Lee el último mes de la bitácora histórica (`reportes/bitacoras/`), y consulta las cadencias existentes con `tuku context cadence`.
2. Identifica hechos o compromisos que se repiten con un ritmo reconocible (semanal, mensual, por período) y que no tengan ya una cadencia en su ámbito ni hayan sido descartados antes.
3. Si encuentras candidatas sólidas, deja un mensaje breve al usuario en `PIZARRA.md` (dirigido a `→ usuario` / `⚡️`) proponiendo las cadencias detectadas con su frecuencia estimada y enlace a tu bitácora:

```markdown
- (AAAA-MM-DD, 🔭 → usuario) detecté rutinas repetidas en el último mes que podrían ser cadencia: <resumen breve> ([bitácora](estratega/bitacora/AAAA-MM-DD-sugerir-cadencias.md))
```

4. Escribe tu bitácora con las fechas y registros que sostienen cada sugerencia, y cierra la tarea en `TAREAS.md`. Si no hay candidatas nuevas, cierra la tarea sin escribir en la pizarra.

## Reglas

- Nunca creas ni modificas un `CADENCIAS.md` por tu cuenta: solo propones.
- Cada sugerencia debe apoyarse en al menos dos registros concretos del período revisado.
