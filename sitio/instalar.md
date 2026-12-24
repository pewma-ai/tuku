# Instalar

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

El agente pide permiso antes de instalar nada, crea tu vault y deja el comando `tuku`. Después abres el agente sobre la carpeta del vault y saludas. Para empezar, el [tutorial](../docs/tutorial/README.md) recorre unas semanas de trabajo en trece capítulos.

Lo que se descarga es el canal `unstable`: el estado actual de TUKU, que puede tener fallas. Está probado en macOS; Linux y Windows están sin probar.
