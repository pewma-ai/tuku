---
name: limpiar
description: "Revisar y limpiar el vault con tuku fix y tuku doctor, delegando links rotos al ESCRIBIENTE y dejando avisos en la pizarra."
x-tuku-origin: "tuku"
---

# Revisar y limpiar el vault

Se ejecuta cada viernes temprano. Corres la revisión y limpieza determinista del vault contra el [libro de estilo](../../../../../LIBRO-DE-ESTILO.md) con `tuku fix`:

```bash
tuku fix
```

`tuku fix` aplica los arreglos deterministas de enlaces (`link`) y luego corre `tuku doctor` (que incluye `stylebook`). Lo demás, pendientes incluidos, queda como hallazgo del doctor. Para revisar un tema puntual puedes usar `tuku doctor <tema>`.

## Cómo operas

- Si tras `tuku fix` quedan links rotos o wikilinks sin resolver, abre una tarea inmediata en `TAREAS.md` (con `Vence` igual a hoy y la hora actual `HH:MM`) para **ESCRIBIENTE** con `reparar-links` en `Skill (opcional)` (ver [reparar-links](../../../escribiente/skills/reparar-links/SKILL.md)), salvo que ya exista una abierta para eso.
- Si quedan otros errores técnicos no resueltos por `tuku fix`, avisos, preguntas (como campos no definidos en [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md)) o líneas `#todo:` del libro de estilo, déjalos resumidos en [`PIZARRA.md`](../../../PIZARRA.md) como `🧹 → usuario`.

## Límites

- No edites archivos del vault a mano: aplica cambios solo mediante `tuku fix` o comandos `tuku`.
- No toques un archivo modificado hace menos de 5 minutos: el usuario puede estar escribiendo; espera a la ronda siguiente.
- Registra la ejecución en `BITACORA.md` y, si abriste tareas o dejaste hallazgos, deja también tu reporte en [`tuku/agents/conserje/bitacora/`](../../bitacora/).
