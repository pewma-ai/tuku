# Evaluación de Hypothesis

**Decisión del autor (2026-12-29): no se adopta.** Suma 333 líneas de tests, y el criterio era reducirlas. Se conservan las cuatro correcciones, con tests de ejemplo. El piloto queda en la rama local `tuku-hypothesis`, y sus commits citados aquí son de esa rama.

En un control aparte, con 9 errores elegidos por otra sesión, los tests de antes y los de Hypothesis detectaron los mismos 7. Los dos que nadie detectaba tienen ahora su test de ejemplo: el mismo detalle en dos ámbitos, y lo fechado antes que lo sin fecha.

## Antes y después

Antes es `418a649`; después es `d8ad5cd`, con el piloto y sin las mejoras.

| | Antes | Después |
| --- | --- | --- |
| Pruebas sin modelo | 462 | 482 (460 de ejemplos y 22 propiedades) |
| Líneas de `tests/unitarios` y `conftest.py` | 9204 | 9537 (+442 de propiedades, −115 de ejemplos) |
| Tiempo de la suite | 8,9 a 11,3 s | 9,6 a 12,4 s; medido a la par, las propiedades suman menos de 1 s |
| Cobertura `todo_core`, `link` | 97 %, 94 % | 97 %, 96 % |
| Cobertura `archivo`, `scope_tree` | 92 %, 95 % | 92 %, 95 % |

El perfil normal es reproducible (50 ejemplos fijos). El exhaustivo (`--hypothesis-profile=exhaustivo`, 3000 al azar, unos 64 s) no encontró nada más.

## Errores introducidos a mano (22)

| Módulo | Errores | Tests de antes | Propiedades |
| --- | --- | --- | --- |
| `todo_core` | 11 | 6 | 10 |
| `link` | 6 | 5 | 6 |
| `archivo` | 3 | 2 | 3 |
| `scope_tree` | 2 | 1 | 2 |
| **Total** | 22 | **14** | **21** |

La primera versión de las propiedades, escrita antes de ver los errores, detectó **14**, igual que los ejemplos y con otros fallos. Las 7 restantes salieron de completar aserciones y generadores después de ver qué escapaba. Nadie detecta el que cambia el orden entre dos pendientes empatados, que la documentación deja sin definir.

## Fallos corregidos

| Importancia | Fallo | Cómo apareció | Commit |
| --- | --- | --- | --- |
| Grande | Un ámbito o nota con paréntesis deja enlaces rotos y `todo open` duplica la fila | Revisión del código | `bd0274a` |
| Media | Un cuerpo con U+2028 parte la fila y oculta las siguientes | Revisión del código | `9bac204` |
| Media | `rebasar` reescribe enlaces dentro de código | **Propiedad** | `2ea4206` |
| Media | Una fila mal escrita oculta las siguientes y `doctor` no la nombra | Revisión del código | `6b7a24a` |

## Pendientes pequeños

Siguen en Tuku. La última columna dice si el piloto lo reproduce con un test.

| Fallo | Corrección propuesta | Reproducido |
| --- | --- | --- |
| `\|` en el cuerpo rompe la fila | Rechazarlo al escribir | Sí |
| `~~texto~~` dentro de un pendiente corta el cierre | Admitir pares `~~` completos en el texto | Sí |
| `cerrar`, `reemplazar_cuerpo` y `cambiar_ambito` buscan en todo el archivo | Limitar a la tabla | Sí, en `cerrar` |
| `abrir` convierte U+2028 ajeno a la tabla en salto de línea | Partir solo por `\n` | Sí |
| Un ámbito llamado `a\|b` pierde sus filas | Rechazar `\|` en `scope create` | No |
| `fix link` no convierte `[[nota\|alias]]` dentro de una tabla | Tratar `\|` como separador del alias | No |
| `rebasar` no recalcula imágenes `![x](ruta)` | Incluirlas | No |

## Límites de la prueba

- Los errores los eligió quien escribió las propiedades; una mutación automática daría una medida más neutral.
- Con ejemplos reproducibles, una propiedad solo prueba lo que su generador produce: los paréntesis pasaron inadvertidos hasta agregarlos.
- La mayoría de los fallos salió de leer el código; Hypothesis sirvió para fijarlos.
- Quedan fuera las funciones con disco, el CLI y los agentes.
