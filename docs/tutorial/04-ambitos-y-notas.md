# 4. Ámbitos y notas

> Separar tu vida en ámbitos y guardar lo que sabes de una persona.

El **día** guarda lo que pasó. Un **ámbito** dice de qué trata cada cosa, y una **nota** guarda lo que sabes. Son tres ejes distintos ([principio 6](../principios.md)).

## Un ámbito nuevo

Abre `AHORA.md`: todo cayó en `personal`, el único ámbito de un vault recién instalado.

> [!tip] Dile a tu agente
> Colegio Los Robles es un cliente, ábrelo como un ámbito aparte.

El agente te va a preguntar qué palabras, al mencionarlas, indican que algo es de ese ámbito.

> [!tip] Respóndele
> Rodolfo, Cifuentes y Los Robles.

> [!check] Qué debería pasar
> - Existe `ambitos/colegio-los-robles/colegio-los-robles.md`.
> - Su línea `keywords` dice `[rodolfo, cifuentes, los-robles]`, en minúsculas y con guiones.
> - `AHORA.md` tiene un registro `**Decisión:** abrí el ámbito`, con el enlace al ámbito nuevo.
> - El agente te muestra los registros anteriores que nombran a Los Robles y te pregunta si los mueve.

Las **keywords** son las palabras que delatan un ámbito sin nombrarlo. Deciden el ámbito de lo que dictes de ahí en adelante. Lo que ya está escrito se queda donde está, salvo que lo muevas.

> [!tip] Respóndele
> Sí, muévelos.

> [!check] Qué debería pasar
> - Los registros de Los Robles apuntan a `colegio-los-robles`, con su hora y su texto intactos.
> - La fila del pendiente de la cotización en `PENDIENTES.md` también cambió de ámbito.

> [!tip] Un segundo cliente
> Liceo Andes también es un cliente. Sus palabras son Patricia y Lillo.

> [!check] Qué debería pasar
> - Existe `ambitos/liceo-andes/liceo-andes.md` con `keywords: [patricia, lillo]`.

## Una nota

> [!tip] Dile a tu agente
> Guárdame una nota de don Rodolfo Cifuentes, administrador de Los Robles. Compran para el segundo semestre y le importa más el plazo de entrega que el precio. Le dicen don Rodolfo.

> [!check] Qué debería pasar
> - Existe `notas/rodolfo-cifuentes.md` con `type: Note` y `aliases` que incluye «don Rodolfo».
> - La nota termina con `## Ver además`, que enlaza al ámbito `colegio-los-robles` con su motivo.
> - `AHORA.md` tiene un registro `Escribí la nota` con el enlace a la nota.

La nota guarda lo que sabes de Rodolfo, y el registro, que la escribiste hoy. Consultas la nota en marzo sin releer agosto.

Siguiente: [5. Corregir y revisar](05-corregir-y-revisar.md).
