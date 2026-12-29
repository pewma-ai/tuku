---
type: "Design"
title: "Cómo maneja Tuku el tiempo: ciclos, períodos, cadencias y capacidad"
description: "Cómo Tuku entiende el ritmo del autor: los ciclos que se quitaron, los períodos y cadencias que quedaron y la capacidad."
status: "implementado"
Created: "2026-08-01"
Updated: "2026-12-29"
---

# Cómo maneja Tuku el tiempo: ciclos, períodos, cadencias y capacidad

El ritmo del autor no es la semana de lunes a domingo: alterna turnos y descansos de largo variable. Casi todo lo que sigue sale de esa tensión, entre un sistema que necesita fechas y una persona que piensa en «el próximo turno».

```mermaid
timeline
    title Cambios de decisión
    Agosto : El ciclo como unidad central
    Septiembre : Capacidad en cuatro magnitudes
    Octubre : El ciclo pasa a ser un proceso
    Noviembre : Sin ciclos, el archivo ocurre solo
    Diciembre : Sin cadencias ni capacidad : Vuelven las cadencias y entran los períodos : Capacidad como capítulo del libro : El período avanza solo : Las cadencias se abren sin modelo
```

## Ciclos

**Estado: descartado.** Reemplazado por un `AHORA.md` que siempre muestra lo reciente y se archiva solo.

El ciclo era la unidad central del diseño: `AHORA.md` contenía un ciclo con nombre y rango (`semana`, `turno`, `descanso`), y al terminar se cerraba, se guardaba como bitácora y se abría el siguiente. El rango de una semana se deducía, pero el de un turno lo daba el autor, porque dura distinto cada vez y nada lo calcula. Antes se había pensado que los archivos de plan fueran el calendario del usuario, de modo que un viaje o unas vacaciones se declaraban como un plan más.

Se quitó porque abrir y cerrar un ciclo era complejidad innecesaria: cortaba el flujo de trabajo y no dejaba ver en el mismo archivo lo que había pasado hace poco. Lo que sobrevivió del ciclo se repartió: el nombre pasó a ser el período, el plazo relativo se cuenta desde que se creó el pendiente y lo viejo se archiva solo.

## Períodos

**Estado: implementado.**

El período responde en qué está el autor hoy (semana laboral, fin de semana, turno, vacaciones) sin que ese nombre gobierne archivos ni bloquee escrituras. `AHORA.md` lo declara y sirve para el plan, el reporte y las cadencias que se disparan al entrar en él.

Partió como algo que el asistente decidía cada mañana y terminó en `tuku`, sin modelo: el ritmo semanal se declara una vez y lo que no es regular, turnos y vacaciones, se anota por fecha.

## Cadencias

**Estado: implementado.** Queda abierta la ventana acotada a meses (por ejemplo, «del día 1 al día 4, de marzo a diciembre»).

Una cadencia es una regla que emite pendientes: el pago del día 10, la reunión de cada jueves. La idea que se mantuvo desde el principio es que la regla y su pendiente son cosas distintas: la regla vive en la carpeta de su ámbito y muere con él, y el pendiente ya abierto es un compromiso que no desaparece con la regla. La primera forma, un comentario HTML invisible dentro de la página de la entidad, se cambió por un capítulo legible en un archivo propio.

Lo que cambió dos veces es quién abre el pendiente. Al comienzo lo emitía la apertura del ciclo; sin ciclos, pasó a ser un acto del asistente, que debía juzgar si reemplazar o acumular; finalmente lo abre `tuku` con el primer mensaje del día, sin modelo, y una ocurrencia espera a que se cierre la anterior. El texto del pendiente es literal justamente para que emitirlo no necesite juicio.

## Capacidad

**Estado: implementado** como capítulo del libro; **en diseño** la suma de magnitudes.

La idea es que Tuku sepa cuánto cabe en un día antes de proponer algo. Se diseñó como archivos `CAPACIDAD.md` repartidos por los ámbitos, que se sumaban, con cuatro magnitudes cerradas (`el día entero`, `casi todo el día`, `media jornada`, `un rato`) en lugar de horas, porque pedir horas es la forma más rápida de que el autor deje de mantener el archivo y además es precisión falsa.

Los archivos no llegaron al producto actual. Quedó el capítulo `Capacidad y restricciones` del libro, en prosa del autor, que se llena en la entrevista. Qué queda de un día al restarle dos costos sigue sin decidirse, a la espera de un caso real.

## Fuentes

- `git show 524978d^:devel/borradores/ciclo.md`, el diseño del ciclo, y `git show 123f75c:TODO.md`, el motivo para quitarlo.
- `git show dee2a05^:devel/borradores/cadencias.md`.
- `git show pre-tuku-jpg:devel/VAULT/old/decisiones/0006-regla-muere-emitido-sobrevive.md`, y en la misma carpeta `0007-plan-es-calendario.md` y `0013-cadencias-en-comentario.md`.
- `git show pre-tuku-jpg:devel/iteraciones/2026-09-05.md`.

## Historial del documento

- **2026-09-05.** Se incorpora `CAPACIDAD.md` con cuatro magnitudes cerradas. Regla asociada: nada de lo que sirve para anticipar (cadencias, capacidad) es requisito para registrar.
- **2026-10-18.** El ciclo se define como proceso y no como primitiva. Las cadencias dejan el `AHORA.md` sembrado y la capacidad queda para pensarse aparte.
- **2026-11-02. Se descartan los ciclos**. Entran la ventana de próximos días y el archivado automático.
- **2026-12-13 (autor).** La plantilla queda sin cadencias ni capacidad: vuelven cuando el uso las pida.
- **2026-12-14 (autor).** Vuelven las cadencias: la regla es configuración y emitir su pendiente es un acto del agente; el pendiente nuevo deja obsoleto al anterior, con el agente decidiendo, y las de un proyecto mueren con él. Entran los períodos.
- **2026-12-15.** Entra el capítulo `Capacidad y restricciones`; el autor aprueba el texto. `CAPACIDAD.md` sale de la documentación.
- **2026-12-27 (autor).** `tuku` lleva el período solo, con ritmo semanal; turnos y vacaciones por fecha. Tras ver cuánto demoraba crear una cadencia, pide un comando para crearla y una revisión que la controle.
- **2026-12-27.** Las cadencias se abren solas, sin modelo.
- **2026-12-28 (autor).** Se prefiere guardar la hora de creación antes que agregar más columnas a los pendientes.
