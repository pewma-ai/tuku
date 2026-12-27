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

Con permiso, agrega `~/.tuku/bin` al PATH de la persona: en `~/.zprofile` (macOS), `~/.profile` (Linux) o la variable `Path` del usuario (Windows). En macOS y Linux la línea es:

```bash
export PATH="$HOME/.tuku/bin:$PATH"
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

## 5. Cerrar

Ofrece borrar `tuku-instalador/`. Pide a la persona que abra su agente en la carpeta del vault y salude: parte con una entrevista.
