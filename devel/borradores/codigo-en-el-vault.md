---
type: "Design"
title: "El código de TUKU dentro del vault"
description: "Plan para que cada vault lleve su código, sus agentes, sus docs y sus tests en tuku/, con instalación y actualización hechas por un agente."
status: "borrador"
progress: 20
Created: "2026-12-24"
Updated: "2026-12-24"
origin: "conversación del autor del 2026-12-24"
next: "resolver las decisiones abiertas y acordar el orden de implementación"
related: ["buenas-practicas-python.md", "agentes.md", "tuku-jpgil.md", "../../docs/principios.md", "../../src/tuku/init.py"]
---

# El código de TUKU dentro del vault

## Qué se busca

- **Un solo respaldo:** copiar la carpeta del vault se lleva los datos y los scripts.
- **Libertad del autor:** modifica sus scripts.
- **Distribución simple:** parado en un directorio, un `curl` trae el instalador para Windows, Linux o macOS.

## Decisiones del autor

- El código vive en el vault, en `tuku/`, con `src/`, `agents/`, `docs/` y `tests/`.
- `agents/` sale de la raíz y pasa a `tuku/agents/`, para limpiar los directorios.
- Instala un agente, que pide permiso para instalar lo que falte, como `uv` o PowerShell.
- Actualiza un agente, que lee GitHub, sigue una guía y decide cómo traer el código nuevo.
- Git es opcional para el usuario.
- El original de TUKU se guarda en `~/.tuku`, fuera del vault. Es un concepto que se puede retirar.
- Un lanzador `tuku` en el PATH ejecuta el código del vault en que se está.
- Se descargan `src/`, `agents/`, `docs/` y `tests/`. `corpus/` y `devel/` quedan en el repositorio.
- `tuku/docs/` trae tutoriales y guías.
- Los tests que se descargan son mínimos: comprueban que las relaciones siguen en pie. Hoy son los de desarrollo y después habrá una versión reducida.
- `tuku doctor` ubica la raíz del vault y aplica a `tuku/` reglas propias, que se infieren. Por ejemplo, un `src/` distinto del original de `~/.tuku` está modificado.
- `tuku doctor` nunca se modifica, y exige que se corran los tests. Si detecta que su propio hash cambió, falla con ese error.
- El template se trae desde la misma ubicación que entrega el `curl`, como paso de las instrucciones de instalación.
- El [`docs/`](../../docs/README.md) del repositorio se actualiza al terminar.

`pydantic` queda fuera de este plan por ahora. Las [buenas prácticas de Python](buenas-practicas-python.md) quedan pendientes para otra sesión.

## Propuesta del agente

Lo que sigue está por ratificar.

### El vault

```
mi-vault/
  AGENTS.md  LIBRO-DE-ESTILO.md  AHORA.md  PENDIENTES.md
  ambitos/  notas/  bitacoras/  reportes/
  tuku/
    src/        el código
    agents/     reglas y skills, más PIZARRA.md, TAREAS.md, APRENDIDO.md y bitácoras
    docs/       tutoriales y guías de instalación, actualización y uso
    tests/      pruebas mínimas
```

El `AGENTS.md` de la raíz se queda ahí, porque es donde lo busca el agente.

### Producto y datos

TUKU lleva la lista de los archivos que entregó, con su versión y el hash de cada uno. La actualización toca solo esos archivos. Todo lo demás en el vault es del autor, incluidos `PIZARRA.md`, las bitácoras de los agentes y sus scripts nuevos.

### El original

`~/.tuku/<versión>/` guarda cada versión entregada, y la comparten los vaults de la máquina. El doctor compara contra ella su propio hash y el de `src/`. El vault anota su versión, así que en otro computador el agente la vuelve a descargar.

### Instalar

1. El `curl` baja el instalador y su guía.
2. El agente revisa qué falta, pide permiso e instala.
3. Trae el template desde la misma ubicación y crea el vault.
4. Deja `~/.tuku` y el lanzador en el PATH.

El lanzador sube desde la carpeta actual hasta encontrar `tuku/src/`, como hace `git` con `.git`, y ejecuta ese código. El entorno virtual queda fuera del vault, porque depende de cada sistema operativo.

### Actualizar

El agente baja un tag publicado y compara tres cosas: el original anterior, el archivo del vault y el original nuevo.

| Archivo del vault | Qué pasa |
| --- | --- |
| Intacto | Se reemplaza o se retira según la versión nueva |
| Modificado por el autor, sin cambios en TUKU | Se conserva |
| Modificado por los dos | El agente fusiona y le muestra el resultado al autor |
| Creado por el autor | Se conserva |

Antes de escribir, el agente copia `tuku/` en `~/.tuku` para poder volver atrás. Al terminar corre `tuku doctor`, que exige los tests. La guía se lee del tag, porque el agente ejecuta lo que descarga.

## Qué cambia en el repositorio

- **Rutas `agents/`:** [`agentic_core.py`](../../src/tuku/agentic_core.py), [`agentic.py`](../../src/tuku/agentic.py), [`learned_core.py`](../../src/tuku/learned_core.py), [`cadence.py`](../../src/tuku/cadence.py), [`index.py`](../../src/tuku/index.py), el template, los tutoriales y los tests. Los enlaces relativos de las skills ganan un nivel.
- **Recorridos del vault:** [`note.py`](../../src/tuku/note.py), [`scope.py`](../../src/tuku/scope.py) y [`doctor.py`](../../src/tuku/doctor.py) leen todos los `.md`, así que deben saber qué hacer con los de `tuku/`.
- **Instalación:** [`init.py`](../../src/tuku/init.py), [`_pack.py`](../../src/tuku/_pack.py) y [`setup.py`](../../setup.py) dejan de empaquetar el template dentro del wheel.
- **Dependencias:** Python 3.14 y `PyYAML` pesan en una instalación en tres sistemas.
- **Tests:** varios leen [`template/`](../../template/README.md) y [`spec/tuku.md`](../../spec/tuku.md), así que la versión reducida se diseña para correr dentro de un vault.
- **`docs/`:** el [principio 5](../../docs/principios.md) pone el código fuera del vault y se reescribe. También cambian el brief y los tutoriales.
- **`tuku-jpgil`:** se migra moviendo `agents/` a `tuku/agents/`.

## Decisiones abiertas

Están en la [lista única](README.md#decisiones-abiertas).
