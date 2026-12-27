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

## 5. Cerrar

Ofrece borrar `tuku-instalador/`. Pide a la persona que abra su agente en la carpeta del vault y salude: parte con una entrevista.
