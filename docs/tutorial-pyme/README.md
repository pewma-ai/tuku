# Tutorial de `tuku-pyme`

> El lunes 10 y el martes 11 de agosto de 2026 de Andrea, una pyme de ejemplo de dsitribución de material edu, escritos con `tuku` sobre el vault de `tuku-pyme`. Sirve para replicar ese vault desde cero y para ver qué hace cada comando.

Andrea vende insumos educacionales. Su cliente es el Colegio Los Robles (don Rodolfo), le compra a la Importadora Andina (Gloria) y tiene una hija, Emilia.

## Antes de empezar

1. `tuku` instalado desde este repo, editable:
   ```bash
   uv run python -m tuku._pack; uv tool install --force --editable .
   ```
2. Una copia del [vault inicial](vault-inicial/): el vault de `tuku-pyme` con solo «Instalé Tuku» en `AHORA.md`. No tiene `reglas/`: `tuku` usa sus valores por defecto, y `personal` es el ámbito de lo que no nombra otro.
   ```bash
   cp -R docs/tutorial-pyme/vault-inicial ../pyme-replica && cd ../pyme-replica
   ```
3. El hoy de la simulación va en `TUKU_NOW`, delante de cada comando: `TUKU_NOW="2026-08-10 08:15" tuku …`. Con solo el día (`TUKU_NOW=2026-08-10`), la hora es la del reloj.

[`recorrido.sh`](recorrido.sh) corre todos los pasos de corrido sobre una carpeta nueva y termina con `tuku doctor`:

```bash
docs/tutorial-pyme/recorrido.sh ../pyme-replica
```

## Capítulos

Cada paso dice el dictado, el comando que corre el agente y qué debe quedar en el vault.

| | Capítulo | Qué se ve |
|---|---|---|
| 1 | [Registrar](01-registrar.md) | Un hecho por línea, con su ámbito, su hora y su clasificación |
| 2 | [Pendientes](02-pendientes.md) | Abrir con fecha, y lo que derivan `PENDIENTES.md` y las vistas |
| 3 | [Ámbitos](03-ambitos.md) | Crear `colegio-los-robles` y mover lo ya registrado |
| 4 | [Cerrar](04-cerrar.md) | El pendiente tachado, con la explicación |
| 5 | [Revisar](05-revisar.md) | `tuku context` y `tuku doctor` |
| 6 | [Con un agente](06-con-un-agente.md) | Lo mismo, dictado a un agente que lee `AGENTS.md` |

**Si un `check` no pasa, es un defecto de `tuku` o del tutorial: anótalo.**
