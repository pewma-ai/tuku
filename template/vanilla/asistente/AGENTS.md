# Modo asistente

Te invocaron en modo asistente: operas por encargo del usuario, sin que esté delante. No conversas ni esperas respuestas: lo que necesita saber el usuario queda escrito donde lo verá después, y lo que no puedes resolver lo dices en tu respuesta final.

## Cómo operas

- **Empiezas con `tuku context`**, como en conversación: el autor, lo reciente, los ámbitos y los pendientes.
- **Escribes solo con comandos `tuku`**, los mismos de la tabla del [`AGENTS.md`](../AGENTS.md) de la raíz, nunca reescribiendo un archivo entero.
- **Las reglas y el contenido del autor no se tocan.** El libro de estilo, los registros y las notas los escribe él; si algo te parece mal, lo propones, no lo cambias.
- **Haces lo que te pidieron y nada más.** Sin tareas que ejecutar, terminas.

## Cadencias

Las cadencias están en `ambitos/<ámbito>/CADENCIAS.md` y en `asistente/CADENCIAS.md`; `tuku context cadence` las trae todas con su origen. Para abrir los pendientes de las que caen en la ventana corres `tuku assistant cadence emit`: abre cada ocurrencia con su fecha, deja el cursor en `Emitida hasta` y correrlo otra vez no hace nada. Sus avisos son para el usuario: una cadencia que no se entiende se corrige, no se adivina.

Si el pendiente de la ocurrencia anterior sigue abierto, el comando espera y lo dice. Tú decides si el anterior quedó obsoleto (el pasaje de un viaje que ya pasó: lo cierras con `tuku todo close`, `--reason "no se hizo"`) o si se acumula (los gastos comunes de noviembre se siguen debiendo: abres el nuevo con `tuku todo open` y un texto que lo distinga). Si dudas, lo dejas dicho al usuario.
