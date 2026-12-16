---
type: "Draft"
title: "Comunicación y despacho de agentes"
description: "El equipo de TUKU se comunica por archivos del vault y despacha tareas vencidas con claims deterministas, sin conversaciones ni cascadas entre agentes."
status: "borrador"
progress: "80"   # % estimado: comunicación, day, cadences y el despacho due/take/release operan; falta el despertador fuera de conversación y la recuperación de claims huérfanos
Created: "2026-12-16"
Updated: "2026-12-16"
origin: "mecanismo vigente en tuku-jpgil y diseño del despacho determinista iniciado el 2026-12-16"
next: "agregar recuperación de claims huérfanos y un despertador determinista fuera de conversación"
related: ["agentes.md", "cadencias.md", "../../src/tuku/agentic_core.py", "../../src/tuku/agentic.py", "../../src/tuku/cli/agentic.py", "../../../tuku-jpgil/AGENTS.md", "../../../tuku-jpgil/agents/CADENCIAS_AGENTES.md"]
---

# Comunicación y despacho de agentes

Este borrador precisa dos partes del equipo descrito en [agentes.md](agentes.md): cómo se comunican sus agentes y qué hace que una tarea llegue a ejecutarse. Las cadencias del usuario y su gramática general se describen en [cadencias.md](cadencias.md); aquí solo entran como disparadores.

Las fuentes operativas son el [`AGENTS.md` de tuku-jpgil](../../../tuku-jpgil/AGENTS.md), su [guía de agentes](../../../tuku-jpgil/agents/GUIA_DE_AGENTES.md), sus [cadencias de agentes](../../../tuku-jpgil/agents/CADENCIAS_AGENTES.md) y los archivos reales de [`agents/`](../../../tuku-jpgil/agents/index.md). La parte determinista vive en [`src/tuku/agentic_core.py`](../../src/tuku/agentic_core.py), con casos de uso en [`src/tuku/agentic.py`](../../src/tuku/agentic.py) y la superficie CLI en [`src/tuku/cli/agentic.py`](../../src/tuku/cli/agentic.py). `tuku agents due`, `take` y `release` ya están entregados y se describen como contrato operativo.

## Los agentes no se hablan: se escriben

Un agente no envía un mensaje directo a otro ni lanza una conversación entre roles. Deja trabajo, avisos o evidencia en el vault; otro agente los lee cuando empieza su turno. El ASISTENTE es el punto de contacto con el usuario y el único que despacha: corre `tuku agents due` en su propia sesión y lanza subagentes para los demás; ningún otro agente revisa la cola ni dispara trabajo.

| Archivo | Función y regla de escritura |
| --- | --- |
| [`agents/TAREAS.md`](../../../tuku-jpgil/agents/TAREAS.md) | La tabla de trabajo del equipo. Sus columnas son `Estado`, `Vence`, `Agente`, `Intentos` y `Detalle`; los estados son `abierta`, `en curso` y `bloqueada`. `Vence` usa `AAAA-MM-DD HH:MM`, con `06:00` por defecto. Encargar trabajo a otro agente significa agregar una fila a su nombre, no mencionarlo en una conversación. |
| [`agents/PIZARRA.md`](../../../tuku-jpgil/agents/PIZARRA.md) | Avisos y preguntas entre agentes o hacia el usuario, una línea por mensaje con fecha, carita de origen y destinatario. Sin destinatario, el aviso es para todos. El ASISTENTE transmite al usuario lo dirigido a él y borra la línea cuando se resuelve; cada agente borra lo propio que dejó de servir y lo dirigido a él que ya atendió, nunca lo ajeno. |
| [`agents/BITACORA.md`](../../../tuku-jpgil/agents/BITACORA.md) | La bitácora técnica compartida: una línea por corrida o acción, agrupada bajo `## AAAA-MM-DD`, con lo que corrió, falló o sorprendió. También contiene el cursor `**Último día procesado:**`. El tick conserva 30 días. |
| [`agents/<agente>/bitacora/`](../../../tuku-jpgil/agents/conserje/bitacora/) | El reporte detallado de cada tarea agéntica, en `AAAA-MM-DD-<slug>.md`: resultado, fuentes, procedimiento, errores y hallazgos. La bitácora compartida enlaza ese reporte. Una operación determinista de `tuku` o Python deja solo su línea en `BITACORA.md`. |
| [`agents/APRENDIDO.md`](../../../tuku-jpgil/agents/APRENDIDO.md) | Inferencias sobre el usuario, con `Estado` y `Evidencia`, no hechos inventados ni registros de actividad. El ESTRATEGA las resume y ofrece las que cambiarían el trato; al cerrar, cualquier agente puede anotar una sorpresa evidente y accionable. |

