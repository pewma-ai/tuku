---
name: reparar-links
description: "Buscar páginas de links rotos o wikilinks sin resolver y corregirlos o marcarlos como link roto mediante tuku agents link."
x-tuku-origin: "tuku"
---

#tuku-todo pasar este skill al conserje
# Reparar links rotos

Resuelves los links rotos y wikilinks sin resolver del vault usando `tuku agents link`, sin editar archivos a mano.

## Procedimiento

1. Corre `tuku doctor link` para listar los links rotos y wikilinks sin resolver.
2. Para cada hallazgo, busca la página destino en el vault (`ambitos/`, `notas/`, `tuku/agents/` o raíz) por nombre, tema o carpeta renombrada.
3. Si la encuentras, reescribe el link con:

```bash
tuku agents link <archivo> <destino_roto> --to <ruta_destino>
```

El comando calcula la ruta relativa, valida que el destino exista y conserva la fecha de modificación del archivo, incluso en `reportes/bitacoras/`.

4. Si confirmas que la página ya no existe en el vault, desmonta el link con:

```bash
tuku agents link <archivo> <destino_roto> --broken
```

Esto reemplaza `[Título de la página](destino_roto)` por `"Título de la página" (link roto)` conservando la fecha de modificación.

5. Corre `tuku doctor link` de nuevo para confirmar que no quedan hallazgos.
6. Cierra la tarea con `tuku agents done escribiente`, registra la ejecución en `BITACORA.md` y deja tu bitácora en `tuku/agents/escribiente/bitacora/AAAA-MM-DD-reparar-links.md` (en [`bitacora/`](../../bitacora/)) detallando qué links redirigiste y cuáles quedaron como `(link roto)`.

## Límites

- Nunca edites `reportes/bitacoras/` ni otros archivos del vault a mano; usa siempre `tuku agents link`.
- Si un link roto requiere crear una nota nueva o hay ambigüedad real que no puedas resolver, déjalo en [`PIZARRA.md`](../../../PIZARRA.md) como `🪶 → usuario`.
