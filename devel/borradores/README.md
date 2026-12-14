# borradores

Diseño que todavía se está pensando. Nada de aquí es norma: el uso real lo mueve, y cuando algo se estabiliza pasa al [libro de estilo](../../template/vanilla/LIBRO-DE-ESTILO.md) o a [`spec/tuku.md`](../../spec/tuku.md). Lo que dejó de ser spec está en [`../../../tuku-pre-jpg/devel/VAULT/spec-anterior/`](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/README.md).

| Documento | Qué explora |
| --- | --- |
| [cadencias.md](cadencias.md) | `CADENCIAS.md`: su ciclo de vida, qué emite una cadencia y su trigger |
| [flujo-informacion.md](flujo-informacion.md) | Del dictado a los comandos, las entidades subordinadas y la ambigüedad |
| [asistente.md](asistente.md) | El hito 2 desde mac-jpgil: tick diario, cadencias de TUKU y del usuario, el período en curso, la bitácora interna de TUKU y el reporte del período |
| [reenfoque-grafo.md](reenfoque-grafo.md) | El vault como grafo: nodos gratis, `AHORA.md` con vistas IA, ventanas coherentes con el ámbito |
| [tuku-jpgil.md](tuku-jpgil.md) | TUKU desde el uso: tuku-jpgil como ejemplo vivo, spec retrospectiva, tutoriales como tests de integración |

## Decisiones abiertas

Es la única lista de lo que el diseño no decide todavía.

- **El asistente** ([asistente.md](asistente.md)):
  - **Dónde vive el período en curso.** El autor decidió que lo dice el frontmatter de `AHORA.md` y que el libro controla el vocabulario; después, que cambiarlo es un cambio del libro (`tuku assistant stylebook`). Falta decidir si el período en curso pasa al libro o sigue en `AHORA.md` con un comando propio (`tuku assistant period set`).
  - **Qué es mantención.** Toda mantención pasa por `tuku assistant`. Falta trazar el borde con los comandos que hoy nombra el `AGENTS.md` del vault: `tuku doctor`, `tuku regenerate` y `tuku scope …` parecen mantención; `entry`, `todo` y `note`, uso.
  - **Qué es un hook:** dónde se configura (`asistente/`), qué lo dispara (antes o después de un comando) y qué puede correr.
  - **Por qué se quitó el ciclo del frontmatter de `AHORA.md`** (`archive.without_cycle` borra `cycle`, `from` y `to`), antes de reponer `period`.
- **Por dónde se comunican el autor y las entidades subordinadas.** [flujo-informacion.md](flujo-informacion.md) dice qué devuelve cada entidad (alerta, reporte, propuesta) y que la respuesta del autor entra como una entrada más, pero no por dónde viaja nada:
  - **De la entidad al autor:** un archivo del vault, un mensaje en el canal de conversación, o ambos.
  - **Del autor a la entidad:** cómo responde a una propuesta («sí, abre la página de Carla») y cómo encarga algo («repórtame el avance del mes»), sin que cada rol invente su forma.
  - **Entre entidades:** si una puede pedirle algo a otra o todas hablan solo con el vault.
  - **Las preguntas de una ambigüedad:** quién las plantea y si va en la misma respuesta o más tarde.
- **Archivar una nota.** `tuku note archive TÍTULO` solo avisa que no está implementado, y [notas.md](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/notas.md) no dice adónde va la nota ni qué pasa con sus links. Propuesta: `status: deprecated` de OKF ([`okf-v03.md`](../okf-v03.md)) en el frontmatter; la nota queda en `notas/`, ningún link se rompe y `tuku context` deja de ofrecerla. Se decide cuando el uso lo pida.
- **Cómo se suman las magnitudes de la capacidad.** Dónde vive está decidido ([ambitos.md](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/ambitos.md)); falta qué queda de un día al restarle `casi todo el día` y `un rato`, y cómo se combinan dos costos el mismo día. Se decide con casos reales, cuando el uso en tuku-jpgil pida la capacidad.
- **Reenfoque como grafo** ([reenfoque-grafo.md](reenfoque-grafo.md)):
  - **Bitácoras semanales o anuales.** Hoy son semanales (`bitacora-20261019-20261025.md`); la idea nueva es `bitacoras/2026.md#11-16`. Con una ventana de 7 días móviles las semanas completas dejan de existir, lo que favorece archivos anuales o mensuales.
  - **Otros nodos que cambian de archivo** (registro destilado a nota, pendiente cerrado): seguir la misma regla que el día.
  - **Cómo escribir los objetivos** más allá de la prosa libre.
- **TUKU desde el uso** ([tuku-jpgil.md](tuku-jpgil.md)):
  - **Instalación en Mac, Windows y Linux:** cómo se instala `tuku` y cómo se configura el agente en cada sistema. Se suma al ítem de configuración del agente de [TODO.md](../../TODO.md).
  - **Cómo vuelve una regla de tuku-jpgil a este repo:** un registro en tuku-jpgil de las reglas que dicta el autor, para incorporarlas al template, al CLI y a la spec inferida.
