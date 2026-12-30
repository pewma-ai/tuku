# Qué es Tuku

Tuku es un sistema de gestión personal hecho de archivos Markdown. Le hablas a tu agente y él registra lo que hiciste, lleva tus pendientes y te trae lo que olvidaste.

Llevar el trabajo, la casa y varios proyectos a la vez ocurre casi entero en la cabeza: recordar, comparar y decidir qué toca ahora es trabajo caro (el Sistema 2 de Kahneman). Tuku baja esa carga a disco. La promesa es que **lo que entró vuelve solo cuando corresponde**.

El nombre viene de *tukulpan*, que en mapudungun significa recordar, traer a la memoria. Es un proyecto de [PEWMA.AI](https://pewma.ai) y la variante personal de su metodología, MaC (Management as Code).

## Para quién

Para quien tiene trabajo, emprendimientos, familia y compromisos comunitarios, cada uno con su ritmo y su vocabulario. Le sirve a un desarrollador que vive en la terminal y también a Andrea, que vende insumos escolares y lleva todo en la cabeza y en cuadernos (*vendí lápices hoy, ofrecer reposición en tres meses*).

Está hecho en español y toma las palabras de quien escribe.

## Un ejemplo

Andrea dice «me llamó don Rodolfo, quieren cotización; se la mando mañana». El hecho queda en `AHORA.md`. El agente propone el pendiente y, con su sí, aparece en `PENDIENTES.md`. Al día siguiente la cotización está arriba de `AHORA.md`.

El [tutorial](tutorial/README.md) muestra más de sus días.

## Los tres ejes

Cada hecho queda indexado por **cuándo** pasó, **sobre qué** es y **qué concluiste**. Un gestor de tareas no sabe por qué decidiste algo, y las notas enlazadas no tienen tiempo ni compromiso. El valor está en los cruces:

- **Tiempo y ámbito:** qué toca ahora en este ámbito.
- **Ámbito y deliberación:** un ámbito sin conclusiones nuevas en meses pide bajar de prioridad o archivarse.
- **Tiempo y deliberación:** por qué decidiste así.
- **Los tres:** un pendiente arrastrado cuatro semanas, en un ámbito sin notas hace dos meses, dice que ese proyecto terminó y nadie lo declaró.

## Cómo funciona

1. **Los archivos.** Todo vive en Markdown, en una carpeta que se llama *vault*. El programa va en la misma carpeta: si la respaldas completa, respaldas todo.
2. **El agente.** Interpreta lo que dices y lo anota. Lo que pide criterio te llega como propuesta, y decides tú.
3. **El comando `tuku`.** Escribe en los archivos siempre de la misma forma, y `tuku doctor` revisa que todo quede coherente. Lo corre el agente, así que puedes usar Tuku sin aprenderlo.

**La organización aparece con el uso.** El primer día el agente te entrevista, y desde ahí anotas. Cuando un nombre o un pago se repite, te propone abrirle página o recordarlo solo.

**Las reglas están en prosa,** en un [libro de estilo](https://tuku.pewma.ai/vault/libro-de-estilo/) que leen el agente y tú. Si quieres que algo se escriba de otra forma, lo cambias ahí.

## Qué trae

| Archivo o carpeta | Para qué |
| --- | --- |
| `AHORA.md` | Lo que pasó, día a día, con lo que vence pronto arriba |
| `PENDIENTES.md` | Lo que sigue abierto |
| `ambitos/` | Tus ámbitos: las partes de tu vida o de tu trabajo que sigues por separado. Parte con `personal`; los demás nacen con el uso |
| `notas/` | Lo que vale más allá de un día |
| `LIBRO-DE-ESTILO.md` | Quién eres y cómo se escribe, con ejemplos |
| `AGENTS.md` | Cómo trabajan los agentes y qué no pueden hacer |
| `index.md` y `log.md` | Qué hay en el vault, en formato OKF |
| `tuku/` | Los agentes con sus skills, el código, la documentación y las pruebas |

El vault recién instalado se puede ver en [GitHub](https://github.com/pewma-ai/tuku/tree/main/template/vanilla).

## El equipo de agentes

Pides las cosas con tus palabras y Tuku se las pasa a quien corresponde: no necesitas saber quién hace qué. Si quieres hablar directamente con uno, la [guía de agentes](https://tuku.pewma.ai/vault/guia-de-agentes/) explica cómo.

| Agente | Qué hace |
| --- | --- |
| ⚡️ Asistente | Registra, lleva tus pendientes y te trae lo que dejó el equipo |
| 🧹 Conserje | Ronda del día, cadencias, limpieza y diagnóstico |
| 📊 Reportero | El reporte de cada período y los indicadores |
| 🔭 Estratega | El plan, el foco, lo que no estás viendo y lo que aprende de ti |
| 🪶 Escribiente | Notas, personas, ideas y búsquedas en la web |
| 🛠️ Cuñado | Los favores que tú le enseñes (skills personales) |

Si activas su trabajo automático, el equipo trabaja mientras tienes la conversación abierta, con sus propias [cadencias](https://github.com/pewma-ai/tuku/blob/main/template/vanilla/tuku/agents/CADENCIAS_AGENTES.md). De fábrica los períodos son `semana laboral` y `fin de semana`, `AHORA.md` guarda dos semanas y muestra siete días de pendientes. Todo eso se cambia en los `Valores` del libro de estilo.
