---
type: "Design"
title: "El programa tuku y el vault: dónde vive el código, cómo se instala y qué hace sin modelo"
description: "El paso del motor instalado aparte al código dentro del vault, la instalación por un agente y el límite entre tuku y el modelo."
status: "implementado"
Created: "2026-08-01"
Updated: "2026-12-29"
---

# El programa tuku y el vault: dónde vive el código, cómo se instala y qué hace sin modelo

El motor es el programa `tuku`; el vault, los archivos del usuario. Aquí está cómo se ha pensado la relación entre los dos, que es donde más se ha cambiado de opinión.

```mermaid
timeline
    title Cambios de decisión
    Agosto a septiembre : Código fuera del vault : Versionar el formato con migraciones : tuku nunca abre un modelo
    Diciembre : Sin retrocompatibilidad : Código dentro del vault : Instalar con un agente : El trabajo automático lanza un agente
```

## El código dentro del vault

**Estado: implementado.** Reemplaza a la decisión contraria, que el motor nunca se copiara en los datos.

El primer diseño separaba con fuerza: el motor se instalaba con `pipx` y los datos solo tenían punteros. Los motivos eran serios: el historial de los datos no se ensucia con versiones del programa, actualizar no puede corromperlos y un motor sirve a muchos usuarios en un servidor. Se aceptaba que un vault no se bastara solo, porque bastaba con que fuera legible.

Se invirtió por tres razones del autor: respaldar una sola carpeta se lleva datos y programa, el usuario puede modificar sus propios scripts y la distribución es simple. El código vive dentro del vault y se guarda aparte el original de cada versión, para saber qué se modificó. El costo que se había querido evitar, mezclar al actualizar lo del programa con lo del usuario, se resuelve comparando original, vault y versión nueva.

## Instalar y actualizar

**Estado: implementado.** Una instalación real en Linux con un agente terminó bien, con correcciones en el camino; en Windows sigue sin probar.

Se probaron cuatro formas. Un comando que copiaba la plantilla, porque lo que se instalaba era Markdown; un paquete instalable; un gestor que traía su propio Python; y la actual, un instalador que sigue un agente, pide un solo permiso y después actualiza desde GitHub. El primer diseño descartaba ejecutar directo desde internet, porque lo correcto era descargar, inspeccionar y ejecutar.

La guía de instalación dice qué lograr y el agente investiga cómo en cada sistema, porque lo concreto cambia en pocos años. Cada vault elige entre un canal estable y uno de desarrollo, y no una dirección cualquiera, porque actualizar ejecuta lo que baja.

## Versionar el formato

**Estado: descartado** el esquema con migraciones acumuladas.

El problema que se quería resolver es real: alguien usa Tuku un año, lo deja dos y vuelve. Se diseñó una versión declarada en el vault, un programa que se niega a operar ante una más nueva y migraciones que nunca se borran.

No se construyó. Mientras el diseño se mueve rápido rige «sin retrocompatibilidad», y cuando un cambio afecta a los vaults existentes lo resuelve ese mismo cambio al actualizar. La pregunta del que vuelve a los dos años sigue sin respuesta propia.

## El modelo fuera de `tuku`

**Estado: vigente** para los comandos del vault; **descartado** en su forma absoluta.

La regla era que el agente invoca a `tuku`, nunca al revés: sin claves, sin red, y cada comando se puede reproducir a mano con un editor. De ahí sale también que el agente lea la misma salida que una persona y arregle lo que pide juicio.

El trabajo automático del equipo rompió la forma absoluta: ahora `tuku` puede lanzar una sesión de un agente en segundo plano. Viene apagado y antes pasa por filtros sin modelo. No encontré una decisión escrita que diga que la regla anterior se levanta.

## Fuentes

- `git show pre-tuku-jpg:devel/VAULT/old/decisiones/0002-motor-fuera-del-perfil.md`, y en la misma carpeta `0003-version-de-esquema.md`.
- `git show dee2a05^:devel/borradores/codigo-en-el-vault.md`, las decisiones del autor sobre el código en el vault.
- `git show pre-tuku-jpg:devel/iteraciones/2026-09-09.md`, y en la misma carpeta los días 04 y 07.

## Historial del documento

- **Diseño inicial.** El motor nunca se copia en los datos; se instala con `pipx`. Se descartan `npm` y `curl | bash`. Se diseña el versionado de esquema.
- **2026-09-04.** Se instala copiando una plantilla con un `curl` de una línea.
- **2026-09-07.** Una sola salida en prosa, sin `--json`. La plantilla viaja en el paquete de Python y `tuku init` la copia.
- **2026-09-09.** El agente invoca a `tuku`, nunca al revés.
- **2026-12-13 (autor).** Sin retrocompatibilidad. Ningún comando de `tuku` abre un modelo.
- **2026-12-15 (autor).** `uv tool` como forma de distribución; `uvx` y los binarios quedan fuera.
- **2026-12-24 (autor). El código pasa al vault.** Instala un agente, el original queda en `~/.tuku`, hay un entorno por vault y git es opcional. Desaparece `tuku init`. `pydantic` queda fuera por ahora.
- **2026-12-27 (autor).** Trabajo automático: una sola sesión hace en orden lo de todos los agentes.
- **2026-12-28 (autor).** Un solo permiso para instalar y actualizar; la guía no fija comandos. Se instala en la carpeta abierta.
- **2026-12-29 (autor).** Cada vault elige su canal, `main` o `devel`. El número de versión sale de las secciones del CHANGELOG.
- **2026-12-29 (autor).** Después de una instalación real en Linux: el agente termina presumiendo que se equivocó y revisa de nuevo, sin mostrarlo. El hook corre con cada mensaje en cualquier arnés, y si no corrió, Tuku le encarga al agente arreglarlo.
