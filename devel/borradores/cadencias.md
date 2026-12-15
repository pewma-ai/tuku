---
type: "Draft"
title: "Cadencias"
description: "CADENCIAS.md: formato, la gramática de Cuándo, cómo se emiten y lo que mostró tuku-jpgil."
status: "en implementación"
progress: "75"   # % estimado: calendario y eventos hechos y en uso en tuku-jpgil; faltan las ventanas acotadas a meses, emitir otra cosa que pendientes y el asistente corriendo en el vault real
Created: "2026-08-23"
Updated: "2026-12-15"
origin: "conversación sobre mac-jpgil/estrategia/Cadencias.md"
superseded_by: "asistente.md"   # manda donde se contradigan
related: ["asistente.md", "../../src/tuku/cadence.py"]
---

# spec · cadencias

> Una cadencia es una regla que emite algo con regularidad. Se justifica por el principio 7 de [`../../docs/principios.md`](../../docs/principios.md): vive donde aplica, no en un archivo central.

> Describe lo que hay hoy en [`src/tuku/cadence.py`](../../src/tuku/cadence.py) y en los `CADENCIAS.md` de tuku-jpgil. El diseño del tick que las emite está en [asistente.md](asistente.md); donde se contradigan, manda asistente.md.

Vive **donde aplica**: en el ámbito o subdirectorio al que pertenece. Una cadencia de conversaciones individuales vive en `jefatura`; una de pagos mensuales vive en `personal`.

**Se acumulan en cascada**, no prevalece la más cercana (ver [`../../../tuku-pre-jpg/devel/VAULT/spec-anterior/ambitos.md`](../../../tuku-pre-jpg/devel/VAULT/spec-anterior/ambitos.md)). Una cadencia no es una regla que afine a la de arriba: es algo que ocurre. Que `trabajo/turnos/` tenga la suya no cancela la que `trabajo/` declaró, igual que un costo fijo no cancela otro. Estar más adentro acota a quién le toca, no a qué se hereda.

Poner el alcance en la carpeta evita declararlo dentro de cada cadencia. El árbol ya lo dice.

**Verlas todas juntas es un comando, no un archivo.** Cada ámbito nuevo trae sus cadencias, así que una lista materializada envejece apenas se crea el siguiente. Un comando de solo lectura recorre los `CADENCIAS.md` del árbol, las combina en cascada y devuelve todas en un solo texto, cada una con el `CADENCIAS.md` de donde viene, para saber dónde editar su `Historia`. Es `tuku context cadence`, un tema más de `context` que solo entra si se pide ([tuku.md](../../spec/tuku.md)): cada cadencia sale con su `CADENCIAS.md` y su alcance, que es la carpeta del archivo. El libro de estilo dice el mecanismo y nombra el comando: no lista ni transcluye las cadencias del autor.

Un comando recorre el árbol y colecta las cadencias vigentes del autor en una vista única. Esa vista es **derivada**: la fuente son los archivos por ámbito.

## Formato de `CADENCIAS.md`

Uno por carpeta de ámbito, con solo las cadencias de esa carpeta, y uno en `asistente/` para las de TUKU. Cada cadencia es un capítulo numerado. Así se ve en tuku-jpgil:

```markdown
---
type: Cadences
scope: personal
description: "Lo que vuelve en personal."
---

## 2. Pasajes de bus (Turbus)

**Cuándo:** al entrar en descanso, el jueves del período
**Emite:** pendiente con fecha
**Texto:** comprar pasajes Turbus al aeropuerto

### Procedimiento
Comprar en Turbus.cl el jueves de la semana de descanso, no el mismo día del viaje.

### Historia
- 2026-08-09: compré el pasaje 3 minutos antes de la salida del bus y casi lo pierdo.
```

| Campo | Para quién | Qué hace |
| --- | --- | --- |
| `Cuándo` | máquina | La condición que dispara, con la gramática de abajo |
| `Emite` | máquina | Qué produce; hoy solo `pendiente con fecha` |
| `Texto` | máquina | El cuerpo literal del pendiente, sin redactar nada |
| `Emitida hasta` | máquina | El cursor: el último día revisado. Lo escribe solo el asistente |
| `Procedimiento` | persona | Cómo se ve el resultado cuando está hecho, no los pasos |
| `Historia` | persona | Reglas aprendidas, fechadas. Por qué la cadencia es así |