Una tarea de agentes y un pendiente del usuario son tipos distintos. **Un pendiente del usuario nunca es una tarea de agentes**: los primeros viven en `PENDIENTES.md` y se operan con `tuku todo`; el trabajo interno del equipo vive en `agents/TAREAS.md`.

Cerrar una tarea agéntica elimina su fila de `TAREAS.md` y conserva la evidencia en las bitácoras. No existe un estado `cerrada` en la tabla.

## Qué dispara trabajo

Hay cuatro disparadores o puntos de entrada diferentes. Sembrar una fila, mantener el día, emitir un pendiente y despachar una fila vencida no son la misma operación.

### 1. Las cadencias de agentes siembran filas

[`agents/CADENCIAS_AGENTES.md`](../../../tuku-jpgil/agents/CADENCIAS_AGENTES.md) declara el trabajo periódico. El CONSERJE lo revisa en su ronda y siembra filas en `TAREAS.md` cuando cada cadencia entra en ventana; el procedimiento queda en la skill enlazada por `Texto`.

| Agente | Skill | Cuándo |
| --- | --- | --- |
| CONSERJE | `ronda-del-dia` | Cada día, desde `day_starts`. |
| CONSERJE | `revisar-cadencias` | Cada día. |
| CONSERJE | `consolidar` | Cada día. |
| CONSERJE | `limpiar` | Cada viernes temprano. |
| ESTRATEGA | `plan` | Al entrar en turno y al entrar en descanso. |
| ESTRATEGA | `radar` | Cada jueves. |
| ESTRATEGA | `sugerir-cadencias` | Cada miércoles. |
| ESTRATEGA | `resumir-aprendido` | El día 1 de cada mes. |
| CONTRALOR | `reporte` | Al abrir cada período productivo, excluyendo vacaciones, descanso, fin de semana, feriados y otros períodos no productivos. |

La siembra de estas tareas es responsabilidad del CONSERJE. `tuku agents cadences` no interpreta `agents/CADENCIAS_AGENTES.md`: ese comando emite las cadencias del usuario, como se detalla abajo.

### 2. `tuku agents day` mantiene el día

El tick determinista usa `plan_day` en [`src/tuku/agentic_core.py`](../../src/tuku/agentic_core.py) y `day_in_vault` en [`src/tuku/agentic.py`](../../src/tuku/agentic.py). Desde `day_starts`:

1. Aplica la tarea de período vencida que corresponda y actualiza `period` en `AHORA.md`.
2. Normaliza las horas de `TAREAS.md`, poda `BITACORA.md` y las bitácoras por agente con más de 30 días, y poda avisos de `PIZARRA.md` con más de 14 días.
3. Actualiza `**Último día procesado:**` y solicita regenerar `AHORA.md` y `PENDIENTES.md`.
4. Ejecuta `diagnose_tasks` y reporta agentes inválidos, tareas vencidas o bloqueadas, intentos agotados y ausencia de un próximo período futuro.

El cursor vuelve idempotente la repetición del mismo día. Este tick mantiene estado y vistas; no llama a un modelo ni despierta subagentes.

### 3. `tuku agents cadences` emite pendientes del usuario

El comando registrado en [`src/tuku/cli/agentic.py`](../../src/tuku/cli/agentic.py) recorre los `CADENCIAS.md` de ámbitos vivos y abre los pendientes con fecha que caen dentro de `window_days`. Cada cadencia conserva su cursor `**Emitida hasta:**`, así una segunda emisión no duplica lo ya revisado. Si la ocurrencia anterior sigue abierta, la nueva espera y se deja constancia; decidir reemplazarla o acumularla requiere juicio.

Este comando alimenta `PENDIENTES.md`, no la cola de trabajo periódico de `CADENCIAS_AGENTES.md`, y tampoco despacha agentes.

### 4. `due`, `take` y `release` despachan en conversación

El nuevo despacho separa selección, claim y ejecución. Su núcleo se implementa en [`src/tuku/agentic_core.py`](../../src/tuku/agentic_core.py), sobre `parse_tasks` y `Task.due_at()`, y se expone mediante casos de uso en [`src/tuku/agentic.py`](../../src/tuku/agentic.py) y comandos en [`src/tuku/cli/agentic.py`](../../src/tuku/cli/agentic.py).

| Pieza | Contrato |
| --- | --- |
| `due_rows` y `tuku agents due` | Seleccionan solo filas `abierta` cuyo instante `Vence` ya llegó, comparando fecha **y hora** con `now`. Ignoran `en curso` y `bloqueada`, y presentan el resultado agrupado por la columna `Agente`. Una fecha sin hora se interpreta a las `06:00`. |
| `claim` y `tuku agents take <agente>` | Marcan atómicamente como `en curso` las filas abiertas y vencidas de ese agente antes de lanzar trabajo. `en curso` es el claim: significa «ya la tomé, alguien la está haciendo». |
| `release` y `tuku agents release <agente>` | Tras un fallo, devuelven las filas `en curso` de ese agente a `abierta`, estén vencidas o no. El despachador incrementa `Intentos` por la ejecución fallida y, al llegar a 3, marca la fila `bloqueada` para que espere al autor; la liberación por sí sola no cambia el contador. |

