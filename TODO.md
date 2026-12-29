# TODO de Tuku

Lo que hay que hacer y lo que falta decidir, que va marcado **Decidir:**. Se lee al partir. Desde el 2026-12-13 Tuku se construye desde el uso: un ítem sale de aquí cuando se hace, se decide o deja de importar. Los diseños en curso están en [`devel/`](devel): [el equipo de agentes](devel/agentes.md) y [el vault como grafo](devel/grafo.md).

## Instalación y entorno

- **Mac, Windows y Linux.** La [instalación](docs/guias/instalar.md) está probada solo en macOS. Claude Code lee el `AGENTS.md` del vault desde la versión 2.1.277 y Codex lo lee de forma nativa. **Decidir:** qué hacer con Gemini, que usa `GEMINI.md`, y cómo se configura el agente en cada sistema.
- **Probar la instalación y la actualización:** en Linux y Windows, y con las guías de [instalar](docs/guias/instalar.md) y [actualizar](docs/guias/actualizar.md) seguidas por un agente nuevo.
- **Probar la entrevista** con alguien que sabe poco de computadores, con alguien apurado y en un vault recién instalado.
- **Decidir:** cuándo se borran los originales y los entornos de `~/.tuku/` que ningún vault usa.

## Código

- **Buenas prácticas de Python:** escribirlas (por ejemplo, modelar con `pydantic`, declarado y sin usar), para quien desarrolla Tuku y para el agente que cambia un script en el vault.

## Tutoriales

- **Tutoriales realistas desde el [corpus](corpus/README.md)**, además del actual. Cada uno lleva la idea de un epic: qué se promete, a quién y desde qué estado del vault.

## CLI

- **Defecto: el horizonte se selecciona por texto.** [`regenerate.py`](src/tuku/regenerate.py) busca los pendientes del primer escalón por el literal `esta semana` (`todo_core.ESTA_SEMANA`), y `todo open` lo usa por defecto. Quien renombre el primer horizonte deja la ventana vacía sin aviso. Debe seleccionar por posición.
- **Cada hallazgo de `doctor` debe bastarse solo.** `tuku` no llama a ningún modelo: el agente del vault arregla con la salida de `doctor` y el libro (`doctor stylebook` ya trae el texto de lo que falta). Revisar que cada hallazgo diga archivo, línea, qué está mal y cómo queda bien, y que el que remite a `tuku fix link` cuente que `fix` sin tema ya lo intentó.
- **Lo que el libro ya no explica lo dice `tuku`.** El libro de la plantilla quedó en lo mínimo: qué es cada cosa y qué comando la escribe. El resto vive en el `-h` de cada comando y lo verifica `tuku doctor`: el formato exacto de la línea y de la tabla (`| Horizonte | Vence | Creado | Ámbito | Detalle |`, `Creado` nunca futuro), el orden de los días y de los registros, que abrir y cerrar el mismo día deja solo el cierre, los plazos de cada horizonte y cuándo un pendiente está atrasado, las dos vistas derivadas, las secciones de la página del ámbito y el primer registro de la instalación.
- **Ventana de cadencia acotada a meses:** «del día 1 al día 4 de cada mes, de marzo a diciembre» no se entiende; la gramática acota a meses solo un día suelto.
- **Decidir: `doctor stylebook` y las fechas.** Hoy avisa un capítulo con `#todo:` desde el primer día; si debe avisar solo «después de unos días de uso».

## Pendientes y `AHORA.md`

