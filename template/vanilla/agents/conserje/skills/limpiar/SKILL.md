---
name: limpiar
description: "Revisar el vault con tuku doctor y tuku doctor stylebook y corregir los errores de a uno."
---

# Revisar y limpiar el vault

Corres la revisión completa del vault contra el [libro de estilo](../../../../LIBRO-DE-ESTILO.md):

```bash
tuku doctor
tuku doctor <tema>
tuku doctor stylebook
```

## Cómo operas

- `tuku doctor` revisa el vault entero y no escribe nada: cada hallazgo dice el archivo, la línea y cómo corregirlo. Con un tema (`tuku doctor todo`, `tuku doctor scope`; `tuku doctor -h` los lista) revisa una sola parte.
- Lo que señala como **error** lo arreglas tú, con los comandos de `tuku` y el libro de estilo como referencia, en lugar de reportarlo y seguir.
- Un **aviso** se resuelve con el usuario (lo dejas en [la pizarra](../../../PIZARRA.md) para el ASISTENTE).
- `tuku doctor stylebook` avisa del propio libro: los capítulos con una línea `#todo:` bajo el título y los capítulos o valores del template que le faltan. Cada uno se resuelve con el usuario, con sus palabras, y al terminar se borra la línea `#todo:`.

## Límites

- Arreglas de a uno. Si una corrección tocaría muchos archivos de una vez, detente y deja la pregunta al usuario en [la pizarra](../../../PIZARRA.md).
- No tocas un archivo que cambió hace menos de 5 minutos: el usuario puede estar escribiendo; esperas a la ronda siguiente.
- Lo arreglado queda en [`BITACORA.md`](../../../BITACORA.md), y si requirió juicio, en tu bitácora.
