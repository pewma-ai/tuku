# Glosario

Los términos de Tuku, con una línea para cada uno. El formato de cada cosa está en el [libro de estilo](https://tuku.pewma.ai/vault/libro-de-estilo/) y el porqué en los [principios](principios.md).

## Lo básico

| Término | Qué es |
|---|---|
| **Vault** | La carpeta completa del autor: lo escrito, las reglas y el código. |
| **Tuku** | Lo que mantiene el vault: reglas, comandos y agentes. |
| **MaC** | *Management as Code*, la metodología de PEWMA.AI. |
| **Estado cero** | El vault recién instalado, con un solo registro: «Instalé Tuku». |
| **Primitiva** | Bitácora, pendiente, nota, ámbito o cadencia. |

## Los archivos

| Archivo o carpeta | Qué guarda |
|---|---|
| `AHORA.md` | Lo reciente: arriba los pendientes próximos, debajo los días, del más nuevo al más viejo. |
| `reportes/bitacoras/` | El histórico, un archivo por año. Lo escribe solo `tuku`. |
| `PENDIENTES.md` | Los compromisos abiertos. |
| `ambitos/` | Los ámbitos del autor; `ARCHIVADOS/` guarda los cerrados. |
| `notas/` | Ideas y datos que valen más allá de un día. |
| `reportes/` | Los reportes, cada tipo en su carpeta: `bitacoras/`, `periodos/`. |
| `tuku/` | Los agentes (`agents/`), el código (`src/`), los docs y los tests. |
| `LIBRO-DE-ESTILO.md` | Quién es el autor, cómo se ve cada cosa y los `Valores`. |
| `AGENTS.md` | Reglas de una carpeta y de lo que cuelga de ella. |
| `CADENCIAS.md` | Las cadencias de un ámbito. |
| `RESUMEN-AMBITOS.md` | Derivado: estado, foco y pendientes de cada ámbito. |
| `index.md`, `log.md` | El índice OKF y el registro de la instalación. |

**MAYÚSCULAS es de Tuku, minúsculas es del autor.**

## Lo que se escribe

| Término | Qué es |
|---|---|
| **Registro** | Una línea de bitácora: ámbito, hora si la tiene y cuerpo. |
| **Hecho** | La unidad del registro; una frase puede traer varios. |
| **Hora vaga** | `madrugada`, `mañana`, `mediodía`, `tarde` o `noche`. |
| **Lote** | Los registros de un día escritos de una vez, con `tuku entry create --table`. |
| **Clasificación** | `**Señal:**` o `**Decisión:**` al inicio del cuerpo. Ningún comando actúa sobre ellas. |
| **Señal** | Un hecho que importa más allá de hoy y pide una acción. |
| **Propuesta** | Lo que el sistema sugiere y espera el sí del autor. |
| **Keywords** | Las palabras que delatan un ámbito sin nombrarlo. |

## Pendientes y tiempo

| Término | Qué es |
|---|---|
| **Pendiente** | Un compromiso abierto, en infinitivo. Al cerrarlo se tacha y dice cómo terminó. |
| **Horizonte** | El escalón de un pendiente: `esta semana`, `próxima semana`, `fin de mes`, `más adelante` o `con fecha`. |
| **Atrasado** | Un pendiente cuya fecha u horizonte ya pasó. |
| **Cadencia** | Una regla que emite un pendiente cada cierto tiempo. |
| **Ventana** | Lo que muestra `AHORA.md`: `archive_weeks` semanas hacia atrás y `window_days` días de pendientes hacia adelante. |
| **Período** | El tipo de tiempo que vive el autor (`semana laboral`, `vacaciones`). |
| **Tarea de período** | La fila de `TAREAS.md` que cambia el período el día que empieza. |
| **Plan y reporte** | Lo que se quiere hacer en un período y lo que pasó, en un mismo archivo de `reportes/periodos/`. |
| **Capacidad y restricciones** | El capítulo del libro con lo que el autor puede hacer y lo que lo limita. |
| **Callout** | El recuadro `> [!todo]` con pendientes. |
| **Transclusión** | `![[archivo#^ancla]]`: muestra un texto sin copiarlo. Es el único wikilink que escribe Tuku. |

## El árbol de ámbitos

| Término | Qué es |
|---|---|
| **Ámbito** | Una parte de la vida o del trabajo del autor que se sigue por separado, como un cliente, un proyecto o la casa: una carpeta con su página. |
| **Categoría** | Una carpeta sin página, que solo agrupa. |
| **Actividad** | Un `.md` en minúsculas dentro de un ámbito, al que un registro puede apuntar. |
| **Regla más cercana** | Entre dos reglas gana la de la carpeta más profunda. |
| **Archivar** | Cerrar una rama, resolviendo pendientes, cadencias y enlaces. |

## Quién ejecuta

| Término | Qué es |
|---|---|
| **`tuku`** | El comando, la capa determinista. Es dueño de la forma, nunca del juicio. |
| **Lanzador** | El `tuku` del PATH: ejecuta el código del vault en que se está. |
| **Original** | La copia intacta de la versión instalada, en `~/.tuku/originales/`. |
| **Canal** | De dónde se descarga Tuku. La versión publicada es la rama `main`, de la que bajan el instalador y `tuku update`; `unstable` es la rama `devel`, con lo que está en desarrollo. |
| **Equivalente manual** | Cómo hacer con un editor lo que hace un comando. Lo dice su ayuda. |
| **Asistente** | El agente que conversa con el autor y lanza al resto: conserje, reportero, estratega, escribiente y cuñado. |
| **Ronda** | El día del conserje: `tuku agents day`, cadencias y tareas. |
| **Tareas, pizarra, bitácora** | El trabajo del equipo, sus avisos y lo que hizo, en `tuku/agents/`. No son los pendientes del autor. |
| **Aprendido** | Lo que los agentes infieren del autor, con su evidencia, en `APRENDIDO.md`. |
| **Doctor** | `tuku doctor`: revisa el vault, señala y no escribe. |
| **Entrevista** | La primera conversación con tu agente: tres preguntas para conocerte. Cualquiera puede quedar para después. |
| **Conjunto canónico** | Lo que nunca se regenera: `AHORA.md`, `PENDIENTES.md`, `ambitos/` y `notas/`. |
| **Derivado** | Lo que se puede borrar y regenerar sin perder nada. |
| **Idempotencia** | Correr una operación dos veces da el mismo resultado. |
