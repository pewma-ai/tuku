# borradores

Diseño que todavía se está pensando. Nada de aquí es norma: el uso real lo mueve, y cuando algo se estabiliza pasa al [libro de estilo](../../template/vanilla/LIBRO-DE-ESTILO.md) o a [`spec/tuku.md`](../../spec/tuku.md). Lo que dejó de ser spec está en [`../../../tuku-pre-jpg/devel/VAULT/spec-anterior/`](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/README.md).

| Documento | Qué explora |
| --- | --- |
| [cadencias.md](cadencias.md) | `CADENCIAS.md`: su ciclo de vida, qué emite una cadencia y su trigger |
| [flujo-informacion.md](flujo-informacion.md) | Del dictado a los comandos, las entidades subordinadas y la ambigüedad |
| [reenfoque-grafo.md](reenfoque-grafo.md) | El vault como grafo: nodos gratis, `AHORA.md` con vistas IA, ventanas coherentes con el ámbito |
| [tuku-jpgil.md](tuku-jpgil.md) | TUKU desde el uso: tuku-jpgil como ejemplo vivo, spec retrospectiva, tutoriales como tests de integración |

## Decisiones abiertas

Es la única lista de lo que el diseño no decide todavía.

- **Cadencias por evento y no por fecha.** La cadencia de cierre dice `Cuándo: viernes, semanal`, pero lo que la gatilla es que la semana termine, y el viernes no significa nada si el ritmo del autor pasa a ser quincenal. Propuesta: `Cuándo` acepta dos gramáticas, distinguidas por la primera palabra (`al ` es evento, lo demás calendario); los eventos son un vocabulario cerrado en `reglas/eventos.md` que `tuku doctor` verifica, porque cada uno es código que mira el vault; y un evento de varios días emite una sola vez reusando la idempotencia del pendiente. Lo decide el epic 006.
- **Por dónde se comunican el autor y las entidades subordinadas.** [flujo-informacion.md](flujo-informacion.md) dice qué devuelve cada entidad (alerta, reporte, propuesta) y que la respuesta del autor entra como una entrada más, pero no por dónde viaja nada:
  - **De la entidad al autor:** un archivo del vault, un mensaje en el canal de conversación, o ambos.
  - **Del autor a la entidad:** cómo responde a una propuesta («sí, abre la página de Carla») y cómo encarga algo («repórtame el avance del mes»), sin que cada rol invente su forma.
  - **Entre entidades:** si una puede pedirle algo a otra o todas hablan solo con el vault.
  - **Las preguntas de una ambigüedad:** quién las plantea y si va en la misma respuesta o más tarde.
- **Archivar una nota.** `tuku note archive TÍTULO` solo avisa que no está implementado, y [notas.md](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/notas.md) no dice adónde va la nota ni qué pasa con sus links. Propuesta: `status: deprecated` de OKF ([`../devel/okf-v2.md`](../okf-v2.md)) en el frontmatter; la nota queda en `notas/`, ningún link se rompe y `tuku context` deja de ofrecerla. Lo decide el epic 006.
- **Cómo se suman las magnitudes de la capacidad.** Dónde vive está decidido ([ambitos.md](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/ambitos.md)); falta qué queda de un día al restarle `casi todo el día` y `un rato`, y cómo se combinan dos costos el mismo día. Lo decide el epic 006 con casos reales.
- **Reenfoque como grafo** ([reenfoque-grafo.md](reenfoque-grafo.md)):
  - **Bitácoras semanales o anuales.** Hoy son semanales (`bitacora-20261019-20261025.md`); la idea nueva es `bitacoras/2026.md#11-16`. Con una ventana de 7 días móviles las semanas completas dejan de existir, lo que favorece archivos anuales o mensuales.
  - **El Foco.** Hoy lo escribe solo el autor; con Plan y Compromisos generados por IA, decidir si desaparece o queda como el único párrafo del autor arriba.
  - **Qué dispara la rotación** si el autor escribe directo en el editor: cualquier comando `tuku`, un hook de commit o un proceso periódico.
  - **Otros nodos que cambian de archivo** (registro destilado a nota, pendiente cerrado): seguir la misma regla que el día.
  - **Cómo escribir los objetivos** más allá de la prosa libre.
- **TUKU desde el uso** ([tuku-jpgil.md](tuku-jpgil.md)):
  - **Instalación en Mac, Windows y Linux:** cómo se instala `tuku` y cómo se configura el agente en cada sistema. Se suma al ítem de configuración del agente de [TODO.md](../../TODO.md).
  - **Cómo vuelve una regla de tuku-jpgil a este repo:** un registro en tuku-jpgil de las reglas que dicta el autor, para incorporarlas al template, al CLI y a la spec inferida.
