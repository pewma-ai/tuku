# Tutorial

> Las primeras semanas de trabajo de Andrea, dictadas a un agente. Cada paso dice qué decirle, qué debería pasar y por qué.

Instalas TUKU y le hablas a un agente como a un secretario: él decide el comando y el comando escribe.

Toma menos de una hora y puedes pausar en cualquier capítulo.

## Cómo se lee cada capítulo

Cada paso tiene tres partes:

> [!tip] Dile a tu agente
> Lo que dices, tal cual. Si prefieres tu propio día, cambia los nombres y deja la forma.

> [!check] Qué debería pasar
> Lo que vas a encontrar en los archivos. Ábrelos y compruébalo.

Y debajo, una o dos líneas con el porqué.

Cuando te pido tocar un archivo tú, lo ves así. El bloque `edit` dice la edición exacta, para que sea repetible:

> [!warning] Edita a mano
> Lo que haces, en palabras.
>
> ```edit
> ARCHIVO: reemplaza "viejo" por "nuevo"
> ARCHIVO: borra la fila 1
> ARCHIVO: anota " (revisado)" en el primer registro
> deshacer
> ```

`deshacer` devuelve el archivo a como estaba cuando termina el paso.

**Este tutorial describe cómo debe funcionar TUKU.** Un `check` que no pasa es un defecto: anótalo.

## Sobre el comando `tuku`

Tú corres solo dos comandos: instalar (`python -m tuku.install`) y revisar (`tuku doctor`). Los capítulos 11 a 13 simulan el paso de los días.

## Quién es Andrea

Andrea vende insumos escolares y trabaja sola: sus clientes son Los Robles y el Liceo Andes, compra a la Importadora Andina y tiene una hija, la Emilia. Es el lunes 17 de agosto de 2026. Cada capítulo sigue en el vault del anterior. [`tuku-pyme`](../tutorial-pyme/README.md) parte de un vault ya instalado; este parte de la instalación.

## Capítulos

| | Capítulo | Qué aprendes |
|---|---|---|
| 1 | [Instalar](01-instalar.md) | Qué quedó en disco, qué es tuyo y qué es de TUKU |
| 2 | [Registrar](02-registrar.md) | Dictar lo que pasó: el comando pone la hora, el ámbito y el formato |
| 3 | [Pendientes](03-pendientes.md) | Abrir, fechar, posponer y cerrar un compromiso |
| 4 | [Ámbitos y notas](04-ambitos-y-notas.md) | Separar tu vida en ámbitos y guardar lo que sabes de una persona |
| 5 | [Corregir y revisar](05-corregir-y-revisar.md) | Arreglar lo mal dicho, y qué revisa `tuku doctor` |
| 6 | [El día completo](06-el-dia-completo.md) | Una jornada dictada de corrido |
| 7 | [Conversar](07-conversar.md) | Deliberar sin que se escriba nada hasta que ratifiques |
| 8 | [Una semana después](08-una-semana-despues.md) | El agente entiende de qué hablas con el historial |
| 9 | [Pasar de semana](09-pasar-de-semana.md) | Cómo `AHORA.md` se archiva solo sin perder nada |
| 10 | [Lo que nadie pidió](10-lo-que-nadie-pidio.md) | Lo que el agente te trae sin que lo pidas, y rechazos sin rastro |
| 11 | [Cadencias](11-cadencias.md) | Lo que vuelve cada mes se dicta una vez y el conserje abre su pendiente |
| 12 | [Períodos](12-periodos.md) | El equipo marca el período en curso y deja preparado el que sigue |
| 13 | [El reporte](13-el-reporte.md) | Al cambiar de período el contralor redacta el reporte del que terminó y el estratega el plan del que empieza, y te dejan un pendiente para revisarlos |
| | [Conclusión](99-conclusion.md) | Lo que hiciste y por qué funciona |

Es además el test de integración: `tests/tutorial/scripts/test-tui.py tutorial` lo corre con un agente y mide cada chequeo como CUMPLE, PARCIAL o ERROR.
