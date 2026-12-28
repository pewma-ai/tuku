---
name: "actualizar-modelo-usuario"
description: "Destilar APRENDIDO.md, LIBRO-DE-ESTILO.md y AHORA.md en MODELO-DE-USUARIO.md, compactar APRENDIDO.md y proponer reglas maduras en PIZARRA.md."
generated: { by: "agent:cuñado", at: 2026-12-27 }
x-tuku-authors: ["agent:cuñado"]
x-tuku-origin: "tuku"
---

# Actualizar modelo de usuario

Ejecutar cada quincena (días 1 y 15) o a pedido para mantener [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md) vigente y [`APRENDIDO.md`](../../../APRENDIDO.md) compacto.

## Criterios

- **Evidencia repetida:** incorporar un patrón solo con ≥2 registros concretos que coincidan; nunca inferir desde un hecho aislado ni sin evidencia. El primer modelo es la excepción: lo escribe la [`entrevista`](../../../asistente/skills/entrevista/SKILL.md) con lo que el usuario declaró y confirmó.
- **Versión única:** escribir [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md) en formato telegráfico (`**Clave:** regla; límite`), sin duplicar prosa ni mantener dos versiones en el mismo archivo.
- **Puente a reglas fijas:** proponer cambios a [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md) o [`AGENTS.md`](../../../../../AGENTS.md) vía [`PIZARRA.md`](../../../PIZARRA.md) (`🔭 → usuario`), complemento de [`ofrecer`](../ofrecer/SKILL.md); nunca editarlos por cuenta propia.

## Procedimiento

1. **Leer fuentes:** leer completos [`APRENDIDO.md`](../../../APRENDIDO.md), [`AHORA.md`](../../../../../AHORA.md), [`RESUMEN-AMBITOS.md`](../../../../../ambitos/RESUMEN-AMBITOS.md) y [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md) (usar `El autor` y `Capacidad y restricciones` ya cargados desde `tuku context`; no leer [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md) ni [`BITACORA.md`](../../../BITACORA.md)).
2. **Cruzar evidencia:** contrastar lo declarado en [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md) contra hechos reales de [`AHORA.md`](../../../../../AHORA.md), [`RESUMEN-AMBITOS.md`](../../../../../ambitos/RESUMEN-AMBITOS.md) (frentes activos, focos y acumulación de pendientes) y [`APRENDIDO.md`](../../../APRENDIDO.md); identificar patrones consolidados (≥2 registros) y deltas vigentes (prácticas, herramientas o prioridades que cambiaron respecto al libro).
3. **Reescribir modelo:** actualizar [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md) en una sola versión telegráfica (`**Clave:** regla; límite`), actualizar `updated` en el frontmatter y conservar voz, perfil operativo vigente y deltas vs [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md).
4. **Compactar aprendido:** en [`APRENDIDO.md`](../../../APRENDIDO.md), fusionar entradas repetidas en una sola regla, borrar lo ya absorbido en [`MODELO-DE-USUARIO.md`](../../../MODELO-DE-USUARIO.md), [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md) o [`AGENTS.md`](../../../../../AGENTS.md) y eliminar lo descartado u obsoleto; conservar solo inferencias recientes o en observación.
5. **Proponer reglas maduras:** si una regla recurrente amerita pasar a [`LIBRO-DE-ESTILO.md`](../../../../../LIBRO-DE-ESTILO.md) o [`AGENTS.md`](../../../../../AGENTS.md), dejar propuesta en [`PIZARRA.md`](../../../PIZARRA.md) como `🔭 → usuario` (ver [`ofrecer`](../ofrecer/SKILL.md)).
6. **Cerrar:** registrar el resumen con `tuku agents log --body "🔭 actualizar-modelo-usuario: <cambios en modelo/aprendido y propuestas>"` y borrar la fila correspondiente en [`TAREAS.md`](../../../TAREAS.md).
