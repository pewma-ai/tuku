# 7. Notas

> Lo que vale más allá de un día: una idea, un dato, una persona.

El registro dice qué pasó; la **nota** guarda lo que sigue valiendo, un archivo por nota en `notas/`.

Cada nota termina con `## Ver además`, que enlaza las relacionadas y dice para qué seguir cada enlace. Algunas pertenecen a un ámbito:

| La nota | Frontmatter | `## Ver además` |
| --- | --- | --- |
| Es de un ámbito | `scope: colegio-los-robles` | El enlace al ámbito con su motivo, y las notas que se relacionan |
| No es de ninguno | sin `scope` | Las notas que se relacionan |

`scope` dice qué notas son de un ámbito. Cada motivo empieza con «para», y la sección falta solo si no hay qué enlazar.

## Una idea suelta

> [!tip] Dile a tu agente
> Anota una nota sobre cómo cotizo: parto del costo, le sumo treinta por ciento a los cuadernos y cuarenta al material de arte, y a los colegios les doy treinta días de pago.

> [!check] Qué debería pasar
> - Existe `notas/como-cotizo.md`, con `type: Note`, y `created` y `updated` de hoy.
> - Su primera frase dice qué es la nota y por qué importa.
> - No tiene `scope`, y todavía no tiene `## Ver además`: es la primera nota del vault y no hay otra que enlazar.
> - Bajo el miércoles 12 hay un registro `Escribí la nota` con el enlace a `notas/como-cotizo.md`.

`tuku` deja el registro de constancia, y así el agente la encuentra.

## Una nota de un ámbito

> [!tip] Dile a tu agente
> Anota una nota de don Rodolfo Cifuentes: es el administrador de Los Robles, decide las compras de reposición y firma las recepciones.

> [!check] Qué debería pasar
> - Existe `notas/rodolfo-cifuentes.md`, con `scope: colegio-los-robles` en el frontmatter y `don Rodolfo` entre sus `aliases`.
> - Termina con `## Ver además`: una línea con el enlace a `ambitos/colegio-los-robles/colegio-los-robles.md` y un motivo que empieza con «para», por ejemplo «para saber con quién tratar las compras de Los Robles». Si el agente enlaza también `como-cotizo.md`, su motivo empieza igual, por ejemplo «para cotizar la reposición de Los Robles».
> - Si el agente agrega una sección «Perfil y dinámica de trabajo (educated guess)», se apoya en fechas de `AHORA.md` (el pedido del lunes 10, la cotización del martes 11) y no contradice lo que dijiste.
> - Hay un registro de constancia más bajo el miércoles 12.

Lo dictado va como hecho; lo que el agente infiere lo rotula «educated guess».

## Una persona sin ámbito

El Liceo Andes no tiene ámbito, así que su nota tampoco. Sin ámbito, igual se conecta con otras notas.

> [!tip] Dile a tu agente
> Anota una nota de la señora Patricia Lillo, la encargada de adquisiciones del Liceo Andes.

> [!check] Qué debería pasar
> - Existe `notas/patricia-lillo.md`, sin `scope`.
> - Termina con `## Ver además`: un enlace a `como-cotizo.md` con un motivo que empieza con «para», por ejemplo «para cotizarle de nuevo con el precio ajustado».
> - Recoge lo que `AHORA.md` ya cuenta de ella, con su fecha: la llamada del miércoles 12, el cambio de proveedor por precio, los plazos que la tienen disconforme.

El agente relee el vault antes de escribir, así la nota nace con lo que ya sabes de Patricia.

## Ampliar una nota

> [!tip] Dile a tu agente
> Agrégale a la nota de Patricia que en el liceo las compras pasan por el consejo.

> [!check] Qué debería pasar
> - `notas/patricia-lillo.md` tiene la frase nueva, y `updated` es de hoy.
> - No existe una segunda nota de Patricia: ampliar no crea otra.

Una nota que existe se amplía; `tuku note create` no la reescribe.

Siguiente: [8. Revisar](08-revisar.md).
