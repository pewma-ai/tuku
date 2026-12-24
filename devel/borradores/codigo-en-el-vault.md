---
type: "Design"
title: "El código de TUKU dentro del vault"
description: "Plan para que cada vault lleve su código, sus agentes, sus docs y sus tests en tuku/, con instalación y actualización hechas por un agente."
status: "borrador"
progress: 95
Created: "2026-12-24"
Updated: "2026-12-24"
origin: "conversación del autor del 2026-12-24"
next: "probar Linux, Windows y las guías con un agente nuevo"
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
- El original de TUKU se guarda en `~/.tuku`, fuera del vault. Es la referencia para saber qué se modificó.
- Un lanzador `tuku` en el PATH ejecuta el código del vault en que se está.
- Se descargan `src/`, `agents/`, `docs/` y `tests/`. `corpus/` y `devel/` quedan en el repositorio.
- `tuku/docs/` trae tutoriales y guías.
- Los tests que se descargan son mínimos: comprueban que las relaciones siguen en pie. Hoy son los de desarrollo y después habrá una versión reducida.
- `tuku doctor` ubica la raíz del vault y aplica a `tuku/` reglas propias, que se infieren. Por ejemplo, un `src/` distinto del original de `~/.tuku` está modificado.
- `tuku doctor` nunca se modifica, y exige que se corran los tests. Si detecta que su propio hash cambió, falla con ese error.
- El template se trae desde la misma ubicación que entrega el `curl`, como paso de las instrucciones de instalación.
- `PIZARRA.md`, `TAREAS.md`, `APRENDIDO.md` y las bitácoras quedan en `tuku/agents/`, junto a las reglas.
- Lo modificado se detecta comparando directamente con el original de `~/.tuku`.
- Si un archivo cambió en el vault y en TUKU, el agente fusiona, pregunta y verifica con los tests y `tuku doctor`.
- El instalador usa `uv`, que crea el entorno de Python. `PyYAML` se conserva.
- El entorno de Python queda fuera del vault, en `~/.tuku/`, y el vault lleva un `.gitignore` como respaldo.
- Varios TUKU conviven en `~/.tuku/`: los originales por versión y un entorno por vault.
- Antes de actualizar `tuku-jpgil`, el tutorial corto pasa con Sonnet en esfuerzo bajo.
- El repositorio de desarrollo conserva `src/`, `template/` y `tests/`; un paso de empaquetado arma `tuku/`.
- `AGENTS.md`, `LIBRO-DE-ESTILO.md` y los `AGENTS.md` de `ambitos/` y `notas/` se actualizan con la misma regla que `tuku/`.
- Antes de actualizar, el agente copia en `~/.tuku/` lo que va a cambiar.
- Otro vault se crea repitiendo la instalación (`curl` y agente); `tuku init` desaparece como comando.
- `spec/` queda en el repositorio.
- El [`docs/`](../../docs/README.md) del repositorio se actualiza al terminar.
- Hay dos canales: `unstable`, el estado actual de la rama `devel`, desde ya; `stable`, un tag y un paquete por versión, cuando se llegue a la primera.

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
    pyproject.toml  uv.lock
```

El `AGENTS.md` de la raíz se queda ahí, porque es donde lo busca el agente.

### Producto y datos

La actualización toca solo los archivos que están en el original, los de `tuku/` y las reglas de la raíz. Todo lo demás en el vault es del autor, incluidos `PIZARRA.md`, las bitácoras de los agentes y sus scripts nuevos.

### El original

```
~/.tuku/
  originales/<versión>/              compartido por los vaults de esa versión
  entornos/<nombre>-<huella>/        uno por vault; la huella sale de su ruta
