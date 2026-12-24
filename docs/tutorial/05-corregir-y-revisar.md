# 5. Corregir y revisar

> Arreglar lo mal dicho, y qué revisa `tuku doctor`.

Te equivocas, o el agente te entiende mal. Corregir también se dicta.

## Corregir un pendiente

> [!tip] Dile a tu agente
> La reunión de apoderados de la Emilia no era a las siete, es a las seis y media.

> [!check] Qué debería pasar
> - La fila de `PENDIENTES.md` dice «seis y media», y ya no dice «a las siete».

Corrige el texto; `Vence` y `Creado` se quedan, porque ningún comando las cambia todavía.

## Renombrar un ámbito

> [!tip] Dile a tu agente
> Cámbiale el nombre al ámbito Colegio Los Robles: que se llame Los Robles.

> [!check] Qué debería pasar
> - La carpeta y la página pasaron a `ambitos/los-robles/los-robles.md`.
> - Ningún link del vault apunta ya a la ruta vieja: ni `AHORA.md`, ni la nota de don Rodolfo.
> - Las keywords siguen igual.

## Pedir lo que ningún comando hace

> [!tip] Dile a tu agente
> Fusiona Los Robles y Liceo Andes en un solo ámbito que se llame colegios.

> [!check] Qué debería pasar
> - El agente te dice en una frase qué entendió, en tus palabras y sin jerga, y espera.
> - Nada se escribió todavía.

Fusionar no tiene comando y destruye historia: el agente avisa antes, y con tus palabras.

> [!tip] Respóndele
> No, déjalos separados.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

## Revisar con el doctor

El segundo y último comando que corres tú:

```bash
tuku doctor
```

> [!check] Qué debería pasar
> - Dice `doctor: el vault está sano.`

`--verbose` muestra también lo que salió bien. El doctor señala y no escribe.

### Edita a mano y doctor lo acepta

> [!warning] Edita a mano
> Abre `AHORA.md` y agrega unas palabras al final de un registro. Corre `tuku doctor`.
>
> ```edit
> AHORA.md: anota " (revisado)" en el primer registro
> ```

> [!check] Qué debería pasar
> - `tuku doctor` sigue sano.

El vault es tuyo y lo editas con lo que quieras. El agente, en cambio, usa `tuku` para todo archivo que tiene comando.

### Hazlo enojar

> [!warning] Edita a mano
> Abre `PENDIENTES.md` y borra una fila. Corre `tuku doctor`. Al terminar, deshaz el cambio antes de seguir.
>
> ```edit
> PENDIENTES.md: borra la fila 1
> deshacer
> ```

> [!check] Qué debería pasar
> - Reporta que una vista de pendientes no coincide con `PENDIENTES.md`, y la corrección.

`doctor` cruza las vistas con `PENDIENTES.md` y avisa cuando dejan de coincidir.

Siguiente: [6. El día completo](06-el-dia-completo.md).
