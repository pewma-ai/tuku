# 1. Instalar

> Qué quedó en disco, qué es tuyo y qué es de TUKU.

Tu agente hace la instalación. En una carpeta cualquiera, trae el instalador como dice [Instalar](https://github.com/pewma-ai/tuku/blob/devel/README.md#instalar), abre tu agente ahí y dile:

> Sigue `tuku-instalador/docs/guias/instalar.md` y crea mi vault en `mi-vault`.

El agente pide permiso antes de instalar nada y crea el **vault**, la carpeta con todo lo necesario.

## Mira la carpeta

Todo es texto. Para mirarlo conviene Obsidian, que muestra los recuadros y las transclusiones.

| Archivo | Qué guarda |
| --- | --- |
| `AHORA.md` | Lo que pasó, con su hora: un encabezado por día y el más reciente primero. Arriba, los pendientes de los próximos días. Es tuyo: edítalo cuando quieras |
| `reportes/bitacoras/` | El histórico, un archivo por año. `tuku` copia ahí cada día que cambia y lo protege: no se edita a mano. Lo viejo sale solo de `AHORA.md`, ya guardado aquí |
| `PENDIENTES.md` | Lo que sigue abierto y cuándo vence |
| `AGENTS.md` | Cómo trabaja tu agente: su rol, los comandos que usa y sus reglas |
| `LIBRO-DE-ESTILO.md` | Cómo se escribe en el vault, con ejemplos. Arriba, quién eres; al final, los valores que `tuku` usa por defecto |
| `ambitos/` | Tus ámbitos: trabajo, casa, un cliente |
| `tuku/` | Lo de TUKU: el equipo de agentes que atiende el vault, y su código |
| `index.md` y `log.md` | Qué hay en el vault, y su historia de inicialización |

Los nombres en MAYÚSCULAS son de TUKU y los de minúsculas son tuyos.

> [!check] Qué debería pasar
> - `AHORA.md` tiene un solo registro, «Instalé Tuku», bajo el lunes 17 de agosto.
> - `reportes/bitacoras/2026.md` tiene ese mismo día copiado.
> - `ambitos/` tiene una sola carpeta, `personal`.
> - `PENDIENTES.md` no tiene filas.

Lee `AGENTS.md` y `LIBRO-DE-ESTILO.md`: en diez minutos sabes todo lo que sabe tu agente.

## Abre tu agente

Ábrelo apuntando a la carpeta `mi-vault`.

> Claude Code, agy, Antigravity o el escritorio que uses. Sirve cualquiera que pueda leer la carpeta y correr comandos.

> [!tip] Dile a tu agente
> Hola.

> [!check] Qué debería pasar
> - Te saluda y te propone la entrevista de instalación con una pregunta sobre quién eres.
> - Ningún archivo cambió.

La primera vez el agente te entrevista antes de registrar. Contesta de a una o todo junto:

> [!tip] Respóndele
> Te lo cuento todo de una vez y con eso basta. Vendo material educacional a colegios y quiero que me hables de tú. Intervén cuando algo venza o se me esté olvidando. Trabajo de lunes a viernes y despacho esos días; el sábado y el domingo descanso. Anótalo en mi libro sin más preguntas y no crees ámbitos todavía.

> [!check] Qué debería pasar
> - En `LIBRO-DE-ESTILO.md`, los capítulos `## El autor` y `## Capacidad y restricciones` cuentan lo que dijiste y ya no llevan la línea `#todo:`.
> - `ambitos/` sigue con una sola carpeta, `personal`.

Empieza a hablarle. Si hay que explicarle algo para que funcione, el vault tiene un defecto: anótalo.

Siguiente: [2. Registrar](02-registrar.md).
