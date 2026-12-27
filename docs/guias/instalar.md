---
type: "Guide"
title: "Instalar Tuku"
description: "Guía que sigue un agente para instalar Tuku y crear el primer vault: revisar, pedir permiso, instalar y verificar."
---

# Guía del agente: instalar Tuku

Esta guía la sigues tú, el agente, con la persona presente. La página para personas es [Instalar](../instalar.md). Parte de la carpeta donde quedó `tuku-instalador/`, que trae el canal `unstable`: el estado actual de Tuku, que puede tener fallas. Dilo antes de empezar.

Antes de cada paso que instale algo, cambie el PATH o borre algo, explica qué harás y espera el sí.

## 1. Revisar

```bash
uv --version
```

Si falta `uv`, pide permiso e instálalo:

- macOS y Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

Si eres Claude Code, corre también `claude --version`. Desde la 2.1.277 lees el `AGENTS.md` del vault al iniciar; con una anterior, ofrece actualizar antes de seguir.

`uv` trae por su cuenta el Python que Tuku necesita. Git es opcional.

## 2. Crear el vault

Pregunta dónde quiere su vault. Es una carpeta nueva o vacía, fuera de `tuku-instalador/`. Si en las carpetas de arriba hay un `CLAUDE.md`, propón otro lugar: Claude Code leería ese y dejaría fuera el `AGENTS.md` del vault.

```bash
uv run --project tuku-instalador python -m tuku.install RUTA-DEL-VAULT
```

Deja el original en `~/.tuku/originales/` y el lanzador en `~/.tuku/bin/`.

## 3. Dejar `tuku` en el PATH

Las apps de escritorio no leen los mismos archivos que la terminal, y `tuku` tiene que responder en ambas. Con permiso, agrega la ruta donde las dos la vean:

- **macOS:** en `~/.zshenv`. `~/.zprofile` solo lo lee la terminal.
- **Linux:** en `~/.profile`. Rige desde el próximo inicio de sesión.
- **Windows:** agrega `%USERPROFILE%\.tuku\bin` a la variable `Path` del usuario.

En macOS y Linux la línea es esta, que incluye la carpeta donde el instalador de `uv` lo deja:

```bash
export PATH="$HOME/.tuku/bin:$HOME/.local/bin:$PATH"
```

## 4. Verificar

En una terminal nueva:

```bash
cd RUTA-DEL-VAULT
```

```bash
tuku doctor
```

Si hay un error, muéstralo tal cual y no sigas.

En macOS, comprueba también lo que verá una app de escritorio, que parte sin el PATH de la terminal:

```bash
env -i HOME="$HOME" PATH=/usr/bin:/bin zsh -c 'command -v tuku uv'
```

Tiene que mostrar dos rutas, y la de `tuku` termina en `.tuku/bin/tuku`. Si falta la de `uv`, agrega su carpeta a la misma línea de `~/.zshenv`. Si `tuku` apunta a otro lugar, hay una instalación anterior: muéstrala y ofrece quitarla (`pipx uninstall tuku`, si vino de `pipx`).

## 5. Configurar tu arnés

El arnés es el programa en que corre el agente. Pregunta cuál usará con este vault. Cada mensaje corre un hook que cambia el período y abre lo que se repite, sin gastar modelo. Sin hook, el asistente lo hace al iniciar cada sesión.

| Arnés | Qué hacer con el hook | `runner` |
| --- | --- | --- |
| Claude Code | Nada: viene en `.claude/settings.json`. La primera vez pide confiar en la carpeta. | `claude` |
| Antigravity | Nada: viene en `.agents/hooks.json`. | `antigravity` |
| Hermes | No lee hooks del vault: copia el bloque de `.hermes/hooks.yaml` en `~/.hermes/profiles/NOMBRE/config.yaml`, con la ruta completa del vault. `NOMBRE` es la carpeta del vault, en minúsculas y con `-` en vez de espacios. La primera vez pide aprobar el comando. | `hermes` |
| Otro, como Codex | No hay hook: basta con el inicio de sesión del asistente. Termina aquí este paso. | sin trabajo automático |

### Trabajo automático del equipo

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

## 6. Cerrar

Ofrece borrar `tuku-instalador/`. Pide a la persona que abra su agente en la carpeta del vault y salude: parte con una entrevista.
