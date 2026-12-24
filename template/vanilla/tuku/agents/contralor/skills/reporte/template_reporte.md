---
type: Report
date: AAAA-MM-DD
from: AAAA-MM-DD
to: AAAA-MM-DD
period: "<período>"
description: "Reporte de avance y cierre del período."
---

# Reporte del período (<from> a <to>)

> [!abstract] Resumen Ejecutivo
> Un párrafo con tres respuestas: (1) qué dominó el período, (2) qué hitos clave se lograron y (3) dónde está el foco inmediato al abrir el siguiente ciclo.

## TL;DR

- **Logros:**
  - Hito concreto cumplido con enlace a nota o ámbito.
- **Desviaciones:**
  - Qué quedó sin avance, qué se arrastró o qué bloqueos aparecieron.
- **Aprendizajes:**
  - Regla práctica o hallazgo operativo extraído de lo vivido en el período.

## Capítulo 1: Intenciones, Restricciones y Contexto

### 1 <Título de la intención> (`[ambito](ambitos/...)`)

> [!success] Veredicto concreto (cumplida / avanzó / en riesgo / sin avance) con evidencia. Foco sugerido: siguiente acción concreta.

<!-- Tipos de callout según brecha entre plan y ejecución:
  [!success] cumplida o en curso
  [!info] avance parcial
  [!warning] en riesgo o bloqueada
  [!caution] sin avance y plazo encima
-->

### Restricciones y contexto

- Restricción planificada del período.

**Restricciones emergentes:**
- **<Nombre de restricción no planificada>:** impacto concreto durante el período.

### Señales a vigilar

- <Señal del plan>.
  > [!info] Estado detectado o resolución durante el período.

## Capítulo 2: Desglose por Intención y Ámbito

### 1 <Título de la intención>

#### `[<Ámbito>](ambitos/...)`

> [!success] Evaluación en una línea.

- **Pendientes:**
  - [ ] Solo ítems aún abiertos (omitir bloque si no hay).
- **Actividad:**
  - Hitos ejecutados consolidados, conservando enlaces Markdown verbatim (sin fechas ni prefijo de ámbito).

## Capítulo 3: Emergentes

#### `[<Ámbito emergente>](ambitos/...)`

> [!info] Evaluación en una línea.

- **Pendientes:**
  - [ ] Solo ítems aún abiertos.
- **Actividad:**
  - Trabajo relevante no ligado a ninguna intención planificada.

## Capítulo 4: Momentum y Señales

### Wins / Momentum

- **<Logro significativo>:** qué se consiguió y por qué mueve la aguja (2 a 5 ítems, no tareas menores).

### Señales Estratégicas

- **<Señal>:** observación organizacional, técnica o relacional con impacto más allá de este ciclo (1 a 4 ítems).

## Capítulo 5: Resumen Visual

```mermaid
flowchart LR
    P["Período <from> (<período>)"]

    P --> I1["1 <Intención>"]
    I1 --> I1A["<Ámbito>: <Estado>"]

    P --> EM["Emergentes"]
    EM --> E1["<Ámbito>: <Estado>"]

    style I1A fill:#d4edda,stroke:#28a745
    style E1 fill:#d1ecf1,stroke:#17a2b8
```
