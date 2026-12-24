---
type: "Guide"
title: "Actualizar TUKU"
description: "Guía que sigue un agente para actualizar un vault sin perder lo que su autor cambió: comparar, pedir permiso, aplicar, fusionar y verificar."
---

# Actualizar TUKU

Esta guía la sigues tú, el agente, con la persona presente. Lee la que viene en la descarga nueva (`tuku-instalador/docs/guias/actualizar.md`), no la del vault. Antes de escribir en el vault, explica qué cambiará y espera el sí.

## 1. Preparar

- Pide que cierren Obsidian, otros editores y los demás agentes del vault: nadie más escribe mientras actualizas.
- Corre `tuku doctor` en el vault y anota los hallazgos, para distinguir los que ya estaban.
- Ofrece una copia completa del vault junto a él. El respaldo del paso 4 guarda solo lo que cambia.

Este camino sirve para un vault que ya trae `tuku/`. Sin esa carpeta, `tuku.update` lo rechaza: avisa y detente.

## 2. Descargar

En una carpeta fuera del vault:

- macOS y Linux: `curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | sh`
- Windows: `irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex`

Deja `tuku-instalador/` con el canal `unstable`: el estado actual de TUKU, que puede tener fallas. Dilo antes de seguir.

## 3. Comparar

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

## 4. Aplicar

Con su sí:

```bash
uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT --aplicar
```

La salida nombra la carpeta de respaldo. En `antes/` está cada archivo como estaba en el vault y en `conflictos/`, para cada uno por fusionar, `<archivo>.original` y `<archivo>.nuevo`.

## 5. Fusionar

Cada archivo `fusionar` sigue en el vault como lo dejó el autor. Uno por uno:

1. Mira qué cambió el autor (del `.original` al vault) y qué cambió TUKU (del `.original` al `.nuevo`).
2. Propón el resultado: lo nuevo de TUKU conservando la intención del autor. Si los dos cambian lo mismo, pregunta cuál vale.
3. Escribe con su sí.

Sin `.nuevo`, TUKU retiró el archivo: pregunta si se borra. Sin `.original`, los dos lo crearon o no se pudo comparar: muestra las diferencias.

En `LIBRO-DE-ESTILO.md` mandan los capítulos `El autor` y `Capacidad y restricciones` y los valores de la persona; de TUKU entran las reglas nuevas.

En `tuku/pyproject.toml` la línea `version` es la del `.nuevo`. Si cambiaron las dependencias, corre `uv lock --project RUTA-DEL-VAULT/tuku`.

## 6. Verificar

```bash
cd RUTA-DEL-VAULT
```

```bash
tuku doctor
```

```bash
tuku doctor src
```

```bash
tuku doctor tests
```

Si hay un error nuevo, muéstralo tal cual y ofrece volver atrás copiando `antes/` sobre el vault. Un aviso de `src/` modificado es esperado donde el autor tiene cambios.

## 7. Cerrar

Una falla de TUKU se arregla en su repositorio y llega con otra actualización: el `tuku/src/` del vault queda como lo entrega TUKU.

Informa en breve, con las palabras de la persona:

- la versión anterior, la nueva y dónde quedó el respaldo;
- lo que se fusionó y los archivos que dicen `conserva`, por si alguna mejora conviene proponerla a TUKU;
- dónde dudaste, qué comando falló y qué hiciste a mano que un comando podría hacer. Con eso se mejora esta guía.

Ofrece borrar `tuku-instalador/`.
