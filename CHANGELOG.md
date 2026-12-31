# Changelog

Los cambios de cada versión de Tuku. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las versiones, [Semantic Versioning](https://semver.org/lang/es/).

## [0.3.4] - sin publicar

## [0.3.3] - 2026-12-31

### Corregido

- **Pendientes:** los horizontes sin fecha más allá del tercer escalón (como «más adelante») ya no aparecen como atrasados a fin de mes.
- **Equipo de agentes:** el trabajo automático gasta menos y avisa si le falta una herramienta o permiso; los mensajes entre agentes se atienden mientras conversas y muestran solo el resultado. Con Claude Code, puede usar la web para atender esos mensajes y las tareas que la necesitan.
- **Instalar y actualizar:** la entrevista crea tu primera nota y ámbitos al primer intento; al actualizar se comprueba que Tuku siga corriendo con tus mensajes y se relee el vault.
- **Prioridades:** `AHORA.md` y la página de cada ámbito avisan cuando falta definir prioridades o foco.
- **Textos:** `tuku context` separa registros por día con subtítulos y los ejemplos usan el negocio del tutorial.

## [0.3.2] - 2026-12-30

### Corregido

- **Hook:** Tuku detecta si no corre con tus mensajes y le encarga a tu agente arreglarlo. `tuku agents pulse` dice cuándo corrió por última vez y `--check` lo prueba.
- **Contexto:** `tuku context` es más compacto y, si pasó una hora y el vault cambió, tu agente lo relee antes de responderte.
- **Instalar y actualizar:** al terminar de instalar, tu agente presume que se equivocó, revisa todo de nuevo y corrige lo que encuentre. Actualizar pide un solo permiso, sin plan ni revisor.
- **Lenguaje:** pides las cosas con tus palabras, sin saber qué agente hace qué, y Tuku habla solo de ámbitos, ya no de frentes.

## [0.3.1] - 2026-12-29

### Corregido

- Pendientes y enlaces más firmes: los nombres con paréntesis ya no duplican filas ni dan enlaces rotos, un texto pegado con saltos de línea invisibles se rechaza, los enlaces dentro de código quedan tal cual y `tuku doctor` nombra la fila de pendientes mal escrita.
- El equipo de agentes aprende de ti como debía: cualquiera de ellos anota cuando lo que dices, lo que haces y lo que había inferido de ti no calzan.

## [0.3.0] - 2026-12-29

### Cambiado

- La guía de actualizar es más corta: un permiso, fusionar y `tuku doctor`, sin plan escrito ni subagente revisor.

## [0.2.0] - 2026-12-29

### Agregado

- `update_channel` en los `Valores` del libro de estilo: cada vault elige si `tuku update` sigue la versión publicada (`main`) o la de desarrollo (`devel`).

### Cambiado

- `tuku context` entrega también el modelo de usuario (`tuku context user`), que antes el agente leía aparte.

## [0.1.0] - 2026-12-29

Primera versión.

### Agregado

- Vault de archivos Markdown con bitácora diaria, pendientes, ámbitos, notas, cadencias y reportes por período.
- Comando `tuku`, que escribe esos archivos, los revisa (`tuku doctor`) y repara enlaces (`tuku fix`).
- Libro de estilo con las reglas de escritura y los valores que cambia cada persona.
- Equipo de seis agentes (asistente, conserje, reportero, estratega, escribiente y cuñado) con trabajo automático opcional.
- Instalación y actualización guiadas por el agente, con un solo permiso y respaldo de lo que cambia.
- Tutorial de ocho capítulos y [sitio de documentación](https://tuku.pewma.ai/).
