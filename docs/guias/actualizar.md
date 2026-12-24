---
type: "Guide"
title: "Actualizar TUKU"
description: "Guía que sigue un agente para actualizar un vault sin perder lo que su autor cambió: comparar, pedir permiso, aplicar, fusionar y verificar."
---

# Actualizar TUKU

Esta guía la sigues tú, el agente, con la persona presente. Lee la que viene en la descarga nueva (`tuku-instalador/docs/guias/actualizar.md`), no la del vault. Antes de escribir en el vault, explica qué cambiará y espera el sí.

## 1. Descargar

En una carpeta fuera del vault:

- macOS y Linux: `curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | sh`
- Windows: `irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex`

Deja `tuku-instalador/` con el canal `unstable`: el estado actual de TUKU, que puede tener fallas. Dilo antes de seguir.

## 2. Comparar

```bash
uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT
```

Compara cada archivo de producto en tres versiones (el original que se instaló, el vault y la descarga) sin escribir en el vault:

| Dice | Qué significa |
| --- | --- |
| `reemplaza`, `agrega`, `retira` | Cambió TUKU y el autor no: se aplica solo |
| `conserva` | Cambió el autor y TUKU no: queda como está |
| `fusionar` | Cambiaron los dos: lo resuelves con el autor |

Los archivos que creó el autor, `PIZARRA.md`, `TAREAS.md`, `APRENDIDO.md` y las bitácoras quedan fuera. `doctor.py` siempre vuelve al de TUKU.

Cuéntale a la persona el resumen con sus palabras.

## 3. Aplicar

Con su sí:

```bash
uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT --aplicar
```

La salida nombra la carpeta de respaldo. En `antes/` está cada archivo como estaba en el vault y en `conflictos/`, para cada uno por fusionar, `<archivo>.original` y `<archivo>.nuevo`.

## 4. Fusionar

Cada archivo `fusionar` sigue en el vault como lo dejó el autor. Uno por uno:

1. Mira qué cambió el autor (del `.original` al vault) y qué cambió TUKU (del `.original` al `.nuevo`).
2. Propón el resultado: lo nuevo de TUKU conservando la intención del autor. Si los dos cambian lo mismo, pregunta cuál vale.
3. Escribe con su sí.

Sin `.nuevo`, TUKU retiró el archivo: pregunta si se borra. Sin `.original`, los dos lo crearon o no se pudo comparar: muestra las diferencias.

En `tuku/pyproject.toml` la línea `version` es la del `.nuevo`. Si cambiaron las dependencias, corre `uv lock --project RUTA-DEL-VAULT/tuku`.

## 5. Verificar

```bash
cd RUTA-DEL-VAULT
```

```bash
tuku doctor
```

Si hay un error, muéstralo tal cual y ofrece volver atrás copiando `antes/` sobre el vault. Un aviso de `src/` modificado es esperado donde el autor tiene cambios.

Al terminar, ofrece borrar `tuku-instalador/`.