- **Pendientes que no son una ventana de días.** «Cuando esté en Santiago» es una condición, «el fin de semana» es una fecha y «próximo turno en el cerro» depende del ritmo del autor. **Decidir.** Propuesta: `tuku` entiende solo fechas; el agente traduce el ritmo a un `--due` con lo que dice `CAPACIDAD.md`, y una condición es un horizonte propio que no vence nunca.
- **Decidir: `Creado` y las postergaciones.** Si `esta semana` son 7 días desde `Creado` o hasta el domingo, y si postergar reinicia la cuenta (quizá la columna deba llamarse `Desde`).
- **Decidir: el comienzo de la semana,** lunes fijo o configurable.
- **Sacar el foco de `AHORA.md`.** El foco es el plan del ciclo siguiente y va con el reporte. Hoy está en el template, en `ahora.py` y `regenerate.py` y en el libro de estilo. `AHORA.md` arriba no llevaría nada el primer día y solo la ventana de pendientes, declarada derivada, cuando los hay.
- **Un comando que liste lo que el agente revisa al iniciar.** Los nombres que se repiten en 2 registros dentro de 7 días, con su ámbito actual, y lo registrado desde la última sesión (con un cursor, como el `updated` de las notas). Contar es mecánico: con un modelo barato (agy) el agente no vio la repetición de «stock» que un modelo caro sí vio. El agente solo propone sobre esa lista.
- **El texto del ámbito `personal` dice «todo lo que no es trabajo».** Para Andrea, que mezcla casa y negocio, es falso. Propuesta: «lo que todavía no tiene frente propio», y una alarma que salte por un nombre propio ajeno o por un nombre que se repite.
- **`AHORA.md` canónico con copias derivadas.** **Decidir:** si la ventana vive en una región marcada o en un archivo aparte.
- **Decidir: cómo se suman las magnitudes de la capacidad.** Qué queda de un día al restarle `casi todo el día` y `un rato`, y cómo se combinan dos costos el mismo día. Con casos reales, cuando el uso la pida.

## Agente

- **Menciones sin enlace.** Si el agente olvida enlazar una nota que `tuku context note` le ofreció, nada lo avisa. **Decidir:** si `tuku doctor` lo pregunta sin fallar.
- **`updated` de las notas editadas a mano.** Solo lo mueven los comandos que reescriben la nota, así que una nota editada en Obsidian sale tarde en `tuku context note`.
- **Decidir: las caritas,** fijas en Tuku o cambiables por vault.
- **Decidir: el reloj del asistente en el chat.** Cada cuánto revisa la cola (unos 15 minutos) y cómo lo hace cada arnés.
- **Decidir: qué es un hook.** Dónde se configura, qué lo dispara y qué puede correr.
- **Decidir: la línea por ámbito del reporte,** si llega a la página de cada ámbito.

## Grafo

El diseño está en [`devel/grafo.md`](devel/grafo.md).

- **Decidir: otros nodos que cambian de archivo** (registro destilado a nota, pendiente cerrado): seguir la misma regla que el día.
- **Decidir: cómo recorrer el grafo desde `tuku context`.** Partir de un nodo (una nota, una persona, un ámbito) y devolver su vecindad, con las aristas de salida y de entrada y la línea que las lleva. Falta la forma del pedido y si la inversa se calcula al leer (propuesta del agente) o se materializa como `## Menciones` en cada archivo.
- **Decidir: las vistas redactadas por IA en `AHORA.md`** (Plan, Compromisos, Último mes). Lo que entró fueron recuadros deterministas; si los párrafos siguen siendo la meta.
- **Decidir: foco u objetivos.** `x-tuku-focus` cubre hoy lo que iba a ser `## Objetivos`; si la sección en prosa sigue en el diseño.

## Frontmatter y OKF

Sobre [OKF](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md).

- **Decidir: `verified`,** quién revisó lo que escribió un agente, por ejemplo un reporte.
- **Decidir: `sources`,** de qué registros sale una nota o el resumen de un ámbito.
- **Decidir: claves sin prefijo.** `from`, `to` y `scope` pueden chocar con una versión futura, que solo respeta las `x-`.

## Reglas del vault

- **`reparar-links`:** pasar la skill del escribiente al conserje.
- **El mínimo viable es Deepseek v4.1 Flash.** Es el suelo contra el que se valida el `AGENTS.md` del vault. Una regla que solo obedece un modelo caro se aprovecha de que el modelo adivina, así que ante un fallo con el mínimo la primera hipótesis es que la regla está mal escrita.
