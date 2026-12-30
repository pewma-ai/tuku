# Changelog

Los cambios de cada versión de Tuku. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las versiones, [Semantic Versioning](https://semver.org/lang/es/).

## [0.3.2] - sin publicar

### Corregido

- El hook corre con cada mensaje, en cualquier arnés: antes podía quedar mal conectado sin que nada lo dijera. Ahora `tuku agents pulse` muestra cuándo corrió por última vez, `tuku agents pulse --check` falla si no corre, y Tuku le encarga a tu agente arreglarlo.
- Tu agente ya no contesta con datos viejos en una conversación larga: si pasó una hora y el vault cambió, Tuku le pide releerlo antes de responderte.
- `tuku context` es más compacto: agrupa pendientes y registros por día y ámbito, sin marcas de formato.
- Al terminar de instalar, tu agente presume que se equivocó, revisa de nuevo todo el proceso, prueba el hook de punta a punta y corrige lo que encuentre sin molestarte.
- Los ejemplos y tu agente ya no te piden saber quién hace qué: pides las cosas con tus palabras y Tuku se las pasa al agente que corresponde.
- `tuku update` pide lo mismo que la guía de actualizar, un solo permiso, y ya no un plan escrito ni un revisor.
- La entrevista, la documentación y la ayuda hablan solo de ámbitos, explicados la primera vez, y ya no de frentes.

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