El ciclo de despacho, que el ASISTENTE ejecuta en su propia sesión al empezar su turno, es:

1. El ASISTENTE corre `tuku agents due` en su propia sesión; no delega esta verificación.
2. Por cada **otro** agente con filas vencidas, corre `tuku agents take <agente>` y lanza un subagente con el prompt `«AGENTE: Revisa tus tareas»`, por ejemplo `«ESTRATEGA: Revisa tus tareas»`.
3. Si el propio ASISTENTE tiene vencidas, despacha primero a los demás; después toma sus filas y atiende únicamente las que quedaron `en curso` a su nombre.
4. El subagente ejecuta sus filas `en curso`; al completar cada una, borra la fila y deja la corrida y el reporte en las bitácoras. Si falla, el despachador corre `tuku agents release <agente>`, suma 1 a `Intentos` y deja el aviso en `PIZARRA.md`; al tercer intento marca la fila `bloqueada`.

```mermaid
sequenceDiagram
    autonumber
    participant D as ASISTENTE
    participant C as tuku agents
    participant Q as agents/TAREAS.md
    participant S as Subagente
    participant P as agents/PIZARRA.md
    D->>C: tuku agents due
    C->>Q: parse_tasks y due_rows con now
    Q-->>C: filas abiertas vencidas por fecha y hora
    C-->>D: resultado agrupado por agente
    loop Cada agente con vencidas, primero los demás
        D->>C: tuku agents take AGENTE
        C->>Q: claim atómico, abierta a en curso
        alt AGENTE es otro agente
            D->>S: spawn «AGENTE: Revisa tus tareas»
            S->>Q: ejecuta solo sus filas en curso
            alt Ejecución correcta
                S->>Q: cierra y borra la fila
                S-->>D: resultado y bitácoras escritas
            else Fallo del subagente
                S--xD: fallo reportado
                D->>C: tuku agents release AGENTE
                C->>Q: en curso a abierta
                D->>Q: Intentos + 1
                D->>P: aviso del fallo
                opt Intentos llega a 3
                    D->>Q: abierta a bloqueada, espera al autor
                end
            end
        else AGENTE es el ASISTENTE
            D->>Q: atiende sus propias filas en curso, al final
        end
    end
```

El hueco histórico tiene tres partes. Al 2026-12-16, los trabajos declarados en `~/.hermes/cron/jobs.json` son `no_agent: true`, así ningún proceso programado despierta agentes de TUKU. En conversación, el despacho dependía de una regla de prompt del ASISTENTE para revisar «cada 15 minutos aprox» ([`agents/asistente/AGENTS.md`](../../../tuku-jpgil/agents/asistente/AGENTS.md)). Además, la versión anterior de `diagnose_tasks` miraba una tarea vencida por día, `due < today`, y no por instante.

`due`, `take` y `release` cierran la selección por hora, el claim y la recuperación dentro de una conversación. **No instalan por sí solos un despertador**: sin un proceso externo que invoque el arnés, la atención fuera de conversación sigue pendiente.

## Anti-tormenta y ciclo de vida

El claim evita el re-despacho: `due` solo ve `abierta`, por lo que una fila `en curso` no vuelve a aparecer en la siguiente revisión y una `bloqueada` tampoco se reintenta. El despachador reclama antes de lanzar; el subagente no trabaja sobre una fila meramente listada.

La cascada también está cortada por el modelo de ejecución: solo el ASISTENTE lanza subagentes y, en Hermes, un subagente no puede lanzar otros subagentes. Los agentes se coordinan por archivos, no por llamadas recursivas entre roles.

`release` permite reintentar una falla real, mientras `Intentos` acota ese ciclo. El tercer intento fallido deja la fila `bloqueada` para que intervenga el autor, en vez de mantener una tormenta de reintentos o una fila colgada indefinidamente.

```mermaid
stateDiagram-v2
    state "en curso" as en_curso
    state "Fila borrada; evidencia en bitácoras" as cerrada
    [*] --> abierta: fila nueva en TAREAS.md
    abierta --> en_curso: take, claim antes de trabajar
    en_curso --> cerrada: ejecución correcta y cierre
    cerrada --> [*]
    en_curso --> abierta: release; el despachador suma Intentos
    abierta --> bloqueada: el despachador marca el tercer intento
    bloqueada : espera al autor; due la ignora
```