```

`originales/` guarda cada versión entregada. El doctor compara contra ella su propio hash y el de `src/`. El vault anota su versión, así que en otro computador el agente la vuelve a descargar.

### Instalar

1. El `curl` baja el instalador, que trae el código del canal y su guía. En `unstable` es la copia de `devel`, sin git, y cada contenido queda como una versión propia (`0.0.0+h<hash>`).
2. El agente revisa qué falta, pide permiso e instala.
3. Trae el template desde la misma ubicación y crea el vault.
4. Deja `~/.tuku` y el lanzador en el PATH.

El lanzador sube desde la carpeta actual hasta encontrar `tuku/src/`, como hace `git` con `.git`, y ejecuta ese código.

### El entorno de Python

Un entorno virtual tiene rutas absolutas y binarios de un sistema operativo, así que se queda en la máquina:

- El lanzador crea uno por vault en `~/.tuku/entornos/` (`UV_PROJECT_ENVIRONMENT`), así una librería que el autor agrega en un vault queda solo ahí. Si el vault se mueve, se reconstruye uno nuevo y el anterior se puede borrar. El lanzador manda ahí también las cachés de Python y de los tests.
- El vault lleva solo `pyproject.toml` y `uv.lock`, con los que `uv` lo reconstruye en otro computador. La primera vez necesita red.
- El template trae un `.gitignore` con `.venv/`, `__pycache__/` y `.pytest_cache/`, como red de seguridad. Sirve a git, y los scripts de sincronización del autor lo pueden leer con `rsync --filter=':- .gitignore'`.

### Actualizar

El agente baja la versión nueva del canal (la copia de `devel` en `unstable`, un tag en `stable`) y compara tres cosas: el original anterior, el archivo del vault y el original nuevo.

| Archivo del vault | Qué pasa |
| --- | --- |
| Intacto | Se reemplaza o se retira según la versión nueva |
| Modificado por el autor, sin cambios en TUKU | Se conserva |
| Modificado por los dos | El agente fusiona, pregunta y verifica |
| Creado por el autor | Se conserva |

Antes de escribir, el agente copia en `~/.tuku/` lo que va a cambiar. Al terminar corre `tuku doctor`, que exige los tests. La guía se lee de esa misma descarga, porque el agente ejecuta lo que descarga.

## Qué cambia en el repositorio

- **Rutas `agents/`:** [`agentic_core.py`](../../src/tuku/agentic_core.py), [`agentic.py`](../../src/tuku/agentic.py), [`learned_core.py`](../../src/tuku/learned_core.py), [`cadence.py`](../../src/tuku/cadence.py), [`index.py`](../../src/tuku/index.py), el template, los tutoriales y los tests. Los enlaces relativos de las skills ganan un nivel.
- **Recorridos del vault:** [`note.py`](../../src/tuku/note.py), [`scope.py`](../../src/tuku/scope.py) y [`doctor.py`](../../src/tuku/doctor.py) leen todos los `.md`, así que deben saber qué hacer con los de `tuku/`.
- **Instalación:** [`init.py`](../../src/tuku/init.py), [`_pack.py`](../../src/tuku/_pack.py) y [`setup.py`](../../setup.py) dejan de empaquetar el template dentro del wheel.
- **Dependencias:** Python 3.14 y `PyYAML` llegan con `uv` en los tres sistemas.
- **Tests:** varios leen [`template/`](../../template/README.md) y [`spec/tuku.md`](../../spec/tuku.md), así que la versión reducida se diseña para correr dentro de un vault.
- **`docs/`:** el [principio 5](../../docs/principios.md) pone el código fuera del vault y se reescribe. También cambian el brief y los tutoriales.
- **`tuku-jpgil`:** se migra moviendo `agents/` a `tuku/agents/`.

## Plan de implementación

Para una sesión nueva: leer [`DEVEL.md`](../../DEVEL.md), este documento y las [decisiones abiertas](README.md#decisiones-abiertas). Cada fase termina con `uv run ruff check .`, `uv run python tests/tipos.py` y `uv run pytest --unittests` en verde, y con un commit. El único tutorial con agente del plan es el de la fase 9.

### Antes de empezar

- [x] El autor trajo a este repositorio los cambios de `tuku-jpgil` (`0acf52c`, `3659114`).

### Fase 0: decidir con el autor

- [x] Forma del repositorio: conserva `src/`, `template/` y `tests/`, y un paso de empaquetado arma `tuku/`.
- [x] Archivos de la raíz: se actualizan con la misma regla que `tuku/`.
- [x] Respaldo antes de actualizar: copia en `~/.tuku/` de lo que va a cambiar.
- [x] Otro vault: se repite la instalación y `tuku init` desaparece como comando.
- [x] `spec/`: queda en el repositorio.

### Fase 1: `agents/` pasa a `tuku/agents/`

Si el `tuku` de la máquina está instalado en modo editable desde este repositorio ([entorno](../entorno-devel.md#instalación-de-tuku)), estas rutas dejan de calzar con `tuku-jpgil` apenas se cambian. Trabajar en otra rama y volver a `devel` en la fase 10.

- [x] Cambiar las rutas en [`agentic_core.py`](../../src/tuku/agentic_core.py), [`agentic.py`](../../src/tuku/agentic.py), [`learned_core.py`](../../src/tuku/learned_core.py), [`cadence.py`](../../src/tuku/cadence.py), [`index.py`](../../src/tuku/index.py) y el resto de lo que salga al buscar `agents/`.
- [x] Mover `template/vanilla/agents/` a `template/vanilla/tuku/agents/` y corregir los enlaces relativos de reglas y skills.
- [x] Actualizar los tests. Listo cuando `tuku init` deja la raíz sin `agents/` y `tuku doctor` pasa.

### Fase 2: `tuku/` queda fuera del contenido del vault

- [x] [`note.py`](../../src/tuku/note.py), [`scope.py`](../../src/tuku/scope.py) y [`doctor.py`](../../src/tuku/doctor.py) distinguen los `.md` de `tuku/` de los del autor. Listo cuando un enlace o nota de `tuku/docs/` no genera hallazgos ni aparece como nota.

### Fase 3: armar `tuku/`

- [x] El empaquetado produce `tuku/` con `src/`, `agents/`, `docs/`, `tests/`, `pyproject.toml` y `uv.lock`, sin `corpus/` ni `devel/`.
- [x] Versión fija en un archivo de `tuku/`: hoy la calcula `setuptools_scm` desde git, que el vault puede no tener.
- [x] `.gitignore` en el template con `.venv/`, `__pycache__/` y `.pytest_cache/`.

Lo arma `uv run python -m tuku._dist DESTINO` ([`_dist.py`](../../src/tuku/_dist.py)): el template más `tuku/`, con la versión en `tuku/pyproject.toml`. Los tests del vault salen de [`tests/vault/`](../../tests/vault/).

### Fase 4: lanzador y `~/.tuku/`

- [x] Lanzador mínimo: busca `tuku/src/` hacia arriba y ejecuta con `uv`, con el entorno en `~/.tuku/entornos/<nombre>-<huella>/` y las cachés fuera del vault.
- [x] `~/.tuku/originales/<versión>/` con `tuku/` y el template.
- [x] Retirar `tuku init` como comando: la instalación crea el vault desde el original. Su lógica en [`init.py`](../../src/tuku/init.py) queda para la instalación y los tests, y se revisan el tutorial y la regeneración de los vaults de simulación ([`DEVEL.md`](../../DEVEL.md#vaults-de-simulación)).
- [x] Listo cuando dos vaults con versiones distintas funcionan en la misma máquina y ninguno gana archivos de entorno.

La instalación es [`install.py`](../../src/tuku/install.py) y el lanzador [`launcher.py`](../../src/tuku/launcher.py). Desaparecen `_pack.py` y `setup.py`: el wheel ya no lleva el template. Falta poner `~/.tuku/bin/` en el PATH, que lo hace el agente instalador (fase 7).

### Fase 5: doctor

- [x] Compara `tuku/src/` con el original e informa lo modificado.
- [x] Falla con un error propio si cambió el hash del doctor.
- [x] Exige que se corran los tests.
- [x] Sin el original, dice qué versión falta y cómo recuperarla.

Son los temas `src` y `tests` de [`doctor.py`](../../src/tuku/doctor.py). Lo modificado es un aviso; faltar el original, un doctor distinto o tests en rojo son error. El lanzador pasa la raíz del vault (`TUKU_VAULT`), así que los comandos valen desde una subcarpeta.

### Fase 6: tests reducidos

- [x] Elegir las pruebas mínimas que comprueban las relaciones y corren dentro de un vault, sin `template/`, `spec/`, `corpus/` ni `devel/` del repositorio.

Son los de [`tests/vault/`](../../tests/vault/test_relations.py): sobre un vault desechable sembrado del original, registro y bitácora, pendiente y sus vistas, renombrar un ámbito sin romper enlaces, y `regenerate` idempotente. Corren también en este repositorio.

### Fase 7: instalar desde `unstable`

- [x] Instaladores para macOS y Linux (`curl … | sh`) y Windows (PowerShell).
- [x] Guía que sigue el agente: revisa, pide permiso, instala `uv`, trae el template y crea el vault.
- [x] Probar la descarga desde GitHub en macOS.
- [ ] Probar Linux, Windows y la guía seguida por un agente.

Son [`instalar.sh`](../../instalar/instalar.sh), [`instalar.ps1`](../../instalar/instalar.ps1) y la [guía](../../docs/guias/instalar.md). Probado en macOS de punta a punta desde GitHub.

El paquete por versión con su tag (canal `stable`) queda para cuando exista la primera versión, y no bloquea las fases siguientes.

### Fase 8: actualizar

- [x] Guía del agente con la tabla de [Actualizar](#actualizar): fusiona, pregunta y verifica con los tests y `tuku doctor`.
- [x] Prueba con un vault que tenga un archivo modificado por los dos lados.

La comparación la hace [`update.py`](../../src/tuku/update.py) (`python -m tuku.update VAULT [--aplicar]`) y la [guía](../../docs/guias/actualizar.md) dice cómo se fusiona. La prueba la siguió la misma sesión que la escribió: falta que la siga un agente nuevo.

### Fase 9: pasar el tutorial corto

- [x] Adaptar [`docs/tutorial/`](../../docs/tutorial/README.md) y su motor a la instalación nueva y a `tuku/`. Es el más corto de los dos: 46 dictados contra 49 de `tutorial-pyme`.
- [x] Correrlo completo: `TUKU_AGENTE=claude TUKU_AGENTE_MODELO=claude-sonnet-5-6 TUKU_AGENTE_ESFUERZO=low uv run python tests/tutorial/scripts/test-tui.py tutorial`.
- [x] Listo cuando ningún capítulo queda en ERROR, con Sonnet en esfuerzo bajo.

Corrida del 2026-12-24 (`eff9dde`): ERROR en los capítulos 1, 5, 8 y 12; PARCIAL en 4, 7, 9 y 10. El 1 sale de que el `AGENTS.md` del template manda anotar en `BITACORA.md` sin nombrar `tuku agents log`; el 5 es un error del juez sobre una edición a mano del propio guion; el 8 es conducta del agente (orden de los atrasados); en el 12 la ronda del conserje no fija el período de hoy si no hay tarea para hoy.

El autor cierra la fase el 2026-12-24 sin repetir la corrida: las cuatro causas de ERROR quedan corregidas (`7663299`) y sin comprobar con agente.

### Fase 10: actualizar `tuku-jpgil`

Empieza cuando la fase 9 pasa.

- [x] Respaldar `../tuku-jpgil/` antes de tocarlo.
- [x] Llevarlo a la estructura nueva: `agents/` a `tuku/agents/`, más `tuku/src/`, `tuku/docs/` y `tuku/tests/`, y el original en `~/.tuku/`.
- [x] Listo cuando `tuku doctor` y los tests pasan en el vault, y sus bitácoras, pendientes y notas siguen intactos.

Hecha el 2026-12-24 por un agente aparte: `doctor`, `doctor src` y `doctor tests` en verde, con los datos del autor comparados por SHA-256. El respaldo queda en `../tuku-jpgil.respaldo-2026-12-24/`. Después se actualizó con `tuku.update` a `b22e26c`, sin archivos por fusionar.

### Fase 11: documentar

- [x] Actualizar [`docs/`](../../docs/README.md) (principio 5, brief, el resto de los tutoriales), [`README.md`](../../README.md), [`DEVEL.md`](../../DEVEL.md) y [`devel/entorno-devel.md`](../entorno-devel.md).

## Decisiones abiertas

Están en la [lista única](README.md#decisiones-abiertas).
