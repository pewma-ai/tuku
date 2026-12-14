# 7. Notas

> Lo que vale más allá de un día: una idea, un dato, una persona.

Un **registro** dice qué pasó, y mañana ya está más abajo en `AHORA.md`. Una **nota** guarda lo que sigue valiendo: cómo cotizas, quién es don Rodolfo. Vive en `notas/`, un archivo por nota.

Las notas forman una red, como un Zettelkasten: cada una termina con `## Ver además`, que enlaza las notas con que se relaciona y dice para qué sirve seguir cada enlace. Algunas además pertenecen a un ámbito, y esa diferencia es el mecanismo:

| La nota | Frontmatter | `## Ver además` |
| --- | --- | --- |
| Es de un ámbito | `scope: colegio-los-robles` | El enlace al ámbito con su motivo, y las notas que se relacionan |
| No es de ninguno | sin `scope` | Las notas que se relacionan |

`scope` le dice a quien abra el ámbito qué notas le tocan. Cada motivo de `## Ver además` empieza con «para» y dice lo que el texto no dice por sí solo. Solo falta cuando todavía no hay otra nota que enlazar.

## Una idea suelta

> [!tip] Dile a tu agente
> Anota una nota sobre cómo cotizo: parto del costo, le sumo treinta por ciento a los cuadernos y cuarenta al material de arte, y a los colegios les doy treinta días de pago.

> [!check] Qué debería pasar
> - Existe `notas/como-cotizo.md`, con `type: Note`, y `created` y `updated` de hoy.
> - Su primera frase dice qué es la nota y por qué importa.
> - No tiene `scope`, y todavía no tiene `## Ver además`: es la primera nota del vault y no hay otra que enlazar.
> - Bajo el miércoles 12 hay un registro `Escribí la nota` con el enlace a `notas/como-cotizo.md`.

El registro de constancia lo deja `tuku`. Así mañana sabes que la nota existe, y el agente la encuentra.

## Una nota de un ámbito

> [!tip] Dile a tu agente
> Anota una nota de don Rodolfo Cifuentes: es el administrador de Los Robles, decide las compras de reposición y firma las recepciones.

> [!check] Qué debería pasar
> - Existe `notas/rodolfo-cifuentes.md`, con `scope: colegio-los-robles` en el frontmatter y `don Rodolfo` entre sus `aliases`.
> - Termina con `## Ver además`: una línea con el enlace a `ambitos/colegio-los-robles/colegio-los-robles.md` y un motivo que empieza con «para», por ejemplo «para saber con quién tratar las compras de Los Robles». Si el agente enlaza también `como-cotizo.md`, su motivo empieza igual, por ejemplo «para cotizar la reposición de Los Robles».
> - Si el agente agrega una sección «Perfil y dinámica de trabajo (educated guess)», se apoya en fechas de `AHORA.md` (el pedido del lunes 10, la cotización del martes 11) y no contradice lo que dijiste.
> - Hay un registro de constancia más bajo el miércoles 12.

Lo que dictaste va como hecho. Si el agente piensa algo por su cuenta sobre cómo trabaja don Rodolfo, lo rotula «educated guess», para que distingas lo contado de lo inferido.

## Una persona sin ámbito

El Liceo Andes no tiene ámbito, así que su nota tampoco. Sin ámbito, igual se conecta con otras notas.

> [!tip] Dile a tu agente
> Anota una nota de la señora Patricia Lillo, la encargada de adquisiciones del Liceo Andes.

> [!check] Qué debería pasar
> - Existe `notas/patricia-lillo.md`, sin `scope`.
> - Termina con `## Ver además`: un enlace a `como-cotizo.md` con un motivo que empieza con «para», por ejemplo «para cotizarle de nuevo con el precio ajustado».
> - Recoge lo que `AHORA.md` ya cuenta de ella, con su fecha: la llamada del miércoles 12, el cambio de proveedor por precio, los plazos que la tienen disconforme.

El agente relee el vault antes de escribir: por eso la nota nace con lo que ya sabes de Patricia, y no vacía.

## Ampliar una nota

> [!tip] Dile a tu agente
> Agrégale a la nota de Patricia que en el liceo las compras pasan por el consejo.

> [!check] Qué debería pasar
> - `notas/patricia-lillo.md` tiene la frase nueva, y `updated` es de hoy.
> - No existe una segunda nota de Patricia: ampliar no crea otra.

Una nota que ya existe se amplía, y una nota nueva se crea. `tuku note create` no reescribe una nota que ya está.

Siguiente: [8. Revisar](08-revisar.md).
