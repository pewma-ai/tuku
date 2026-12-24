# OKF v0.3, el Open Knowledge Format

Referencia externa: lo que TUKU adopta se escribe en el [libro de estilo](../template/vanilla/LIBRO-DE-ESTILO.md). La [especificación](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md) es la fuente, sin releases ni tags: la versión sale de su encabezado. Antes de 1.0 una versión menor puede romper compatibilidad.

## Qué es

Un directorio de archivos Markdown con frontmatter YAML, un concepto por archivo, sin herramientas obligatorias. El único campo obligatorio es `type`. Los enlaces Markdown son las relaciones, e `index.md` y `log.md` son archivos reservados.

## Qué usa TUKU

| De OKF | En el vault |
| --- | --- |
| `type` | Cada concepto lo lleva; los `AGENTS.md` y `SKILL.md` quedan fuera del formato |
| Enlaces relativos al archivo | Los mismos; `tuku` recalcula las rutas al archivar |
| `index.md` con `okf_version` | Lo rehace `tuku regenerate` |
| `status: deprecated` y `superseded_by` | `tuku note archive` |
| `generated` | Las notas, con quién las escribió |
| Claves propias `x-` | `x-tuku-authors`, `x-tuku-focus`, `x-tuku-status` |

TUKU es más estricto en un punto: un enlace roto es válido en OKF y `tuku doctor` lo trata como defecto.

## Sin decidir

- **`verified`:** quién revisó lo que escribió un agente, por ejemplo un reporte. Un evento anterior a `generated.at` deja de contar.
- **`sources`:** de qué registros sale una nota o el resumen de un ámbito.
- **Claves sin prefijo:** `from`, `to` y `scope` pueden chocar con una versión futura de OKF, que solo respeta las `x-`.
