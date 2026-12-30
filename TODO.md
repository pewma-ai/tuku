# TODO de Tuku

Lo que hay que hacer y lo que falta decidir, que va marcado **Decidir:**. Se lee al partir. Desde el 2026-12-13 Tuku se construye desde el uso: un ítem sale de aquí cuando se hace, se decide o deja de importar. Lo ya pensado, aplicado o descartado está en [`devel/`](devel/README.md), y los diseños abiertos son [el equipo de agentes](devel/equipo-de-agentes.md) y [el vault como grafo](devel/vault-como-grafo.md).

## Instalación y entorno

- **Probar la instalación y la actualización en Linux y Windows,** con las guías de [instalar](docs/guias/instalar.md) y [actualizar](docs/guias/actualizar.md) seguidas por un agente nuevo. Hoy están probadas en macOS; una instalación real en Linux terminó bien, con correcciones en el camino. Falta Windows, y actualizar en Linux.
- **Decidir:** cuándo se borran los originales de `~/.tuku/originales/` que ningún vault usa. `tuku update` ya borra los respaldos antiguos y los entornos de vaults que no existen.

## Código

- **Buenas prácticas de Python:** escribirlas (por ejemplo, modelar con `pydantic`, declarado y sin usar), para quien desarrolla Tuku y para el agente que cambia un script en el vault.
- **Fallos pequeños de pendientes y enlaces:** siete casos, con su corrección propuesta.
  - `|` en el cuerpo rompe la fila: rechazarlo al escribir.
  - `~~texto~~` dentro de un pendiente corta el cierre: admitir pares `~~` completos.
  - `cerrar`, `reemplazar_cuerpo` y `cambiar_ambito` buscan en todo el archivo: limitar a la tabla.
  - `abrir` convierte un U+2028 ajeno a la tabla en salto de línea: partir solo por `\n`.
  - Un ámbito llamado `a|b` pierde sus filas: rechazar `|` en `scope create`.
  - `fix link` no convierte `[[nota|alias]]` dentro de una tabla: tratar `\|` como separador del alias.
  - `rebasar` no recalcula imágenes `![x](ruta)`: incluirlas.

## CLI

- **Cada hallazgo de `doctor` debe bastarse solo.** `tuku` no llama a ningún modelo: el agente del vault arregla con la salida de `doctor` y el libro (`doctor stylebook` ya trae el texto de lo que falta). Revisar que cada hallazgo diga archivo, línea, qué está mal y cómo queda bien, y que el que remite a `tuku fix link` cuente que `fix` sin tema ya lo intentó.
- **Decidir: `doctor stylebook` y las fechas.** Hoy avisa un capítulo con `#todo:` desde el primer día; si debe avisar solo «después de unos días de uso».

## Grafo

El diseño está en [`devel/vault-como-grafo.md`](devel/vault-como-grafo.md).

- **Decidir: cómo recorrer el grafo desde `tuku context`.** Partir de un nodo (una nota, una persona, un ámbito) y devolver su vecindad, con las aristas de salida y de entrada y la línea que las lleva. Falta la forma del pedido y si la inversa se calcula al leer (propuesta del agente) o se materializa como `## Menciones` en cada archivo.

## Frontmatter

- **Decidir: claves sin prefijo.** `from`, `to` y `scope` pueden chocar con una versión futura de [OKF](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md), que solo respeta las `x-`. Conviene decidirlo antes de que haya muchos vaults.
