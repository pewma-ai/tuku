---
type: "Index"
title: "Borradores"
description: "Índice de los diseños que todavía se piensan y de la lista única de decisiones abiertas."
status: "vigente"
Created: "2026-11-02"
Updated: "2026-12-24"
---

# borradores

Diseño que todavía se está pensando. Nada de aquí es norma: el uso real lo mueve, y cuando algo se estabiliza pasa al [libro de estilo](../../template/vanilla/LIBRO-DE-ESTILO.md) o a [`spec/tuku.md`](../../spec/tuku.md). Lo que dejó de ser spec está en [`../../../tuku-pre-jpg/devel/VAULT/spec-anterior/`](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/README.md).

Cada borrador lleva en su front matter el `status` (borrador, en evaluación, en implementación, vigente u obsoleto), el `progress` (% estimado), `Created` y `Updated`, y cuando aplica `origin`, `next`, `related` y `superseded_by`. Se actualizan al tocar el borrador.

| Documento | Qué explora |
| --- | --- |
| [cadencias.md](cadencias.md) | `CADENCIAS.md`: formato, la gramática de `Cuándo`, cómo se emiten y lo que mostró tuku-jpgil |
| [flujo-informacion.md](flujo-informacion.md) | Del dictado a los comandos, las entidades subordinadas y la ambigüedad |
| [buenas-practicas-python.md](buenas-practicas-python.md) | La intención de escribir las buenas prácticas del código Python, como el uso de `pydantic` |
| [codigo-en-el-vault.md](codigo-en-el-vault.md) | El código, los agentes, los docs y los tests en `tuku/` dentro del vault, con instalación y actualización por agente |
| [agentes.md](agentes.md) | El equipo de agentes: el asistente y cinco agentes con nombre, personalidad y skills, que reemplazan a `tuku assistant`; con el borrador de su [guía](agentes/GUIA.md) |
| [comunicacion-y-despacho-de-agentes.md](comunicacion-y-despacho-de-agentes.md) | Comunicación por archivos del vault, disparadores y despacho con `due`, `take` y `release` |
| [reenfoque-grafo.md](reenfoque-grafo.md) | El vault como grafo: nodos gratis, `AHORA.md` con vistas IA, ventanas coherentes con el ámbito |
| [tuku-jpgil.md](tuku-jpgil.md) | TUKU desde el uso: tuku-jpgil en uso, el desarrollo desde su fricción y las sesiones de armonización |

## Decisiones abiertas

Es la única lista de lo que el diseño no decide todavía.

- **El código dentro del vault** ([codigo-en-el-vault.md](codigo-en-el-vault.md)):
  - **`spec/`:** si se descarga, porque algunos tests leen `spec/tuku.md`.
  - **`tuku init`:** si sigue existiendo para crear otro vault en una máquina ya instalada.
  - **Respaldo al actualizar:** si el agente copia `tuku/` en `~/.tuku` antes de escribir.
  - **Archivos de la raíz:** cómo se actualizan `AGENTS.md`, `LIBRO-DE-ESTILO.md` y los `AGENTS.md` de `ambitos/` y `notas/`, que vienen de TUKU y el autor edita.
  - **Limpieza de `~/.tuku/`:** cuándo se borran los originales y los entornos que ningún vault usa.
  - **El repositorio de desarrollo:** si su árbol pasa a tener la misma forma que `tuku/`.
- **El equipo de agentes** ([agentes.md](agentes.md)):
  - **El nombre del agente del recuento:** contralor o cronista.
  - **La guía de agentes:** dónde vive y qué forma tiene para servir al asistente y al usuario.
  - **Las caritas:** fijas en TUKU o cambiables por vault.
  - **El reloj del asistente en el chat:** cada cuánto revisa la cola (unos 15 minutos) y cómo lo hace cada arnés.
  - **Qué es un hook:** dónde se configura, qué lo dispara y qué puede correr. Por ahora solo se señala el punto donde se engancha.
- **Por dónde se comunican el autor y las entidades subordinadas.** [flujo-informacion.md](flujo-informacion.md) dice qué devuelve cada entidad (alerta, reporte, propuesta) y que la respuesta del autor entra como una entrada más, pero no por dónde viaja nada:
  - **De la entidad al autor:** un archivo del vault, un mensaje en el canal de conversación, o ambos.
  - **Del autor a la entidad:** cómo responde a una propuesta («sí, abre la página de Carla») y cómo encarga algo («repórtame el avance del mes»), sin que cada rol invente su forma.
  - **Entre entidades:** si una puede pedirle algo a otra o todas hablan solo con el vault.
  - **Las preguntas de una ambigüedad:** quién las plantea y si va en la misma respuesta o más tarde.
- **Cómo se suman las magnitudes de la capacidad.** Dónde vive está decidido ([ambitos.md](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/ambitos.md)); falta qué queda de un día al restarle `casi todo el día` y `un rato`, y cómo se combinan dos costos el mismo día. Se decide con casos reales, cuando el uso en tuku-jpgil pida la capacidad.
- **Reenfoque como grafo** ([reenfoque-grafo.md](reenfoque-grafo.md)):
  - **Bitácoras semanales o anuales.** Hoy son semanales (`bitacora-20261019-20261025.md`); la idea nueva es `bitacoras/2026.md#11-16`. Con una ventana de 7 días móviles las semanas completas dejan de existir, lo que favorece archivos anuales o mensuales.
  - **Otros nodos que cambian de archivo** (registro destilado a nota, pendiente cerrado): seguir la misma regla que el día.
  - **Recorrer el grafo desde `tuku context`:** partir de un nodo (una nota, una persona, un ámbito) y devolver su vecindad, con las aristas de salida y de entrada y la línea que las lleva. Falta decidir la forma del pedido y si la inversa se calcula al leer (propuesta del agente) o se materializa como `## Menciones` en cada archivo.
  - **Las vistas redactadas por IA en `AHORA.md`** (Plan, Compromisos, Último mes): lo que entró fueron recuadros deterministas. Falta decidir si los párrafos siguen siendo la meta.
  - **Foco u objetivos:** `x-tuku-focus` cubre hoy lo que iba a ser `## Objetivos`. Falta decidir si la sección en prosa sigue en el diseño.
- **TUKU desde el uso** ([tuku-jpgil.md](tuku-jpgil.md)):
  - **Qué más pregunta la entrevista de instalación.** `tuku context` ya la entrega cuando el libro tiene capítulos con `#todo:` bajo el título (hoy solo `El autor`; las preguntas viven en el texto del capítulo, en el template); falta decidir qué otros capítulos del template la piden (por ejemplo `Valores`: períodos, `day_starts`) y si la entrevista crea ámbitos iniciales.
  - **Instalación en Mac, Windows y Linux:** la instalación de `tuku` se diseña en [codigo-en-el-vault.md](codigo-en-el-vault.md); falta cómo se configura el agente en cada sistema. Se suma al ítem de configuración del agente de [TODO.md](../../TODO.md).
