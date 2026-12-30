---
type: "Guide"
title: "Actualizar Tuku"
description: "Guía que sigue un agente para actualizar un vault sin perder lo que su autor cambió: comparar, pedir permiso, aplicar y revisar."
---

# Guía del agente: actualizar Tuku

Esta guía la sigues tú, el agente. La página para personas es [Actualizar](../actualizar.md). Haz tú cada paso y pide un solo permiso, antes de escribir en el vault. Es un proceso corto: sin plan escrito ni subagentes.

## 1. Comparar

Desde la carpeta del vault:

```bash
tuku doctor
```

```bash
tuku update
```

`doctor` deja a la vista lo que ya estaba mal. `update` baja Tuku, lo compara sin escribir en el vault y nombra la guía de la versión nueva: sigue esa. El canal (`update_channel` del libro) y el origen (`--from`) los decide la persona.

Este camino sirve para un vault que ya trae `tuku/`. Sin esa carpeta, avisa y detente.

Si `tuku` no conoce `update`, crea tú una carpeta temporal fuera del vault, descarga en ella y compara desde ahí:

- macOS y Linux: `curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/main/instalar/instalar.sh | sh`
- Windows: `irm https://raw.githubusercontent.com/pewma-ai/tuku/main/instalar/instalar.ps1 | iex`

```bash
uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT
```

## 2. Pedir permiso

Dile en pocas líneas qué cambia. `reemplaza`, `agrega` y `retira` se aplican solos; `conserva` queda como está; `fusionar` es lo que cambiaron Tuku y la persona, y lo resuelves tú. Agrega que al final se abre una sesión breve del arnés para probar el pulse, que gasta un poco de su cuota. Pregunta solo si hay algo de la persona que decidir.

## 3. Aplicar

Con su sí:

```bash
tuku update --apply
```

Si descargaste en una carpeta temporal: `uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT --apply`.

La salida nombra la carpeta de respaldo: en `antes/` está cada archivo como estaba y en `conflictos/`, para cada uno por fusionar, `<archivo>.original` y `<archivo>.nuevo`.

## 4. Fusionar

En cada archivo `fusionar`, lleva al vault lo que cambió Tuku (del `.original` al `.nuevo`) y conserva lo que escribió la persona. En `LIBRO-DE-ESTILO.md` mandan sus capítulos `El autor` y `Capacidad y restricciones` y sus valores. En `tuku/pyproject.toml` la línea `version` es la del `.nuevo`. Si Tuku retiró un archivo, pregunta si se borra.

## 5. Revisar y cerrar

```bash
tuku doctor
```

Corrige los errores nuevos; si no puedes, muéstralo y ofrece volver atrás copiando `antes/` sobre el vault. El `tuku/src/` del vault queda como lo entrega Tuku.

Comprueba que el pulse sigue funcionando con la versión nueva, salvo que `tuku/agents/auto.toml` diga `hook = false`:

```bash
tuku agents pulse --check
```

Abre una sesión breve del `runner` de ese archivo, que tiene que ser tu arnés. Si falla, arréglalo como dice «Configurar tu arnés» de la [guía de instalar](instalar.md#configurar-tu-arnés) y repite hasta que pase.

Al final vuelve a leer el vault, para seguir con lo que la versión nueva escribe:

```bash
tuku context
```

Informa en tres líneas: versión anterior y nueva, qué fusionaste y dónde quedó el respaldo. Borra la carpeta temporal si la creaste, y pide abrir una sesión nueva en el vault.
