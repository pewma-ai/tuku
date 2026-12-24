# Roadmap de TUKU

Los hitos cortan por lo que puede hacer quien usa TUKU, no por primitiva. Cada hito tiene una semántica, lo que trae y un criterio de salida, y se abre escribiendo su tutorial. Lo que trae cada uno no se enumera de antemano: sale del uso en tuku-jpgil. Lo que el diseño todavía no decide está en la [lista única](borradores/README.md#decisiones-abiertas).

| Hito | Semántica | Qué trae | Criterio de salida |
| --- | --- | --- | --- |
| 1. TUKU personal | El autor escribe en `AHORA.md`, y el vault crece solo hacia adelante como un árbol de conocimiento | Pendientes; descubrimiento de ámbitos, notas y personas; enlace de menciones por nombre, alias o sigla; `updated` como cursor de cada nodo | Sobre el [corpus](../corpus/README.md), lo dictado deja ámbitos, notas y personas enlazados sin releer la historia, y el [tutorial](../docs/tutorial/README.md) simple pasa en Mac, Windows y Linux |
| 2. Estrategia | El autor planifica el ciclo siguiente, y una cadencia de cierre (semana, turno) genera un reporte que el autor revisa contra ese plan | Cadencias; el plan del ciclo (con su foco); un reporte por ámbito con actividad, Desviaciones, Wins y Señales, guardado en el vault con sus wikilinks | Al cerrar un ciclo del corpus, el reporte cubre cada ámbito activo, y el autor lo revisa y lo aprueba |
| 3. Organización | Varias personas alimentan un TUKU central | Para más adelante | |

## Hito 1. TUKU personal

Una persona, un directorio local, y el agente escribe. Escribir a mano sigue siendo posible por la regla de los 20 años.

**Hecho:** pendientes, ámbitos, notas con alias, y la nota de una persona (skill `persona` del escriba).

**Falta:**

- **Solo hacia adelante.** Cada nodo lleva `updated`, y una actualización procesa solo los registros posteriores a esa fecha. Hoy lo llevan las notas.
- **Personas.** Lo determinista del janitor de personas de mac-jpgil (`procesos/scripts/jntr.persona.py`): encontrar las menciones sin enlace por nombre, alias o sigla, y enlazarlas.
- **Instalación.** `tuku` y la configuración del agente funcionan en los tres sistemas ([TODO.md](../TODO.md)).

## Hito 2. Estrategia

**Hecho:** las cadencias de calendario, el plan del período (`tuku agents plan`) y el reporte del período, que redacta el contralor por intención y ámbito.

**Falta:** las [cadencias de evento](borradores/deuda-cli.md#por-implementar), los reportes de mes, trimestre y año, comprobar el criterio de salida sobre el corpus y lo pendiente del [equipo de agentes](borradores/agentes.md).

La bitácora tiene el eje del tiempo; el reporte la gira al eje de los ámbitos, como `actividad/actividad.md` y el proceso `avance-semana` de mac-jpgil.

- **El plan va con el reporte.** Las Desviaciones se leen contra el plan del ciclo (intención y lo que no entra), y el foco es parte de ese plan. Por eso el foco de `AHORA.md` pertenece a este hito y no al 1: en el hito 1 guía la ventana de pendientes.
- **Lo dispara el ciclo del autor,** la semana de Andrea o el turno de Damián: es una cadencia del contralor, al abrir cada período productivo.
- **Por ámbito.** El reporte de un ámbito se puede compartir sin arrastrar lo de los demás.
- **El reporte vive en el vault con sus wikilinks**, y el autor lo revisa. El proceso que lo envía por correo o WhatsApp es el que limpia los enlaces, con una regla determinista de `tuku`.

## Hito 3. Organización

Cada persona tiene su vault y publica los reportes de los ámbitos de la organización a un TUKU central, por MCP o por API. Se diseña cuando el hito 2 esté en uso.
