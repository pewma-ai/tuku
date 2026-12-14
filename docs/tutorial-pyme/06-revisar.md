# 6. Revisar

> Qué revisa `tuku doctor` y qué pasa si editas a mano.

Es el único comando de `tuku` que corres tú. Córrelo en `../pyme-replica` con el hoy de la simulación:

```bash
TUKU_NOW=2026-08-11 tuku doctor
```

> [!check] Qué debería pasar
> - Dice `doctor: el vault está sano.`

Sin `TUKU_NOW`, el doctor usa la fecha del reloj y avisa que agosto quedó atrás. Tu agente no tiene ese problema porque `AGENTS.md` le dice qué día es.

## Hazlo enojar

> [!warning] Edita a mano
> Abre `AHORA.md`, escribe mal una señal y corre el doctor.
>
> ```edit
> AHORA.md: reemplaza el primer "**Señal:**" por "**señal**"
> ```

> [!check] Qué debería pasar
> - Reporta la línea: `**señal** está mal escrita. Escríbela exactamente **Señal:**, como en el libro de estilo.`

Cada hallazgo dice dónde, qué está mal y cómo queda bien. Con eso y el libro de estilo, cualquier agente lo arregla sin saber nada más del vault.

> [!tip] Dile a tu agente
> Corrí el doctor y dice esto: (pega la salida). Arréglalo.

> [!check] Qué debería pasar
> - La línea vuelve a decir `**Señal:**` y el agente corrió el doctor de nuevo: sano.

El vault es tuyo y lo editas con lo que quieras. El formato lo cuida `tuku`, y cuando algo no calza, el doctor lo encuentra.

## Lo que hiciste

Dictaste dos días de Andrea y corriste un solo comando. Quedó su lunes con señales y pagos, un cliente con ámbito propio, un pendiente cerrado con su explicación y otro abierto para el jueves: el vault de `tuku-pyme`.

> [!danger] TESTS FUNCIONAN HASTA AQUÍ
> `test-tui.py tutorial-pyme 1-6` cubre todo el tutorial, «Hazlo enojar» incluido. Con Haiku (2026-12-14) cumplen los capítulos 1, 3, 5 y 6; el 2 y el 4 fallan por conducta del modelo. Falta correrlo con un modelo más capaz.
