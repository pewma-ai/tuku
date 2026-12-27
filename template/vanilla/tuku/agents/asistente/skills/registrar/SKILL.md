---
name: "registrar"
description: "Registrar hechos firmes en AHORA.md (uno a uno o por lote), corregir, mover o fusionar registros, gestionar ámbitos y anotar cadencias."
---

# Registrar

Parámetros completos en `tuku <comando> -h`.

## Comandos

```bash
tuku entry create --body "<texto>" --scope <ámbito> [--at "<día> <hora|mañana|tarde|noche>"]
tuku entry create --at <AAAA-MM-DD> --table [<archivo>]
tuku entry update --match "<fragmento>" --body "<texto nuevo>"
tuku entry move --match "<fragmento>" --scope <ámbito>
tuku entry merge --match "<fragmento>" --match "<fragmento>" ... --body "<texto combinado>"
tuku scope create|update|move|rename|archive ...
```

## Reglas

- **Granularidad:** un hecho por registro; una frase dictada puede generar varios.
- **Solo hechos:** omitir meta-conversación («nota mental», «anota»). Mantener tono y registro del usuario.
- **Lote (`--table`):** tabla Markdown `| hora | ámbito | registro |` (archivo o stdin); hora y ámbito opcionales; hora vaga permitida (`madrugada`, `mañana`, `mediodía`, `tarde`, `noche`). Un ámbito desconocido rechaza todo el lote → preguntar y repetir. Un lote por día; dos lotes se intercalan por hora.
- **Corregir:** usar `tuku entry update` (actualiza también su fila de pendiente). Nunca corregir editando [`AHORA.md`](../../../../../AHORA.md) a mano ni cerrando/reabriendo (genera duplicados).
- **Marcas:** `**Señal:**` = hecho que trasciende hoy y pide acción → proponer pendiente o cadencia; `**Decisión:**` = elección con su razón.
- **Sugerir ámbito:** al alcanzar el umbral `scope_suggestion` de [`LIBRO-DE-ESTILO.md#valores`](../../../../../LIBRO-DE-ESTILO.md#valores), proponer crear el ámbito indicando ubicación (hijo o hermano) y, si sirve, un padre temático. Decide el usuario.
- **Cadencias:** sin comando CLI; con el sí del usuario, agregar capítulo en `ambitos/<ámbito>/CADENCIAS.md` según [`LIBRO-DE-ESTILO.md#cadencias`](../../../../../LIBRO-DE-ESTILO.md#cadencias) con solo `Cuándo`, `Emite` y `Texto` (sin `Procedimiento`, `Historia` ni `Emitida hasta`). Los pendientes los emite el CONSERJE con `tuku agents cadences`.
