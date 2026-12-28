---
type: "Guide"
title: "Instalar Tuku"
description: "Guía que sigue un agente para instalar Tuku y crear el primer vault: revisar, pedir permiso, instalar y verificar."
---

# Guía del agente: instalar Tuku

Esta guía la sigues tú, el agente, con la persona presente. La página para personas es [Instalar](../instalar.md). Parte de la carpeta donde quedó `tuku-instalador/`, que trae el canal `unstable`: el estado actual de Tuku, que puede tener fallas. Dilo antes de empezar.

Antes de cada paso que instale algo, cambie el PATH o borre algo de la persona, explica qué harás y espera el sí.

## 1. Revisar

Antes de proponer nada, detecta el ambiente: sistema operativo y versión, shell en uso, arnés, y si ya hay `uv` o un `tuku` anterior.

Tuku necesita `uv`, que trae por su cuenta el Python. Si falta, investiga en su documentación vigente la mejor forma de instalarlo en ese equipo, propónla y espera el sí. Git es opcional.

Si eres Claude Code, corre también `claude --version`. Desde la 2.1.277 lees el `AGENTS.md` del vault al iniciar; con una anterior, ofrece actualizar antes de seguir.

## 2. Crear el vault

Pregunta dónde quiere su vault y sugiere un lugar según su equipo. Lo ideal es la carpeta actual, donde ya abrió su agente: el instalador la acepta con `tuku-instalador/` dentro y la configuración de la herramienta. También sirve otra carpeta, nueva o vacía. Si en las carpetas de arriba hay un `CLAUDE.md`, propón otro lugar: Claude Code leería ese y dejaría fuera el `AGENTS.md` del vault.

```bash
uv run --project tuku-instalador python -m tuku.install RUTA-DEL-VAULT
```

Deja el original en `~/.tuku/originales/` y el lanzador en `~/.tuku/bin/`.

## 3. Instalar el comando `tuku`

El instalador dejó el lanzador en `~/.tuku/bin/`. El agente investiga la mejor forma de que `tuku` responda en la terminal de la persona y en los programas que abre su arnés, incluidas las apps de escritorio, que pueden partir con otro PATH.

La respuesta depende del equipo y cambia con los años: parte del ambiente detectado, revisa cómo arma hoy su PATH y consulta la documentación vigente. Propón la opción más simple, di qué cambia y aplícala con el sí, conservando lo que la persona ya tiene configurado.

## 4. Verificar

En una terminal nueva, desde la carpeta del vault:

```bash
tuku doctor
```

Si hay un error, muéstralo tal cual y detente.

Comprueba además que `tuku` y `uv` se encuentran en un proceso limpio, como el que abre una app de escritorio, sin heredar el PATH de tu sesión. Si `tuku` apunta a otra instalación, muéstrala y ofrece quitarla.

## 5. Configurar tu arnés

El arnés es el programa en que corre el agente. Pregunta cuál usará con este vault. Cada mensaje corre un hook que cambia el período y abre lo que se repite, sin gastar modelo. Sin hook, el asistente lo hace al iniciar cada sesión.

| Arnés | Qué hacer con el hook | `runner` |
| --- | --- | --- |
| Claude Code | Nada: viene en `.claude/settings.json`. La primera vez pide confiar en la carpeta. | `claude` |
| Antigravity | Nada: viene en `.agents/hooks.json`. | `antigravity` |
| Hermes | No lee hooks del vault: copia el bloque de `.hermes/hooks.yaml` en `~/.hermes/profiles/NOMBRE/config.yaml`, con la ruta completa del vault. `NOMBRE` es la carpeta del vault, en minúsculas y con `-` en vez de espacios. La primera vez pide aprobar el comando. | `hermes` |
| Otro, como Codex | No hay hook: basta con el inicio de sesión del asistente. Termina aquí este paso. | sin trabajo automático |

### Trabajo automático del equipo

Se ofrece al terminar la primera entrevista, con el ritmo de la persona ya escrito, porque las rondas se agendan según él. Al instalar deja listo el hook y sigue en el paso 6.

Con él, el equipo hace sus rondas en sesiones aparte del mismo arnés mientras la persona conversa. Cada sesión gasta su cuota o se cobra, así que viene apagado. Explícalo y pregunta si lo quiere. Con su sí, desde la carpeta del vault:

1. Escribe en `tuku/agents/auto.toml` el `runner` de la tabla.
2. Comprueba que el arnés abre sesiones. Esto ya usa modelo:

    ```bash
    tuku agents pulse --check
    ```

3. Si respondió bien, cambia en el mismo archivo `enabled = false` por `enabled = true`.
4. Agenda las primeras rondas:

    ```bash
    tuku agents gate revisar-cadencias
    ```

5. Verifica que `tuku/agents/TAREAS.md` tenga filas y que `tuku agents pulse` diga `activado`. La primera sesión corre con el primer mensaje desde que venza una fila, en general al día siguiente. Su gasto se ve con `tuku agents usage`.

## 6. Cerrar y empezar

Borra `tuku-instalador/` sin preguntar: es tu descarga, y el vault ya trae su copia del código y de esta guía.

Sigue de inmediato en esta misma conversación: trabaja desde la carpeta del vault, lee su `AGENTS.md`, cumple su inicio de sesión y empieza la entrevista. Si el vault quedó en otra carpeta, dile al despedirte que las próximas veces abra su agente ahí.
