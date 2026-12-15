---
type: "Draft"
title: "TUKU desde el uso, tuku-jpgil"
description: "tuku-jpgil como ejemplo vivo, spec retrospectiva y tutoriales como tests de integración."
status: "vigente"
progress: "30"   # % estimado: tutoriales y tests hechos; tuku-jpgil sigue vacío
Created: "2026-12-13"
Updated: "2026-12-14"
origin: "conversación del 2026-12-13"
next: "inicializar tuku-jpgil cuando el autor lo diga"
related: ["asistente.md", "../roadmap.md"]
---

# TUKU desde el uso: tuku-jpgil

Conversación del 2026-12-13. TUKU deja de diseñarse por adelantado y se construye en retrospectiva, a partir de un vault real.

## El método

El método salió de un fork de Prezi. Primero se terminó un deck para un caso real. Después se le pidió a Claude otro deck para un caso distinto, y Claude sacó las reglas mirando solo el ejemplo. TUKU se construye igual: primero un vault terminado y en uso, y después las reglas que se infieren de él.

- **tuku-jpgil** es el vault nuevo del autor, con la estructura nueva. mac-jpgil queda atrás como fuente: su contenido se traspasa a tuku-jpgil, y el autor dicta cada regla nueva cuando aparece durante el traspaso. Por eso no contradice la decisión del 2026-11-18 de que mac-jpgil es paralelo.
- **Los datos son reales**, todos los de mac-jpgil.
- **Dos casos en paralelo:** el del autor y el del primer cliente. Lo que se construye sirve para los dos, y así el vault no queda ajustado a una sola persona.
- **Escribe el agente.** El autor dicta y conversa, y el agente escribe usando `tuku`. Escribir a mano tiene que seguir siendo posible, por la regla de los 20 años, pero no es el modo de uso.

## Qué pasa con lo construido

| Pieza | Destino |
| --- | --- |
| [`spec/tuku.md`](../../spec/tuku.md) | Referencia débil: recuerda o sugiere lo que se pensó alguna vez. La spec nueva se infiere de lo que se construye en tuku-jpgil |
| CLI (`src/tuku/`) | Se mantiene determinista. Cambia según lo que pida el uso |
| Unit tests | Se mantienen para lo determinista y se repiensan junto con el CLI |
| Epics (`../tuku-pre-jpg/devel/epics.md`) | Se dejan: su arquitectura quedó demasiado rígida. Los reemplaza el [roadmap](../roadmap.md) por hitos, y la idea de cada epic pasa a vivir en un tutorial |
| Escenarios (`tests/escenarios/`) | Se repiensan junto con los tutoriales |
| Tutorial ([`docs/tutorial/`](../../docs/tutorial/README.md)) | Es el centro del esfuerzo, ver abajo |

## Los tutoriales

- **Varios tutoriales:** el simple de hoy, y además tutoriales realistas armados con el [corpus](../../corpus/README.md) del repo.
- **Cada tutorial lleva la idea de un epic:** qué se promete, a quién, y desde qué estado del vault.
- **Los tests de tutorial son tests de integración** y van separados de los unit tests: otro directorio, otro comando y otro costo.

Lo que falta decidir está en la [lista única](README.md#decisiones-abiertas).
