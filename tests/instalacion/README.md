# Simulación de instalación y entrevista

[`simular.py`](simular.py) enfrenta dos agentes: una persona inventada en el momento y Tuku, que la instala y la entrevista según la [guía](../../docs/guias/instalar.md) y la skill [`entrevista`](../../template/vanilla/tuku/agents/asistente/skills/entrevista/SKILL.md). La intención del autor está en la cabecera del script. **Gasta tokens: se corre solo cuando el autor lo pide.**

```bash
uv run python tests/instalacion/simular.py correr
```

| Papel | Modelo | Qué ve |
|---|---|---|
| Persona | Sonnet 5.6, `medium` | Su biografía y lo que Tuku le escribe |
| Tuku | Sonnet 5.5, `low` | El instalador y el vault |
| Juez de usabilidad | Sonnet 5.6, `medium` | La persona y la conversación |
| Lector | Sonnet 5.6, `medium` | Las instrucciones probadas, el `HOME` y la conversación |

El test sigue las instrucciones de la versión que prueba, sin copiarlas: la frase de partida sale de [`docs/instalar.md`](../../docs/instalar.md), el instalador descarga esa versión con `TUKU_ORIGEN` y el lector deduce de ella qué debió quedar. El script de descarga (`instalar/`) es siempre el publicado.

Los perfiles y rasgos que se sortean están en [`personas.py`](personas.py). `--perfil` fija el perfil, `--semilla` repite un sorteo (la biografía y la conversación vuelven a generarse) y `--publicado` prueba lo que está en `devel` en vez del código local. `TUKU_ACTOR_MODELO` y `TUKU_AGENTE_MODELO` cambian los modelos.

Cada corrida deja en una carpeta temporal `persona.json`, `conversacion.md`, el `HOME` de prueba e `informe.md`: veredicto del lector y del juez (CUMPLE, PARCIAL o ERROR) y la opinión de la persona. Sale con código 2 si hay un ERROR.

## Sesión de `claude`

Tuku corre con un `HOME` temporal, así que necesita `CLAUDE_CODE_OAUTH_TOKEN` (se obtiene una vez con `claude setup-token`) o `ANTHROPIC_API_KEY`. La persona y el juez usan tu sesión normal. En macOS, un sandbox impide a Tuku escribir en tu carpeta personal. Córrelo desde una terminal: un `claude` lanzado desde una app de Claude no tiene sesión.
