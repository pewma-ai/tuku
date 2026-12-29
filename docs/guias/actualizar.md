---
type: "Guide"
title: "Actualizar Tuku"
description: "Guía que sigue un agente para actualizar un vault sin perder lo que su autor cambió: comparar, pedir permiso, aplicar, fusionar y verificar."
---

# Guía del agente: actualizar Tuku

Esta guía la sigues tú, el agente, con la persona presente. La página para personas es [Actualizar](../actualizar.md). Lee la que viene en la descarga nueva (`tuku-instalador/docs/guias/actualizar.md`), no la del vault. Haz tú cada paso: a la persona no le pidas crear carpetas, cerrar programas ni correr comandos. Le pides un solo permiso, sobre el plan ya revisado y antes de escribir en el vault.

## 1. Preparar

- Corre `tuku doctor` en el vault y anota los hallazgos, para distinguir los que ya estaban.

Este camino sirve para un vault que ya trae `tuku/`. Sin esa carpeta, `tuku.update` lo rechaza: avisa y detente.

## 2. Descargar y comparar

Desde la carpeta del vault:

```bash
tuku update
```

Baja la versión publicada a `~/.tuku/descarga/`, la compara sin escribir en el vault y nombra la guía nueva: sigue esa. Trae la publicación más reciente de Tuku (canal `unstable`), que puede tener fallas. Dilo antes de seguir. La versión publicada es la única que se usa, salvo que la persona dé una carpeta o una URL: `tuku update --from ORIGEN`.

Si `tuku` no conoce `update`, crea tú una carpeta temporal fuera del vault, descarga en ella y compara desde ahí:

- macOS y Linux: `curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | sh`
- Windows: `irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex`

```bash
uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT
```

## 3. Leer la comparación

Compara cada archivo de producto en tres versiones (el original que se instaló, el vault y la descarga) sin escribir en el vault:

| Dice | Qué significa |
| --- | --- |
| `reemplaza`, `agrega`, `retira` | Cambió Tuku y el autor no: se aplica solo |
| `conserva` | Cambió el autor y Tuku no: queda como está |
| `fusionar` | Cambiaron los dos: lo resuelves con el autor |

Los archivos que creó el autor, `PIZARRA.md`, `TAREAS.md`, `APRENDIDO.md` y las bitácoras quedan fuera. Las skills con `x-tuku-origin: "user"` siempre se conservan. `doctor.py` siempre vuelve al de Tuku.

## 4. Planificar

Escribe un plan con mucho detalle en tu bitácora, comparando tú las carpetas que nombra la salida: el original instalado, el nuevo y el vault. Nombra:

- cada cambio de Tuku en cada archivo `fusionar`, uno por uno, y cómo queda con lo que el autor escribió;
- qué cambió en agentes, skills, cadencias, nombres, formatos, rutas y comandos, y qué archivo del usuario depende de lo anterior: `TAREAS.md`, `PIZARRA.md`, `BITACORA.md`, `APRENDIDO.md`, `MODELO-DE-USUARIO.md`, `auto.toml`, las bitácoras de cada agente, las skills y cadencias propias, las notas, los reportes y los enlaces que apuntan a todo ello;
- cómo se comprueba cada punto.

Haz que un subagente crítico lo revise comparando los archivos por su cuenta, sin partir de tu plan, y corrige lo que encuentre. Sin subagentes, repite tú la comparación desde los archivos antes de seguir.

## 5. Pedir permiso

Cuéntale a la persona el plan corregido con sus palabras: qué se aplica solo, qué se fusiona, qué archivos suyos se adaptan y dónde hay más de una forma razonable de hacerlo.

## 6. Aplicar

Con su sí:

```bash
tuku update --apply
```

Si descargaste en una carpeta temporal: `uv run --project tuku-instalador python -m tuku.update RUTA-DEL-VAULT --apply`.

La salida nombra la carpeta de respaldo. En `antes/` está cada archivo como estaba en el vault y en `conflictos/`, para cada uno por fusionar, `<archivo>.original` y `<archivo>.nuevo`.

## 7. Fusionar y adaptar

Cada archivo `fusionar` sigue en el vault como lo dejó el autor. Sigue tu plan, archivo por archivo: aplica **cada** cambio de Tuku (del `.original` al `.nuevo`) conservando lo que el autor cambió (del `.original` al vault). Un cambio de nombre suele venir junto con otros. Adapta después los archivos del usuario sin perder nada de lo escrito; lo que quede distinto del plan, dilo.

Sin `.nuevo`, Tuku retiró el archivo: pregunta si se borra. Sin `.original`, los dos lo crearon o no se pudo comparar: muestra las diferencias.

En `LIBRO-DE-ESTILO.md` mandan los capítulos `El autor` y `Capacidad y restricciones` y los valores de la persona; de Tuku entran las reglas nuevas.

En `tuku/pyproject.toml` la línea `version` es la del `.nuevo`. Si cambiaron las dependencias, corre `uv lock --project RUTA-DEL-VAULT/tuku`.

## 8. Verificar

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

Pide al mismo crítico que revise el vault contra los archivos, no contra tu informe: cada cambio de Tuku aplicado, cada archivo del usuario adaptado, nada perdido y lo que dices haber hecho, hecho. No cierres con errores de `doctor` que antes no estaban. Si no puedes corregir uno, muéstralo tal cual y ofrece volver atrás copiando `antes/` sobre el vault. Un aviso de `src/` modificado es esperado donde el autor tiene cambios.

## 9. Cerrar

Una falla de Tuku se arregla en su repositorio y llega con otra actualización: el `tuku/src/` del vault queda como lo entrega Tuku.

Informa en breve, con las palabras de la persona:

- la versión anterior, la nueva y dónde quedó el respaldo;
- lo que se fusionó, qué archivos suyos revisaste y cambiaste, y los archivos que dicen `conserva`, por si alguna mejora conviene proponerla a Tuku;
- dónde dudaste, qué falló y qué hiciste a mano: con eso se mejora esta guía.

Si creaste una carpeta temporal, bórrala.

Termina pidiendo abrir una sesión nueva en el vault: las conversaciones abiertas, esta incluida, siguen con las instrucciones anteriores.
