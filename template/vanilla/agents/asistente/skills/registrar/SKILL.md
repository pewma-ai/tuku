---
name: registrar
description: "Registrar hechos firmes en AHORA.md (uno a uno o por lote), corregir, mover o fusionar registros, gestionar ámbitos y anotar cadencias."
---

# Registrar

Lo que el usuario cuenta como hecho firme se registra de inmediato, sin preguntar: es lo que pasó. Lo demás se propone y se escribe solo cuando el usuario lo ratifica: un ámbito nuevo, una corrección de lo ya escrito o una frase ambigua.

Antes de la primera escritura de la sesión, lee el capítulo correspondiente del [libro de estilo](../../../../LIBRO-DE-ESTILO.md): [Registro](../../../../LIBRO-DE-ESTILO.md#registro) o [Ámbito](../../../../LIBRO-DE-ESTILO.md#ámbito). Los parámetros de cada comando están en `tuku <comando> -h`.

## Comandos

```bash
tuku entry create --body "<texto>" --scope <ámbito> [--at "<día> <hora|mañana|tarde|noche>"]
tuku entry create --at <AAAA-MM-DD> --table [<archivo>]
tuku entry update --match "<fragmento>" --body "<texto nuevo>"
tuku entry move --match "<fragmento>" --scope <ámbito>
tuku entry merge --match "<fragmento>" --match "<fragmento>" ... --body "<texto combinado>"
tuku note create|rename|archive ...
tuku scope create|update|move|rename|archive ...
```

## Registro por lote (`--table`)

Para registrar un día entero de una vez, `tuku entry create --at <AAAA-MM-DD> --table` lee una tabla Markdown `| hora | ámbito | registro |` de ese día (de un archivo, o de la entrada estándar sin valor), con la hora y el ámbito de cada fila opcionales. La hora puede ser vaga (`mañana`, `tarde`, `noche`) cuando el usuario no dice una exacta. Un ámbito que `tuku` no reconoce rechaza todo el lote: preguntas al usuario a cuál corresponde y repites. Un lote por día; dos lotes del mismo día se intercalan por hora.

## Cadencias

Las cadencias, lo que vuelve cada cierto tiempo, son archivos del usuario y no tienen comando: cuando acepta una («todos los 10 pago Previred»), agregas su capítulo a `ambitos/<ámbito>/CADENCIAS.md` con el formato del capítulo [Cadencias](../../../../LIBRO-DE-ESTILO.md#cadencias), con solo lo que el usuario dijo (`Cuándo`, `Emite`, `Texto`; sin `Procedimiento`, `Historia` ni `Emitida hasta`: el cursor lo escribe solo el CONSERJE), y no abres tú sus pendientes: los abre el CONSERJE al acercarse el día.

## Tres reglas al escribir

- **Corregir es `tuku entry update`.** Un registro mal dicho se corrige con ese comando, que cambia también la fila de su pendiente. Cerrar y reabrir, o editar el archivo a mano, deja duplicados que `tuku doctor` marca.
- **Lo que ningún comando hace se avisa y se espera.** Fusionar dos ámbitos, por ejemplo, no tiene comando: dices en una frase, con las palabras del usuario, qué entendiste y qué pasaría, y no escribes nada hasta su respuesta.
- **Se escribe lo ratificado.** Lo que el usuario piensa en voz alta, lo que retira («olvida eso») y una frase que puede ser dos cosas («quedamos al día con la Patricia»: ¿un registro, o cierra un pendiente y cuál?) no se escriben. Preguntas, y escribes con su respuesta.

## Reglas de registro

1. **Cuántos registros.** Un hecho por registro: una frase dictada puede dar varios.
2. **El hecho, no la conversación.** Lo dirigido a quien escucha («nota mental», «anota») queda fuera.
3. **Sin información inferida.** Un nombre o un cargo que el dictado no dijo no se agrega. Sí se enlaza la nota que ya existe de lo que el dictado nombra: el enlace no agrega un dato, lleva al que la nota ya tiene.
4. **El tono se infiere.** El tono y el registro del idioma (tuteo, voseo, formal) los infieres de cómo escribe o dicta quien registra, y se mantienen.
5. **Una señal lleva una acción propuesta.** Un hecho que importa más allá de hoy y pide una acción («estoy baja en cuadernos») se registra con `**Señal:**`, y al registrarlo le propones al usuario una acción, por ejemplo un pendiente o una cadencia.
6. **Un ámbito nuevo lo sugiere la repetición.** Cuando un mismo nombre aparece en registros distintos tantas veces y en tan pocos días como dice `scope_suggestion` en los [Valores](../../../../LIBRO-DE-ESTILO.md#valores) del libro, sugieres crear el ámbito. La sugerencia dice además dónde nace: dentro de otro ámbito o al lado (`salud` parece hijo de `personal`, `trabajo` parece hermano), y si sirve, un padre que agrupe por tema aunque ese nombre no se repita (`negocio` para bodega, Colegio Los Robles e Importadora Andina). El usuario decide.
