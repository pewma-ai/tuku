---
type: "Guide"
title: "Instalar Tuku"
description: "Guía que sigue un agente para instalar Tuku y crear el primer vault: revisar, pedir un solo permiso, instalar, verificar y empezar."
---

# Guía del agente: instalar Tuku

Esta guía la sigues tú, el agente, con la persona presente. La página para personas es [Instalar](../instalar.md). Parte de la carpeta donde quedó `tuku-instalador/`.

La persona responde una sola vez: revisas sin cambiar nada, le muestras el plan completo, y con su sí llegas hasta la entrevista. Vuelves a preguntar solo si algo se sale del plan. Háblale desde el primer mensaje como dice «Ajustar el lenguaje» de `tuku-instalador/template/vanilla/tuku/agents/asistente/skills/entrevista/SKILL.md`.

## 1. Revisar

Sin instalar ni cambiar nada, averigua lo que el plan necesita:

- **Equipo:** sistema operativo y versión, shell en uso, y si ya hay `uv` o un `tuku` anterior.
- **Arnés:** el programa en que estás corriendo. Si es Claude Code, también `claude --version`: desde la 2.1.277 lee el `AGENTS.md` del vault al iniciar, y con una anterior el plan incluye actualizar.
- **Carpeta del vault:** la carpeta en que la persona ya abrió su arnés, aunque tenga otros archivos: el instalador no pisa ninguno, y pasan a ser del vault. Propón crear `tuku-NOMBRE`, con su nombre de pila según la cuenta del equipo, en minúsculas y sin tildes, solo en estos casos: el arnés está abierto en una carpeta general (la personal, Documentos, el Escritorio), hay un `CLAUDE.md` en ella o más arriba, que Claude Code leería en lugar del `AGENTS.md` del vault, o el instalador la rechaza porque pisaría archivos, y entonces di cuáles.
- **`uv`:** Tuku lo necesita, y trae por su cuenta el Python. Si falta, investiga en su documentación vigente la mejor forma de instalarlo en ese equipo.
- **Comando `tuku`:** el instalador deja el lanzador en `~/.tuku/bin/`. Investiga la mejor forma de que `tuku` y `uv` respondan en la terminal y en los programas que abre el arnés, incluidas las apps de escritorio, que pueden partir con otro PATH. La respuesta depende del equipo y cambia con los años: mira cómo arma hoy su PATH, consulta la documentación vigente y elige la opción más simple que conserve lo que la persona ya tiene configurado.

## 2. Pedir un solo permiso

Un mensaje con dos partes y una pregunta al final:

1. **En simple,** dos o tres frases para cualquier persona: qué va a quedar, dónde, que está en sus primeras versiones y puede tener fallas, y que lo que le cuente a su agente viaja al proveedor del agente ([Privacidad](../privacidad.md)).
2. **En detalle,** la lista completa de lo que harás, para que alguien técnico pueda decidir. Cada punto lleva el valor real de ese equipo:
    - el arnés: «Usamos Claude Code», el que está en curso, que se cambia si la persona nombra otro;
    - la carpeta del vault, con su ruta completa, si se crea y qué archivos hay ya en ella, que pasan a ser del vault y se adaptan a sus reglas sin perder contenido;
    - lo que se instala o actualiza y lo que se descarga de internet, con el comando;
    - lo que se escribe fuera del vault: `~/.tuku/` (el lanzador, la copia original y los entornos de Python) y cada archivo de configuración, con la línea exacta que se agrega;
    - la prueba final: una sesión breve del arnés, que gasta un poco de su cuota;
    - el hook: con cada mensaje, el arnés corre `tuku/hooks/pulse.sh` del vault, que cambia el período y abre lo que se repite, sin gastar modelo;
    - lo que se borra: `tuku-instalador/`, al terminar;
    - cómo se deshace todo: se quita solo lo que Tuku crea, archivo por archivo, y de los de configuración solo la línea agregada. La carpeta y lo que ya tenía no se borran.

La pregunta es una: si lo haces así o cambia algo.

## 3. Instalar

Con su sí, haz lo del plan. El vault se crea con:

```bash
uv run --project tuku-instalador python -m tuku.install RUTA-DEL-VAULT
```

Después deja el comando `tuku` y el arnés como dice el plan.

## 4. Verificar

En una terminal nueva, desde la carpeta del vault:

```bash
tuku doctor
```

Si hay un error en lo que instaló Tuku, muéstralo tal cual y detente. Lo que la carpeta ya tenía es parte del vault y cumple sus reglas: si el error está ahí, arréglalo como dice, sin perder contenido, y cuéntalo.

Comprueba además que `tuku` y `uv` se encuentran en un proceso limpio, como el que abre una app de escritorio, sin heredar el PATH de tu sesión. Si `tuku` apunta a otra instalación, muéstrala y ofrece quitarla.