`Texto` es literal a propósito: emitir no necesita LLM, igual que abrir un pendiente. `Procedimiento` describe el estado final y deja que quien lee infiera el camino: un procedimiento escrito paso a paso envejece con cada cambio de herramienta. `Historia` evita que una cadencia se simplifique por parecer arbitraria.

Cuando el usuario acepta una cadencia, el agente del vault agrega su capítulo con solo lo que el usuario dijo (`Cuándo`, `Emite`, `Texto`) y no abre sus pendientes: los abre el asistente al acercarse el día.

## Cuándo

Las formas que entiende `tuku` ([cadence.py](../../src/tuku/cadence.py)):

| Forma | Ejemplo |
| --- | --- |
| `el día D de cada mes` | `el día 10 de cada mes` |
| `el día D de cada mes, de M a M` | `el día 5 de cada mes, de marzo a diciembre` |
| `el día D de M, M y M` | `el día 10 de abril, junio y noviembre` |
| `cada DÍA` | `cada martes` |
| `del día D al día D de cada mes` | `del día 31 al día 4 de cada mes` |
| `al entrar en PERÍODO` | `al entrar en vacaciones` |
| `al entrar en PERÍODO, el DÍA del período` | `al entrar en descanso, el jueves del período` |

Las cinco primeras son de calendario; las dos últimas, de evento, se disparan al cambiar el `period` de `AHORA.md`. Un día que el mes no tiene cae en el último del mes, y un rango que cruza el borde de mes («del 31 al 4») se resuelve en el mes que corresponde. Varias cadencias el mismo día es normal. Lo que no se entiende se avisa al emitir y no se adivina.

## Cómo se emiten

- **El tick emite, el agente decide.** `tuku assistant day` corre `tuku assistant cadence emit`, que abre como `tuku todo open --due` cada ocurrencia de calendario entre hoy y `window_days` días más, y mueve `Emitida hasta`. Correrlo otra vez no abre nada.
- **Nada hacia atrás.** Una cadencia sin cursor parte hoy. Si TUKU durmió, no abre lo atrasado: lo anota y pregunta cuánto recuperar ([asistente.md](asistente.md)).
- **Una ocurrencia espera a la anterior.** Si el pendiente anterior sigue abierto, la nueva no se abre: la bitácora del asistente lo anota y queda la tarea de decidir si se reemplaza o se acumula.
- **Las de evento** las emite el cambio de período, con `--due` el día en que empieza o el día pedido del período.
- **Verlas todas es un comando, no un archivo.** `tuku context cadence` recorre los `CADENCIAS.md` y devuelve cada cadencia con su archivo de origen. Las de un ámbito archivado en `ambitos/ARCHIVADOS/` dejan de existir.

## Vive donde aplica

En el ámbito al que pertenece: una cadencia de conversaciones individuales vive en `deputy-management`; una de pagos mensuales, en `personal`. **Se acumulan en cascada**, no prevalece la más cercana: que un subámbito tenga la suya no cancela la del padre. Poner el alcance en la carpeta evita declararlo dentro de cada cadencia.

## Lo que mostró tuku-jpgil

El 2026-12-15 tuku-jpgil tiene 17 cadencias en 4 archivos (`personal`, `arriendo-viana`, `deputy-management`, `paranal-ai`), traídas de `estrategia/Cadencias.md` y `org/Paranal/rutinas.md` de mac-jpgil. En una copia del vault, `cadence emit` abrió 3 pendientes y dejó uno esperando al anterior. Lo que el uso pide:

- **Una ventana de días acotada a meses:** «del día 1 al día 4 de cada mes, de marzo a diciembre» (la mensualidad de la Alianza Francesa) no se entiende; la gramática acota a meses solo un día suelto.

## No entra

- **Emitir otra cosa que pendientes** (un archivo, un reporte). Los cierres y reportes de período los escribe `tuku assistant report`, no una cadencia.
- **Inferir cadencias implícitas del histórico.** Es inferencia semántica; si aparece, va a `APRENDIDO.md` como propuesta.
- **Las alertas sobre pendientes críticos.** Sigue abierto si son un comando propio o una forma de cadencia.
