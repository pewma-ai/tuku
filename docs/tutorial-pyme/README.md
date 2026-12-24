# Tutorial de `tuku-pyme`

> Tres días de trabajo de Andrea, dictados a un agente. Cada paso dice qué decirle, qué debería pasar y por qué.

Vas a abrir un agente sobre el vault de Andrea y hablarle como le hablarías a un secretario. Tú hablas, el agente decide qué hacer y `tuku` escribe los archivos. Al final tienes el vault de `tuku-pyme` rehecho desde cero.

## Quién es Andrea

Tiene una pyme de distribución de material educacional y trabaja sola. Su cliente es el Colegio Los Robles, donde la atiende don Rodolfo; le compra a la Importadora Andina, donde habla con Gloria; y tiene una hija, la Emilia. Es el lunes 10 de agosto de 2026, y acaba de instalar TUKU.

## Cómo se lee cada capítulo

> [!tip] Dile a tu agente
> Lo que dices, tal cual. Si prefieres tus palabras, cambia la forma y deja los nombres.

> [!check] Qué debería pasar
> Lo que vas a encontrar en los archivos. Ábrelos y compruébalo.

Y debajo, una o dos líneas con el porqué. Cuando te toca editar un archivo a ti, lo ves así, con la edición exacta en el bloque `edit`:

> [!warning] Edita a mano
> Lo que haces, en palabras.
>
> ```edit
> ARCHIVO: reemplaza "viejo" por "nuevo"
> deshacer
> ```

`deshacer` devuelve el archivo a como estaba cuando termina el paso.

**Este tutorial describe cómo debe funcionar TUKU con este vault.** Si algo de un `check` no pasa, es un defecto del vault, de `tuku` o del tutorial: anótalo.

## Capítulos

| | Capítulo | Qué aprendes |
|---|---|---|
| 1 | [Empezar](01-empezar.md) | El vault de Andrea y qué sabe tu agente de él |
| 2 | [Registrar](02-registrar.md) | Dictar lo que pasó: un hecho por línea, con su ámbito y su hora |
| 3 | [Pendientes](03-pendientes.md) | Comprometerte con algo y que quede con fecha |
| 4 | [Ámbitos](04-ambitos.md) | Un cliente que se repite se vuelve un frente propio |
| 5 | [Cerrar](05-cerrar.md) | Contar cómo terminó un pendiente |
| 6 | [Un tercer día](06-miercoles.md) | El miércoles: lo que llega de afuera, con sus señales y pendientes |
| 7 | [Notas](07-notas.md) | Lo que vale más allá de un día, con ámbito o sin él |
| 8 | [Revisar](08-revisar.md) | Qué revisa `tuku doctor` y qué pasa si editas a mano |
| 9 | [Cadencias](09-cadencias.md) | Lo que vuelve cada mes se dicta una vez y el conserje abre su pendiente |
| 10 | [La ronda del día](10-el-tick.md) | El conserje corre su día y lo anota en su bitácora |
| 11 | [Períodos](11-periodos.md) | El equipo marca el período en curso, deja preparado el que sigue y abre lo que trae uno nuevo |
| 12 | [El reporte](12-el-reporte.md) | Al cerrar un período el contralor escribe su reporte y el estratega el plan del siguiente |
| 13 | [Lo aprendido](13-lo-aprendido.md) | Lo que el equipo aprende de ti queda escrito y lo puedes corregir |

## Para desarrollo

[`recorrido.sh`](recorrido.sh) hace lo mismo sin agente: instala un vault en una carpeta nueva, le pone encima el [vault inicial](vault-inicial/), corre los comandos que el agente debería correr y termina con `tuku doctor`. Sirve para ver qué escribe `tuku` cuando el agente acierta.

```bash
docs/tutorial-pyme/recorrido.sh ../pyme-replica
```
