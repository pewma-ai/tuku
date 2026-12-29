---
type: "Design"
title: "Para qué sirve probar con un LLM: de los escenarios de los epics a los tutoriales corridos por un agente"
description: "Las pruebas con modelo que se intentaron, qué encontraron, cuánto costaron y cuáles quedaron."
status: "vigente"
Created: "2026-08-02"
Updated: "2026-12-29"
---

# Para qué sirve probar con un LLM: de los escenarios de los epics a los tutoriales corridos por un agente

El código se prueba sin modelo. Lo que solo un modelo puede probar es si las reglas escritas producen la conducta esperada. Se intentó primero con escenarios por epic y después con tutoriales.

```mermaid
timeline
    title Cambios de decisión
    Agosto : Primeros corpus de dictados
    Septiembre : Corpus anonimizados de dos perfiles : Escenarios por epic con agente : El arnés se vuelve entregable
    Octubre : Conversaciones con una persona simulada : Tutorial juzgado con criterio
    Diciembre : Sin epics ni escenarios : Vaults de simulación desde los corpus : Tutoriales como prueba : Se corren solo a pedido : Un solo tutorial : Simulador de instalación
```

## Los corpus

**Estado: vigente.**

Todas las pruebas se alimentan de dos corpus de dictados, y son de lo más importante que se hizo. El de pyme está simulado a partir de una usuaria real, anonimizada. El de faena es la anonimización de la bitácora propia del autor en su antiguo método MaC. Los dos parten de vidas reales, y por eso traen lo que un ejemplo inventado en abstracto no trae: compromisos dichos al pasar, cierres sin pendiente previo, ritmos que no son la semana.

Cada uno cubre lo que el otro no. Faena tiene el dominio del autor y el ritmo de turnos; pyme es un dominio ajeno, comercial, con calendario impuesto desde afuera y cadencias, para probar que el modelo aguanta a alguien que nunca vio Markdown. Cada corpus tiene el dictado crudo, que no cambia, y una tabla de verdad derivada contra la que se compara al agente.

Se usaron como guía y no como fixture: las pruebas generan su material desde ahí sin copiarlo literal. De ellos salieron después los vaults de simulación `tuku-pyme` y `tuku-faena`, donde el autor jugó con agentes y dictó las reglas, y los tutoriales realistas.

## Escenarios por epic

**Estado: descartado.**

Cada epic traía escenarios encadenados: un dictado, el agente real y la comparación de los comandos que ejecutó y de lo que cambió en el vault. Después se sumaron conversaciones de varios turnos, con un segundo modelo que hacía de la persona según un plan.

Lo más difícil fue confiar en el instrumento. Un agente contestó sobre el vault real del autor en vez del de prueba, y dos de tres pruebas pasaron igual; otras veces lo que fallaba era el entorno y parecía que fallaba el agente. Aprendizajes que quedan: aislar de la máquina y de quien lanza, detectar cuando la prueba no vio nada, guardar la evidencia de cada turno porque no se repite, y no llamar «flake» a un fallo sin reproducirlo fuera del arnés.

Se descartaron junto con los epics. La cadena de escenarios era cara de mantener: cambiar una regla obligaba a rehacer lo que colgaba de ella.

## Tutoriales corridos por un agente

**Estado: vigente.**

El tutorial es a la vez documentación y prueba de integración: lo que un capítulo promete a quien lo lee es lo que se le pide a un agente, y un juez lo contrasta con lo que cambió en el vault. El resultado es cumple, parcial o error, y solo el error hace fallar la corrida, porque parte de la conducta del modelo admite variación.

Su utilidad ha sido descubrir reglas: cuándo registrar sin preguntar, cómo se escribe un pendiente, qué hacer con lo que ningún comando hace. Son caros, así que se corren solo cuando el autor lo pide, con Sonnet en esfuerzo bajo. No sirven como control de cada cambio.

## Simular personas

**Estado: implementado**, sin una corrida completa del flujo automático.

La idea de la persona simulada volvió para la instalación y la entrevista: un modelo inventa a alguien con un perfil al azar, conversa con Tuku y un juez evalúa la usabilidad. Corridas en vivo con perfiles distintos mostraron cosas que ninguna prueba determinista ve, como un plan de permisos que a una dueña de pyme le suena a jerga.

## Lo que no necesita un modelo

**Estado: vigente.**

Las reglas deterministas se prueban con pruebas unitarias, que corren gratis y siempre. El orden que se mantuvo desde los epics es ir de lo determinista a lo agéntico: un tramo con modelo cuesta, no repite resultado y va al final.

## Fuentes

- [`corpus/`](../corpus/README.md), con los dos corpus.
- `pre-tuku-jpg:devel/iteraciones/` de septiembre y octubre, y `pre-tuku-jpg:devel/epics.md`.
- [`tests/README.md`](../tests/README.md).

## Historial del documento

- **2026-08.** Primeros corpus y tests agénticos.
- **2026-09 (autor).** Dos corpus de referencia anonimizados: faena, desde la bitácora propia, y pyme, desde una usuaria real.
- **2026-09.** Escenarios del epic 003 con agente; el arnés queda como entregable del epic.
- **2026-10.** Conversaciones con persona simulada y primer tutorial juzgado.
- **2026-12, primera mitad (autor).** Fuera epics y escenarios; el tutorial es el centro y sus pruebas van separadas. Se corren solo a pedido.
- **2026-12, segunda mitad (autor).** Sonnet en esfuerzo bajo y un solo tutorial. Nace el simulador de instalación.