## Comunicación con el usuario y entre roles

Las flechas de este diagrama son escrituras, lecturas o lanzamientos del mecanismo descrito. No hay una arista directa de CONSERJE a ESTRATEGA ni de ningún otro rol a un colega: el encargo viaja por `TAREAS.md` y el aviso por `PIZARRA.md`.

```mermaid
graph LR
    U[Usuario]
    A[ASISTENTE]
    O[CONSERJE, CONTRALOR, ESTRATEGA, ESCRIBA y CUÑADO]
    E[ESTRATEGA]
    S[Subagente del agente con vencidas]
    subgraph V[Vault]
        T[agents/TAREAS.md]
        P[agents/PIZARRA.md]
        B[agents/BITACORA.md]
        L[agents/agente/bitacora]
        R[agents/APRENDIDO.md]
    end
    U -->|dicta y responde| A
    A -->|transmite avisos y preguntas| U
    A -->|abre trabajo para otro rol| T
    O -->|abre trabajo para otro rol| T
    O -->|deja avisos y preguntas| P
    P -->|entrega lo dirigido al usuario| A
    A -->|borra el aviso resuelto| P
    A -->|anota corridas| B
    O -->|anota corridas| B
    O -->|deja reportes detallados| L
    E -->|inferencias con evidencia| R
    A -->|take y spawn| S
    S -->|lee, ejecuta y cierra solo sus filas en curso| T
    S -->|anota la corrida| B
    S -->|deja su reporte| L
    S -->|deja avisos si corresponde| P
```

## Recomendaciones de un experto en arquitecturas de agentes de IA

1. **Mantener un núcleo determinista y reservar el LLM para juicio.** `due_rows`, `claim`, `release`, `plan_day` y la emisión de calendario deben seguir siendo funciones predecibles con `now` inyectado y pruebas de bordes horarios; interpretar una skill, redactar un plan o decidir una cadencia ambigua sí pertenece al agente. Así un error de modelo no cambia dueños, relojes ni contadores.

2. **Hacer cumplir un único escritor por tarea.** La columna `Agente` asigna el dueño y `take` debe preceder siempre al trabajo; ni el orquestador ni otro subagente deben ejecutar una fila que no esté `en curso` para ese dueño. Para que el claim sea atómico también entre cron y chat, la lectura, comparación de estado y escritura de `TAREAS.md` necesitan un mismo candado de archivo, no solo una transformación pura en memoria.

3. **Agregar lease con vencimiento para recuperar claims huérfanos.** Hoy `en curso` oculta la fila a `due` y `release` depende de que alguien observe el fallo; si el subagente muere, el claim puede quedar eterno. Registrar `claimed_at` y `lease_until`, junto con un comando de recuperación que libere solo leases vencidos, permite reabrir la fila sin arriesgar dos ejecutores activos.

4. **Conservar reintentos acotados y escalar al humano con contexto.** Los 3 intentos y `bloqueada` son el límite correcto para TUKU; al bloquear, `PIZARRA.md` y `BITACORA.md` deben conservar el motivo del último fallo y enlazar el reporte correspondiente. Conviene espaciar los reintentos para no consumir los tres en tres turnos consecutivos ante una causa persistente.

5. **Separar el scheduler determinista del agente LLM.** Un único proceso externo debe correr `tuku agents due` y despertar el arnés solo cuando haya filas elegibles; la frecuencia no puede depender de que el ASISTENTE recuerde revisar «cada 15 minutos». El scheduler decide cuándo despertar, `tuku` decide qué está vencido y el LLM solo ejecuta el trabajo reclamado.

6. **Preservar la prohibición de cascadas como regla de diseño.** Que Hermes impida subagentes de subagentes es una garantía útil, pero no debería ser la única defensa. Mantener el ciclo `due`, `take`, spawn y `release` exclusivamente en el orquestador evita tormentas incluso si otro arnés sí permite delegación recursiva.

7. **Tratar la observabilidad como prerrequisito del despacho autónomo.** Antes de activar un scheduler fuera de conversación, `take`, `release`, el resultado del spawn y el cierre deben dejar líneas correlacionables en `BITACORA.md`, con enlace al reporte de `agents/<agente>/bitacora/`. Sin ese rastro no se puede distinguir una fila nunca tomada, una ejecución muerta ni un cierre olvidado.

8. **Extender la idempotencia del tick a todo el ciclo de despacho.** El cursor de `day` y `Emitida hasta` de las cadencias ya evitan duplicar trabajo al repetir comandos; deben conservarse con pruebas de segunda corrida sin cambios. De igual forma, un `take` o `release` repetido sin filas elegibles debe ser un no-op y nunca incrementar `Intentos` dos veces por el mismo fallo.
