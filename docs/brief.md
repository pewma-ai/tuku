# TUKU: brief

Qué problema resuelve TUKU y para quién. El criterio está en los [principios](principios.md) y el comando en la [spec](tuku.md).

## Qué es

Mi sistema de gestión personal, hecho de archivos Markdown. Registra lo que hago, recuerda lo que olvido y sostiene lo que concluyo.

Llevar varios frentes a la vez ocurre casi entero en la cabeza: recordar, comparar y decidir qué toca ahora es trabajo caro (el Sistema 2 de Kahneman). TUKU baja esa carga a disco.

El nombre viene de *tukulpan*, en mapudungun: recordar, traer a la memoria. La promesa es esa: **lo que entró vuelve solo cuando corresponde**.

Es la variante personal de MaC (Management as Code), de PEWMA.AI.

## Para quién

Para quien tiene trabajo, emprendimientos, familia y compromisos técnicos o comunitarios, cada uno con su ritmo y su vocabulario. Sirve igual a un desarrollador que vive en la terminal y a alguien que vende insumos escolares y hoy lleva todo en la cabeza y en cuadernos (*vendí lápices hoy, ofrecer reposición en tres meses*).

Habla el idioma de quien escribe: primero español, y el vocabulario de cada uno entra solo.

## Los tres ejes

Cada hecho queda indexado por **cuándo** pasó, **sobre qué** y **qué concluí**. Por separado esto ya está resuelto: el gestor de tareas no sabe por qué se decidió algo, y las notas enlazadas no tienen tiempo ni compromiso. El valor está en los cruces:

- **Tiempo × ámbito:** qué toca ahora en este frente.
- **Ámbito × deliberación:** un frente sin conclusiones nuevas en meses pide bajar de prioridad o archivarse.
- **Tiempo × deliberación:** por qué decidí así.
- **Los tres:** un pendiente arrastrado cuatro semanas, en un ámbito sin notas hace dos meses, dice que ese proyecto terminó y nadie lo declaró.

La bitácora sirve al tiempo, los ámbitos a la estructura, las notas a la deliberación, y los pendientes y cadencias cruzan el tiempo con las otras dos.

## Cómo funciona

1. **Los archivos.** Todo vive en Markdown, es mío, se lee con cualquier editor y aguanta veinte años. El programa va en la misma carpeta: respaldarla lo respalda todo.
2. **Lo que trabaja solo.** Lo mecánico se resuelve sin mí. Lo que pide criterio me llega como propuesta, y decido yo.
3. **Las herramientas.** Editores, visualizadores y chats son intercambiables.

**La organización emerge.** Al primer saludo el agente propone una entrevista breve sobre quién soy y mi ritmo, y desde ahí anoto. Cuando un nombre o un pago se repite, TUKU propone abrirle página o recordarlo solo.

**Las reglas están en prosa,** en un texto que leemos igual la máquina y yo.

## Qué trae de fábrica

El vault por defecto está en [la plantilla "vanilla"](https://github.com/pewma-ai/tuku/tree/devel/template/vanilla) más el código:

| Trae | Para qué |
| --- | --- |
| `AHORA.md` y `PENDIENTES.md` | Lo que pasó, día a día, y lo que sigue abierto |
| `ambitos/` con `personal` | Los frentes; los demás nacen con el uso |
| `notas/` | Lo que vale más allá de un día |
| `LIBRO-DE-ESTILO.md` | Cómo se escribe, con ejemplos. Dos capítulos esperan la entrevista: quién soy y qué puedo hacer |
| `AGENTS.md` | Cómo trabajan los agentes y qué no pueden hacer |
| `index.md` y `log.md` | Qué hay en el vault, en formato OKF |
| `tuku/` | El equipo de agentes con sus skills, el código, los docs y los tests |

Y un equipo de seis. Por defecto habla el asistente, y a los demás se los llama por su nombre ([guía de agentes](https://github.com/pewma-ai/tuku/blob/devel/template/vanilla/tuku/agents/GUIA_DE_AGENTES.md)):

| Agente       | Qué hace                                                        |
| ------------ | --------------------------------------------------------------- |
| ⚡️ Asistente | Registra, lleva mis pendientes y me trae lo que dejó el equipo  |
| 🧹 Conserje  | Ronda del día, cadencias, limpieza y diagnóstico                |
| 📊 Contralor | El reporte de cada período e indicadores                        |
| 🔭 Estratega | El plan, el foco, lo que no estoy viendo y lo que aprende de mí |
| 🪶 Escriba   | Notas, personas, ideas y búsquedas en la web                    |
| 🛠️ Cuñado   | Los favores que yo le enseñe (skills personales)                |

El equipo tiene sus [cadencias](https://github.com/pewma-ai/tuku/blob/devel/template/vanilla/tuku/agents/CADENCIAS_AGENTES.md) (ronda diaria, limpieza los viernes, radar los jueves), y las mías viven en cada ámbito. De fábrica los períodos son `semana laboral` y `fin de semana`, `AHORA.md` guarda dos semanas y muestra siete días de pendientes; todo se cambia en los `Valores` del libro.

## Cómo se ve en uso

Dos tutoriales cuentan el uso con Andrea, frase por frase, y dicen qué debe quedar escrito. Son la promesa y también la prueba:

| Tutorial | Parte de | Recorre |
| --- | --- | --- |
| [Simple](tutorial/README.md) | La instalación | Entrevista, registros, pendientes, ámbitos, notas, conversar sin escribir, el paso de las semanas, cadencias, períodos y reporte |
| [`tuku-pyme`](tutorial-pyme/README.md) | Un vault recién instalado | Tres días de negocio y casa, notas en red, `tuku doctor`, la ronda, las vacaciones, el reporte y lo aprendido |

Un ejemplo: le digo «me llamó don Rodolfo, quieren cotización; se la mando mañana». Queda el hecho en `AHORA.md`, el agente propone el pendiente y, con mi sí, aparece en `PENDIENTES.md`.

## Qué ofrece

Gestionar con la disciplina de un buen jefe de proyecto sin haber estudiado gestión ni haberse vuelto ordenado.

El mejor momento: **abrir `AHORA.md` y encontrar lo que había olvidado que prometí.**
