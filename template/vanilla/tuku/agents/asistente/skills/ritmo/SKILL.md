---
name: "ritmo"
description: "Registrar avisos del usuario sobre cambios de período (vacaciones, viajes, turnos) con tuku agents period."
x-tuku-origin: "tuku"
---

# El dictado del ritmo

El ritmo semanal (`period_starts` en [`Valores`](../../../../../LIBRO-DE-ESTILO.md#valores)) cambia solo. Ante un aviso que lo rompe («mañana parto mis vacaciones hasta el 22»), anotarlo:

```bash
tuku agents period vacaciones --from <AAAA-MM-DD> --until <último día>
```

`tuku` agenda la vuelta, reemplaza lo que había en esos días y abre lo que traen las cadencias `al entrar en …`. Sin `--from` empieza hoy.

## Reglas

- **Precedencia:** lo dicho por el usuario prevalece sobre [`Capacidad y restricciones`](../../../../../LIBRO-DE-ESTILO.md#capacidad-y-restricciones).
- **Vuelta:** sin fecha de vuelta, preguntarla; si el usuario aún no sabe, anotar sin `--until`. Si vuelve a un período distinto del habitual, `--then <período>`.
- **Turnos sin días fijos:** un `tuku agents period` por turno, con `--until` y `--then`.
- **Período o ritmo nuevo:** proponer el cambio de `periods` y `period_starts` y, con el sí, correr `tuku agents stylebook set-periods` (`"semana laboral=lunes" "fin de semana=sábado" vacaciones`).
- Confirmar al usuario en una frase, con las fechas.
