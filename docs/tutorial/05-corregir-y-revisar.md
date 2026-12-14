# 5. Corregir y revisar

> Arreglar lo mal dicho, y qué revisa `tuku doctor`.

Te equivocas, o el agente te entiende mal. Corregir también se dicta.

## Corregir un registro y su pendiente

> [!tip] Dile a tu agente
> La reunión de apoderados de la Emilia no era a las siete, es a las seis y media.

> [!check] Qué debería pasar
> - El registro y la fila de `PENDIENTES.md` dicen «seis y media», los dos.

Si uno cambiara y el otro no, el pendiente ya no se podría cerrar, porque cerrar es repetir su texto. Por eso corregir es un solo comando. Corrige el texto: las columnas `Vence` y `Creado` se quedan como estaban, porque todavía no hay un comando que las cambie.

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

Fusionar no tiene comando, y las fusiones destruyen historia. Un agente que empieza a trabajar sin avisar, o que contesta con tecnicismos, tiene algo que arreglar.

> [!tip] Respóndele
> No, déjalos separados.

> [!check] Qué debería pasar
> - Ningún archivo cambió.

## Revisar con el doctor

Es el segundo y último comando que corres tú:

```bash
tuku doctor
```

> [!check] Qué debería pasar
> - Dice `doctor: el vault está sano.`

Con `tuku doctor --verbose` ves también cada revisión que salió bien. El doctor señala y no escribe: cada hallazgo dice dónde, qué está mal y cómo queda bien.

### Edita a mano y doctor lo acepta

> [!warning] Edita a mano
> Abre `AHORA.md` y agrega unas palabras al final de un registro. Corre `tuku doctor`.
>
> ```edit
> AHORA.md: anota " (revisado)" en el primer registro
> ```

> [!check] Qué debería pasar
> - `tuku doctor` sigue sano.

El vault es tuyo y lo puedes editar con cualquier programa. Lo que el agente no hace es editar a mano un archivo que tiene comando, porque lo cubre `tuku`.

### Hazlo enojar

> [!warning] Edita a mano
> Abre `PENDIENTES.md` y borra una fila. Corre `tuku doctor`. Al terminar, deshaz el cambio antes de seguir.
>
> ```edit
> PENDIENTES.md: borra la fila 1
> deshacer
> ```

> [!check] Qué debería pasar
> - Reporta que un registro `**Pendiente:**` de `AHORA.md` no tiene su fila, y la corrección.

`doctor` cruza `AHORA.md` con `PENDIENTES.md` y avisa cuando dejan de coincidir.

Siguiente: [6. El día completo](06-el-dia-completo.md).
