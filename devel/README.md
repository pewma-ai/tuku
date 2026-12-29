# devel

Base histórica de conocimiento del diseño de Tuku: qué ideas se trabajaron, cuáles se aplicaron, cuáles se descartaron y por qué. Sirve para retomar un análisis sin repetirlo. Nada de aquí es norma: mandan el [libro de estilo](../template/vanilla/LIBRO-DE-ESTILO.md), [`DEVEL.md`](../DEVEL.md) y el código.

Cada documento cubre un tema y cierra con el historial del documento. Los que están en diseño tienen forma libre; los demás explican arriba cada idea y su estado. En el historial, **(autor)** señala que la fuente dice que lo decidió el autor; sin la marca, la fuente no dice quién. `pre-tuku-jpg` es el tag de git que conserva el diseño anterior al 2026-12-13.

## Documentos

| Documento | Estado | Tema |
| --- | --- | --- |
| [El vault como grafo](vault-como-grafo.md) | `en diseño` | El objetivo final de Tuku |
| [El equipo de agentes](equipo-de-agentes.md) | `en diseño` | Cómo debería funcionar el equipo |
| [Cómo se construye Tuku: de las especificaciones y los epics a desarrollar desde el uso](metodo-de-desarrollo-specs-epics-y-uso.md) | `vigente` | El método, las pruebas y el tutorial |
| [Cómo se escriben las reglas para el agente: la evolución de los AGENTS.md y las skills de la plantilla vanilla](reglas-para-agentes-agents-y-skills-en-la-plantilla.md) | `vigente` | Dónde viven las reglas del agente y cómo se redactan |
| [Para qué sirve probar con un LLM: de los escenarios de los epics a los tutoriales corridos por un agente](pruebas-con-llm-de-los-epics-a-los-tutoriales.md) | `vigente` | Qué encontraron las pruebas con modelo y cuáles quedaron |
| [La evolución de la documentación y las especificaciones: del brief, la arquitectura y las specs a las reglas dentro del comando tuku](evolucion-de-docs-y-specs-hasta-las-reglas-en-tuku.md) | `implementado` | Lo que se especificó, lo que se simplificó y dónde quedaron las reglas |
| [Formato del vault: cómo se escriben los registros, pendientes, ámbitos y notas](formato-del-vault-registros-pendientes-y-ambitos.md) | `implementado` | Los archivos que comparten la persona, su agente y el programa |
| [Cómo conversa el agente con la persona: sus reglas, la captura y la entrevista inicial](conversacion-con-el-agente-reglas-y-entrevista.md) | `implementado` | Las reglas del agente y lo que aprende de la persona |
| [El programa tuku y el vault: dónde vive el código, cómo se instala y qué hace sin modelo](codigo-en-el-vault.md) | `implementado` | La relación entre el programa y los archivos del usuario |
| [Cómo maneja Tuku el tiempo: ciclos, períodos, cadencias y capacidad](tiempo-ciclos-y-cadencias.md) | `implementado` | El ritmo del autor y lo que Tuku hace con él |
| [Evaluación de Hypothesis para mejorar los tests de Tuku](evaluacion-de-hypothesis.md) | `descartado` | Por qué no se adopta |

Reglas para escribir estos documentos: [AGENTS.md](AGENTS.md).
