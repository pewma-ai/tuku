# TODO de Tuku

Lo que hay que hacer y lo que falta decidir, que va marcado **Decidir:**. Se lee al partir. Desde el 2026-12-13 Tuku se construye desde el uso: un ítem sale de aquí cuando se hace, se decide o deja de importar. Los diseños en curso están en [`devel/`](devel): [el equipo de agentes](devel/agentes.md) y [el vault como grafo](devel/grafo.md).

## Instalación y entorno

- **Probar la instalación y la actualización en Linux y Windows,** con las guías de [instalar](docs/guias/instalar.md) y [actualizar](docs/guias/actualizar.md) seguidas por un agente nuevo. Hoy están probadas solo en macOS.
- **Decidir:** cuándo se borran los originales de `~/.tuku/originales/` que ningún vault usa. `tuku update` ya borra los respaldos antiguos y los entornos de vaults que no existen.

## Código

- **Buenas prácticas de Python:** escribirlas (por ejemplo, modelar con `pydantic`, declarado y sin usar), para quien desarrolla Tuku y para el agente que cambia un script en el vault.

## CLI

- **Cada hallazgo de `doctor` debe bastarse solo.** `tuku` no llama a ningún modelo: el agente del vault arregla con la salida de `doctor` y el libro (`doctor stylebook` ya trae el texto de lo que falta). Revisar que cada hallazgo diga archivo, línea, qué está mal y cómo queda bien, y que el que remite a `tuku fix link` cuente que `fix` sin tema ya lo intentó.
- **Decidir: `doctor stylebook` y las fechas.** Hoy avisa un capítulo con `#todo:` desde el primer día; si debe avisar solo «después de unos días de uso».

## Agente

- **Un comando que liste lo que el agente revisa al iniciar.** Los nombres que se repiten en 2 registros dentro de 7 días, con su ámbito actual, y lo registrado desde la última sesión (con un cursor, como el `updated` de las notas). Contar es mecánico: con un modelo barato (agy) el agente no vio la repetición de «stock» que un modelo caro sí vio. El agente solo propone sobre esa lista.

## Grafo

El diseño está en [`devel/grafo.md`](devel/grafo.md).

- **Decidir: cómo recorrer el grafo desde `tuku context`.** Partir de un nodo (una nota, una persona, un ámbito) y devolver su vecindad, con las aristas de salida y de entrada y la línea que las lleva. Falta la forma del pedido y si la inversa se calcula al leer (propuesta del agente) o se materializa como `## Menciones` en cada archivo.

## Frontmatter

- **Decidir: claves sin prefijo.** `from`, `to` y `scope` pueden chocar con una versión futura de [OKF](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md), que solo respeta las `x-`. Conviene decidirlo antes de que haya muchos vaults.
