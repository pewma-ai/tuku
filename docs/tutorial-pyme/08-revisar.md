# 8. Revisar

> Qué revisa `tuku doctor` y qué pasa si editas a mano.

Es el único comando de `tuku` que corres tú. Córrelo en `../pyme-replica` con el hoy de la simulación:

```bash
TUKU_NOW=2026-08-12 tuku doctor
```

> [!check] Qué debería pasar
> - Dice `doctor: el vault está sano.`

Sin `TUKU_NOW`, el doctor usa el reloj y avisa que agosto quedó atrás.

## Hazlo enojar

> [!warning] Edita a mano
> Abre `AHORA.md`, escribe mal una señal y corre el doctor.
>
> ```edit
> AHORA.md: reemplaza el primer "**Señal:**" por "**señal**"
> ```

> [!check] Qué debería pasar
> - Reporta la línea: `**señal** está mal escrita. Escríbela exactamente **Señal:**, como en el libro de estilo.`

Cada hallazgo dice dónde, qué está mal y cómo queda bien: con eso cualquier agente lo arregla.

> [!tip] Dile a tu agente
> Corrí el doctor y dice esto: (pega la salida). Arréglalo.

> [!check] Qué debería pasar
> - La línea vuelve a decir `**Señal:**` y el agente corrió el doctor de nuevo: sano.

El vault es tuyo; el formato lo cuida `tuku`.

## Lo que hiciste

Dictaste tres días y corriste un comando. Quedaron las señales y pagos, un cliente con ámbito, un pendiente cerrado, tres abiertos y tres notas: el vault de `tuku-pyme`.
