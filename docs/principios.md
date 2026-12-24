# TUKU: principios

Con qué criterio decido lo que nadie ha escrito todavía. Orientan, no son contrato. TUKU sigue los siguientes principios:

### 1. El archivo de texto es lo primero

Todo lo que importa vive en Markdown legible sin software propietario ni bases de datos, con el frontmatter mínimo.

Horizonte: veinte años. El sistema completo se podría operar a mano con un editor de texto simple, solo que con más esfuerzo. Por eso toda automatización declara su equivalente manual: la que no lo declara es una dependencia disfrazada.

**La especificación sobrevive, la implementación se reemplaza.**

### 2. La organización emerge del uso

Lo mínimo se configura para empezar. Lo que el sistema sabe de mis clientes, proyectos y ritmos sale sobre todo de lo registrado; la entrevista del principio es breve y en mis palabras.

Lo que debe emerger no se especifica por adelantado: cuando la práctica se consolida, se anota como regla. Y nada de lo que sirve para anticipar (cadencias, capacidad) es requisito para registrar.

### 3. El agente es un secretario, no un dueño

Un agente conversa conmigo y sostiene el contexto; detrás hay otros agentes y procesos deterministas. Sobre mis reglas y mi contenido propone, jamás ratifica. Lo operativo lo decide, y ante la duda pregunta. Habla cuando trae algo útil.

Es mi prótesis cognitiva: se asume inteligente, aprende, mejora y, si no sirve, se cambia por otro. Lo aprendido vive en el vault, para que el reemplazo lo herede.

### 4. Todo baja hasta donde alcance el determinismo

```
reglas escritas  →  proceso determinista  →  agente (LLM)  →  autor
```

Si un programa lo resuelve, no se gastan tokens; si el agente puede redactar el borrador, no gasto mi tiempo. Me queda gobernar, ratificar y decidir.

El LLM vive en los extremos: interpretar el dictado (cuántos hechos son, sobre qué, de qué clase) e inferir (resúmenes, destilado, propuestas). El medio es determinista. **Decidir qué es un hecho pide juicio; escribirlo, no.** Progresar es descubrir que algo que parecía juicio era formato.

### 5. Las reglas se escriben en prosa, en un solo lugar

Cómo se escribe y organiza el vault vive en el **LIBRO DE ESTILOS** que leemos la máquina y yo, y de ahí nacen los automatismos. El código viaja en el vault, apartado de lo que escribo: puedo cambiarlo y una actualización respeta mis cambios. Si el código contradice la prosa, el defecto está en el código.

### 6. Tres ejes, y un conjunto canónico que no se regenera

Cada hecho se indexa por **cuándo**, **sobre qué** y **qué concluí** ([brief](brief.md#los-tres-ejes)). El **conjunto canónico** es la fuente primaria y nunca se regenera. Todo lo demás es una vista suya, sin registro paralelo.

### 7. Las carpetas archivan; los enlaces conectan

Los directorios siguen la estructura de mi vida, y en ellos **la regla más cercana prevalece**. Los enlaces conectan de través, sin importar carpeta ni fecha.

**Archivar es deliberado:** hay que cerrar compromisos, reasignar cadencias y mantener los enlaces viejos. El sistema nunca archiva solo.

### 8. Lo que se infiere sobre alguien se le podría mostrar

Considerar el respeto y privacidad. Sobre mí, lo observado se redacta como descripción revisable (*he visto que con estos clientes sueles…*), nunca como norma. Sobre un tercero, además, solo lo que sirve para trabajar mejor con esa persona: **lo que no se le podría mostrar no se escribe**.

### 9. Reconstruir lo derivado debe devolver lo mismo

Borrar lo derivado y regenerarlo desde el canónico devuelve lo mismo: idéntico byte a byte si lo hizo un proceso, equivalente en significado si lo redactó un agente. Ninguna operación automática vale sin **idempotencia estricta**.

El recíproco ordena el diseño: si algo que debía salir idéntico solo sale equivalente, hay juicio donde correspondía una regla.
