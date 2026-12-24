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
| [agentes.md](agentes.md) | Lo que falta del equipo de agentes: despacho autónomo, seguridad y cuidado de sus archivos |
| [reenfoque-grafo.md](reenfoque-grafo.md) | El vault como grafo: nodos gratis, `AHORA.md` con vistas IA, ventanas coherentes con el ámbito |
| [deuda-cli.md](deuda-cli.md) | Ayuda, docstrings y libro que no calzan con el código, y lo prometido sin implementar |

## Decisiones abiertas

Es la única lista de lo que el diseño no decide todavía.

- **Quién abre las cadencias de evento** ([deuda-cli.md](deuda-cli.md#por-implementar)): `tuku agents day` o el agente.
- **El código dentro del vault:**
  - **Limpieza de `~/.tuku/`:** cuándo se borran los originales y los entornos que ningún vault usa.
- **El equipo de agentes** ([agentes.md](agentes.md)):
  - **Las caritas:** fijas en TUKU o cambiables por vault.
  - **El reloj del asistente en el chat:** cada cuánto revisa la cola (unos 15 minutos) y cómo lo hace cada arnés.
  - **Qué es un hook:** dónde se configura, qué lo dispara y qué puede correr.
  - **La línea por ámbito del reporte:** si llega a la página de cada ámbito.
- **Cómo se suman las magnitudes de la capacidad.** Dónde vive está decidido ([ambitos.md](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/ambitos.md)); falta qué queda de un día al restarle `casi todo el día` y `un rato`, y cómo se combinan dos costos el mismo día. Se decide con casos reales, cuando el uso en tuku-jpgil pida la capacidad.
- **Reenfoque como grafo** ([reenfoque-grafo.md](reenfoque-grafo.md)):
  - **Bitácoras semanales o anuales.** Hoy son semanales (`bitacora-20261019-20261025.md`); la idea nueva es `bitacoras/2026.md#11-16`. Con una ventana de 7 días móviles las semanas completas dejan de existir, lo que favorece archivos anuales o mensuales.
  - **Otros nodos que cambian de archivo** (registro destilado a nota, pendiente cerrado): seguir la misma regla que el día.
  - **Recorrer el grafo desde `tuku context`:** partir de un nodo (una nota, una persona, un ámbito) y devolver su vecindad, con las aristas de salida y de entrada y la línea que las lleva. Falta decidir la forma del pedido y si la inversa se calcula al leer (propuesta del agente) o se materializa como `## Menciones` en cada archivo.
  - **Las vistas redactadas por IA en `AHORA.md`** (Plan, Compromisos, Último mes): lo que entró fueron recuadros deterministas. Falta decidir si los párrafos siguen siendo la meta.
  - **Foco u objetivos:** `x-tuku-focus` cubre hoy lo que iba a ser `## Objetivos`. Falta decidir si la sección en prosa sigue en el diseño.
- **Instalación:**
  - **Qué más pregunta la entrevista.** `tuku context` ya la entrega cuando el libro tiene capítulos con `#todo:` bajo el título (hoy solo `El autor`); falta decidir qué otros capítulos del template la piden (por ejemplo `Valores`: períodos, `day_starts`) y si crea ámbitos iniciales.
  - **El agente en cada sistema:** cómo se configura en Mac, Windows y Linux ([TODO.md](../../TODO.md#instalación-y-entorno)).
