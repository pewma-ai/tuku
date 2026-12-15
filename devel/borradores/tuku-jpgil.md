---
type: "Draft"
title: "TUKU desde el uso, tuku-jpgil"
description: "tuku-jpgil como vault real en uso, el desarrollo desde su fricción y las sesiones de armonización."
status: "vigente"
progress: "60"   # % estimado: vault en uso desde el 2026-12-14 y casi todo mac-jpgil migrado; faltan bitácoras históricas, el asistente y los tutoriales nuevos
Created: "2026-12-13"
Updated: "2026-12-15"
origin: "conversación del 2026-12-13; uso real desde el 2026-12-14"
next: "migrar las bitácoras históricas de mac-jpgil y empezar el asistente en tuku-jpgil"
related: ["asistente.md", "reenfoque-grafo.md", "../roadmap.md"]
---

# TUKU desde el uso: tuku-jpgil

TUKU dejó de diseñarse por adelantado (2026-12-13) y se construye en retrospectiva, desde un vault real: [`../../../tuku-jpgil/`](../../../tuku-jpgil/index.md), en uso desde el 2026-12-14.

## El método

El método salió de un fork de Prezi: primero se terminó un deck para un caso real, y después Claude sacó las reglas mirando solo el ejemplo. TUKU se construye igual.

- **El autor opera su vault y TUKU cambia con la fricción.** `tuku` está instalado en modo editable desde este repo, así que el agente del vault (hoy Gemini «neon» en Antigravity, con subagentes `flash_lite` para lotes) corrige o amplía el CLI cuando el uso lo pide, con commit y push por feature en `devel`. Las reglas de ese trabajo están en la nota del vault [desarrollo-de-tuku-desde-el-uso-real-en-tuku-jpgil](../../../tuku-jpgil/notas/desarrollo-de-tuku-desde-el-uso-real-en-tuku-jpgil.md).
- **Sesiones de armonización desde este repo.** Lo que entra desde el vault no siempre respeta la forma de trabajar del repo (DEVEL, spec, borradores, `work_sessions`). Cada tanto una sesión desde `tuku` revisa los commits nuevos y lo que cambió en el vault, y deja el repo coherente: spec, DEVEL y borradores al día, pruebas de lo determinista, el template contra el vault real. La primera fue el 2026-12-15.
- **Los datos son reales**, los de mac-jpgil, que queda como fuente de solo lectura.
- **Dos casos en paralelo:** el del autor y el del primer cliente, para que el vault no quede ajustado a una sola persona.
- **Escribe el agente.** El autor dicta y conversa, y el agente escribe usando `tuku`. Escribir a mano sigue siendo posible, por la regla de los 20 años.
- **Lo masivo, primero en Python determinista.** La migración de mac-jpgil lo mostró: los lotes con un modelo barato saltan pasos y meten errores mecánicos; un script con mapa completo y compuerta de validación hace la parte estructural, y el modelo queda solo para lo que pide juicio. Las ingestas usan `--batch` y cierran con un único registro.

## El vault es solo un directorio

Un vault TUKU es un directorio en el computador del usuario, sin git: el de JPG irá a Google Drive para compartirlo. Quien quiera más seguridad monta por su cuenta una copia de un solo sentido (rsync) a un directorio versionado con commit periódico; eso no es parte de TUKU ni del template. Dentro de TUKU, lo único que protege el vault de un error del asistente son sus respaldos de `asistente/respaldos/` ([asistente.md](asistente.md#la-seguridad-del-cron)), todavía sin implementar.

## Estado de tuku-jpgil (2026-12-15)

- **Migrado de mac-jpgil:** 3 ámbitos raíz (`paranal`, `pewma-ai`, `personal`) con 48 subámbitos, 8 ámbitos archivados, 265 notas y 25 archivadas, 63 pendientes y 4 `CADENCIAS.md`. El detalle y las fases que faltan están en la nota del vault [estrategia-de-importacion-de-mac-jpgil-hacia-tuku-jpgil](../../../tuku-jpgil/notas/estrategia-de-importacion-de-mac-jpgil-hacia-tuku-jpgil.md).
- **Falta migrar:** los pendientes de 22 ámbitos, los pendientes sueltos de las raíces, los documentos de referencia y las bitácoras históricas (`actividad/` a `bitacoras/`).
- **El asistente no ha corrido:** `asistente/BITACORA.md` dice «nunca» y `TAREAS.md` está vacía.
- **El vault va detrás del template:** se instaló antes de las fases 3 a 5 del asistente, así que le faltan `asistente/APRENDIDO.md` y, en su `AGENTS.md`, las secciones «Un dictado del autor» y «Lo que te dejó el asistente para preguntar». `tuku doctor stylebook` revisa solo el libro de estilo.
- **Lo que trajo el uso al CLI** (2026-12-14 y 15): `todo update`, `--batch`, la columna `Autor`, el horizonte `más adelante`, `RESUMEN-AMBITOS.md` con estado y foco, los recuadros de hoy, atrasados y período en `AHORA.md`, `x-tuku-focus` y `x-tuku-status`, `scope archive` y `note archive`, `regenerate index` y la compactación de `tuku context`.

## Qué pasa con lo construido

| Pieza | Destino |
| --- | --- |
| [`spec/tuku.md`](../../spec/tuku.md) | Se mantiene al día con lo que el uso fija; las sesiones de armonización la ajustan |
| CLI (`src/tuku/`) | Determinista. Cambia según lo que pida el uso en tuku-jpgil |
| Unit tests | Para lo determinista: al menos una prueba por regla, ampliando las existentes antes que sumar nuevas |
| Epics (`../tuku-pre-jpg/devel/epics.md`) | Se dejan: su arquitectura quedó demasiado rígida. Los reemplaza el [roadmap](../roadmap.md) por hitos |
| Tutoriales ([`docs/tutorial/`](../../docs/tutorial/README.md), [`docs/tutorial-pyme/`](../../docs/tutorial-pyme/README.md)) | Tests de integración, caros. Se reescriben más adelante desde la experiencia real en tuku-jpgil, y se corren solo cuando el autor lo pide |

Lo que falta decidir está en la [lista única](README.md#decisiones-abiertas).
