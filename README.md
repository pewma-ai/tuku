# TUKU

Sistema de gestión personal en archivos Markdown, para quien tiene varios frentes de actividad a la vez. Registra lo que el autor hace, recuerda lo que olvida y convierte eso en pendientes, alertas y reportes. Implementa la metodología MaC (Management as Code) de PEWMA.AI en su variante personal.

Qué es y para quién, con tutoriales y guías, en el sitio: **[pewma-ai.github.io/tuku](https://pewma-ai.github.io/tuku/)**.

## Instalar

La instalación la hace tu agente (Claude Code, Codex, Antigravity) siguiendo una guía. En una carpeta cualquiera, trae el instalador.

macOS y Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | sh
```

Windows (PowerShell):

```powershell
irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex
```

Luego abre tu agente en esa misma carpeta y dile:

> Sigue `tuku-instalador/docs/guias/instalar.md`

El agente pide permiso antes de instalar nada, crea tu vault y deja el comando `tuku`. Después abres el agente sobre la carpeta del vault y saludas. Para empezar, el [tutorial](docs/tutorial/README.md) recorre unas semanas de trabajo en trece capítulos.

Lo que se descarga es el canal `unstable`: el estado actual de TUKU, que puede tener fallas. Está probado en macOS; Linux y Windows están sin probar.

## Actualizar

Vuelve a traer el instalador en una carpeta fuera del vault y dile a tu agente:

> Sigue `tuku-instalador/docs/guias/actualizar.md` para actualizar mi vault en RUTA

Lo que tú cambiaste se conserva o se fusiona contigo, con respaldo previo ([guía](docs/guias/actualizar.md)).

## Cómo funciona

Son archivos Markdown y nada más: se leen con cualquier editor, viajan en un pendrive, siguen siendo legibles cuando esta herramienta ya no exista.

- El autor habla con un agente. El agente escribe con comandos `tuku`: lo que pasó, los pendientes, los frentes de trabajo y las notas.
- Los comandos son deterministas y `tuku doctor` revisa que todo quede coherente.
- El vault lleva en `tuku/` el código, los agentes, la documentación y los tests: respaldar esa carpeta respalda todo, y puedes cambiar lo que quieras.
- Todo lo que importa queda en texto plano, no en la memoria de un modelo, y el sistema entero se puede operar a mano.

## Autor

Juan Pablo Gil Ramírez — [LinkedIn](https://www.linkedin.com/in/juan-gil-r/) · [GitHub](https://github.com/jpgil) · [ORCID](https://orcid.org/0009-0003-6219-1818) · juanpablogil@gmail.com

Desarrollado por [PEWMA.AI](https://pewma.ai), laboratorio de herramientas agénticas. Producto y metodología MaC se versionan por separado.

## Licencia

Apache 2.0. Ver [LICENSE](LICENSE).
