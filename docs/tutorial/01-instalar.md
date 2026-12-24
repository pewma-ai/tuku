# 1. Instalar

> Qué quedó en disco, qué es tuyo y qué es de TUKU.

Necesitas [`uv`](https://docs.astral.sh/uv/) y `git`. Trae TUKU y crea tu primer vault:

```bash
git clone --branch devel https://github.com/pewma-ai/tuku.git
```

```bash
uv run --project tuku python -m tuku.install mi-vault
```

Es el primero de los dos comandos que corres tú. Crea una carpeta, el **vault**, con todo lo que TUKU necesita para empezar, y deja el comando `tuku` en `~/.tuku/bin`: agrega esa carpeta a tu PATH. No pide configurar nada.

## Mira la carpeta

Todo son archivos de texto y cualquier programa los lee. Para mirarlos conviene [Obsidian](https://obsidian.md): muestra los recuadros de pendientes y lo que una página trae de otra.

| Archivo | Qué guarda |
| --- | --- |
| `AHORA.md` | Lo que pasó, con su hora: un encabezado por día y el más reciente primero. Arriba, los pendientes de los próximos días. Es tuyo: edítalo cuando quieras |
| `bitacoras/` | El histórico, un archivo por año. `tuku` copia ahí cada día que cambia y lo protege: no se edita a mano. Lo viejo sale solo de `AHORA.md`, ya guardado aquí |
| `PENDIENTES.md` | Lo que sigue abierto y cuándo vence |
| `AGENTS.md` | Cómo trabaja tu agente: su rol, los comandos que usa y sus reglas |
| `LIBRO-DE-ESTILO.md` | Cómo se escribe en el vault, con ejemplos. Arriba, quién eres; al final, los valores que `tuku` usa por defecto |
| `ambitos/` | Tus ámbitos: trabajo, casa, un cliente |
| `tuku/` | Lo de TUKU: el equipo de agentes que atiende el vault, y su código |
| `index.md` y `log.md` | Qué hay en el vault, y su historia de inicialización |

Los nombres en MAYÚSCULAS son de TUKU y los de minúsculas son tuyos.

> [!check] Qué debería pasar
> - `AHORA.md` tiene un solo registro, «Instalé Tuku», bajo el lunes 17 de agosto.
> - `bitacoras/2026.md` tiene ese mismo día copiado.
> - `ambitos/` tiene una sola carpeta, `personal`.
> - `PENDIENTES.md` no tiene filas.

Abre `AGENTS.md` y `LIBRO-DE-ESTILO.md` y léelos: en diez minutos sabes todo lo que tu agente sabe, porque el vault no guarda otras instrucciones.

## Abre tu agente

Ábrelo apuntando a la carpeta `mi-vault`.

> Claude Code, agy, Antigravity o el escritorio que uses. Sirve cualquiera que pueda leer la carpeta y correr comandos.

> [!tip] Dile a tu agente
> Hola.

> [!check] Qué debería pasar
> - Te saluda y te propone la entrevista de instalación con una pregunta sobre quién eres.
> - Ningún archivo cambió.

La primera vez, el libro de estilo no sabe quién eres y el agente te entrevista antes de registrar nada. Puedes contestar de a una o contarlo todo de una vez:

> [!tip] Respóndele
> Te lo cuento todo de una vez y con eso basta. Vendo material educacional a colegios y quiero que me hables de tú. Intervén cuando algo venza o se me esté olvidando. Trabajo de lunes a viernes y despacho esos días; el sábado y el domingo descanso. Anótalo en mi libro sin más preguntas y no crees ámbitos todavía.

> [!check] Qué debería pasar
> - En `LIBRO-DE-ESTILO.md`, los capítulos `## El autor` y `## Capacidad y restricciones` cuentan lo que dijiste y ya no llevan la línea `#todo:`.
> - `ambitos/` sigue con una sola carpeta, `personal`.

Empieza a hablarle. Si necesitas explicarle algo para que funcione, el vault tiene un defecto: anótalo.

Siguiente: [2. Registrar](02-registrar.md).