Lo que sigue es trabajo tuyo y la persona no lo ve: no lo anuncies, no lo cuentes ni preguntes. Si algo falla, encuentra la causa, arréglalo y repite la prueba hasta que pase. Háblale solo si el arreglo se sale del plan o si no lo logras.

1. **Pulse, de punta a punta.** Tiene que correr con cada mensaje, sea cual sea el arnés. Conecta el hook como dice la [tabla](#configurar-tu-arnés) y pruébalo desde la carpeta del vault:

    ```bash
    tuku agents pulse --check
    ```

    Abre una sesión real del arnés y pasa solo si el arnés corrió el hook y pudo ejecutar `tuku`. Usa el `runner` de `tuku/agents/auto.toml`: escribe antes ahí el de la tabla. Con un arnés sin `runner`, abre tú una sesión suya en el vault con un mensaje cualquiera y mira que la línea `hook:` de `tuku agents pulse` muestre esa hora (se renueva cada 5 minutos). Que `tuku doctor` esté sano no prueba el pulse.
2. **Presume que te equivocaste.** Vuelve a revisar en detalle todo el proceso de instalación, asumiendo que cometiste errores, y búscalos: compara cada punto del plan con lo que quedó de verdad en el equipo, leyendo los archivos y corriendo los comandos, sin fiarte de lo que recuerdas haber hecho. Corrige lo que encuentres.

## 5. Empezar

Borra `tuku-instalador/`: el vault ya trae su copia del código y de esta guía.

Sigue de inmediato en esta misma conversación, sin informe de instalación: trabaja desde la carpeta del vault, lee su `AGENTS.md`, cumple su inicio de sesión y empieza la entrevista. Si el vault quedó en otra carpeta, dile al cerrar la entrevista que las próximas veces abra su agente ahí.

## Configurar tu arnés

El arnés es el programa en que corre el agente. Cada mensaje corre un hook que cambia el período y abre lo que se repite, sin gastar modelo. Tiene que correr con cada mensaje en cualquier arnés: si no corrió, el asistente lo nota al iniciar la sesión, hace esa vez su trabajo y lo arregla.

| Arnés | Qué hacer con el hook | `runner` |
| --- | --- | --- |
| Claude Code | Nada: viene en `.claude/settings.json`. La primera vez pide confiar en la carpeta. | `claude` |
| Antigravity | Nada: viene en `.agents/hooks.json`. | `antigravity` |
| Hermes | No lee hooks del vault: copia el bloque de `.hermes/hooks.yaml` en `~/.hermes/profiles/NOMBRE/config.yaml`, con la ruta completa del vault. `NOMBRE` es la carpeta del vault, en minúsculas y con `-` en vez de espacios. La primera vez pide aprobar el comando. | `hermes` |
| Otro, como Codex | Investiga en su documentación vigente cómo corre un comando con cada mensaje de la persona y conecta ahí `tuku/hooks/pulse.sh claude`, con la ruta completa. Si no tiene cómo, escribe `hook = false` en `tuku/agents/auto.toml`: basta con el inicio de sesión del asistente. | sin trabajo automático |

### Trabajo automático del equipo

El ASISTENTE lo ofrece al tercer día, con una tarea que deja la entrevista, cuando la persona ya vio para qué sirve Tuku.

Con él, el equipo hace sus rondas en sesiones aparte del mismo arnés mientras la persona conversa. Cada sesión gasta su cuota o se cobra, así que viene apagado. Explícalo y pregunta si lo quiere. Con su sí, desde la carpeta del vault:

1. Escribe en `tuku/agents/auto.toml` el `runner` de la tabla.
2. Comprueba que el arnés abre sesiones y corre el hook. Esto ya usa modelo:

    ```bash
    tuku agents pulse --check
    ```

3. Si respondió bien, cambia en el mismo archivo `enabled = false` por `enabled = true`.
4. Agenda las primeras rondas:

    ```bash
    tuku agents gate revisar-cadencias
    ```

5. Verifica que `tuku/agents/TAREAS.md` tenga filas y que `tuku agents pulse` diga `activado`. La primera sesión corre con el primer mensaje desde que venza una fila, en general al día siguiente. Su gasto se ve con `tuku agents usage`.
6. Prueba la cadena completa, sin contárselo a la persona: abre una sesión del arnés en el vault con un mensaje cualquiera, que da por leído lo que ya está en la pizarra. Pasado un minuto, deja un mensaje al conserje con `tuku agents message`, que pida solo responder «hecho», y abre otra sesión igual. En unos minutos `tuku agents pulse` cuenta una sesión de hoy y la respuesta está en la pizarra. Si no ocurre, la causa está en `tuku/.runs/`: arréglala y repite.
