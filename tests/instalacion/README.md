# Simulación de instalación y entrevista

[`simular.py`](simular.py) hace de Marcela, profesora de música: un agente real (Claude, Sonnet 5.6 en `low`) sigue la [guía de instalación](../../docs/guias/instalar.md) y la [entrevista](../../template/vanilla/tuku/agents/asistente/skills/entrevista/SKILL.md), y al final se revisa el vault. **Gasta tokens: se corre solo cuando el autor lo pide.**

```bash
uv run python tests/instalacion/simular.py correr
```

Instala el código local; con `--publicado`, lo que está en `devel`. Muestra cada mensaje, lo guarda en `conversacion.md` y termina con CUMPLE, PARCIAL o ERROR por chequeo (código 2 si hay un ERROR).

`claude` corre con un `HOME` temporal, así que no usa tu sesión: define `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`) o `ANTHROPIC_API_KEY`. En macOS, un sandbox le impide escribir en tu carpeta personal. `TUKU_AGENTE_MODELO` y `TUKU_AGENTE_ESFUERZO` cambian modelo y esfuerzo.

## Paso a paso

El guion responde en orden fijo y supone un solo permiso. Si el agente pregunta otra cosa, conversa a mano:

```bash
uv run python tests/instalacion/simular.py iniciar
```

```bash
uv run python tests/instalacion/simular.py responder CARPETA "Sí, hazlo así."
```

```bash
uv run python tests/instalacion/simular.py revisar CARPETA
```

## Dentro de una app de Claude

Un `claude` lanzado desde la app no tiene sesión y, sin token, el script se detiene. Un agente puede simular con un subagente Sonnet en `low`: le entrega el primer mensaje, un `HOME` temporal para todos sus comandos y la orden de no escribir fuera de él, le responde con el guion de `SCRIPT` y revisa el resultado con `revisar`.
