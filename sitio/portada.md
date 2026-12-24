**Lo que entró vuelve solo cuando corresponde.**

## Empieza aquí

- [Qué es TUKU y para quién](../docs/brief.md)
- [Tutorial: tres días de Andrea dictados a un agente](../docs/tutorial-pyme/README.md)
- [Instalar TUKU](instalar.md)
- [Actualizar TUKU](actualizar.md)
- [Código en GitHub](https://github.com/pewma-ai/tuku)

## Un ejemplo

> [!tip] Le dices a tu agente
> Partí revisando el stock de la bodega, como todos los lunes.

> [!check] Queda escrito en AHORA.md
> `- [personal](ambitos/personal/personal.md): (08:40) Partí revisando el stock de la bodega, como todos los lunes.`

## Cómo funciona

Son archivos Markdown y nada más: se leen con cualquier editor, viajan en un pendrive, siguen siendo legibles cuando esta herramienta ya no exista.

- El autor habla con un agente. El agente escribe con comandos `tuku`: lo que pasó, los pendientes, los frentes de trabajo y las notas.
- Los comandos son deterministas y `tuku doctor` revisa que todo quede coherente.
- El vault lleva en `tuku/` el código, los agentes, la documentación y los tests: respaldar esa carpeta respalda todo, y puedes cambiar lo que quieras.
- Todo lo que importa queda en texto plano, no en la memoria de un modelo, y el sistema entero se puede operar a mano.
