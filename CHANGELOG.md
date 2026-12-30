# Changelog

Los cambios de cada versión de Tuku. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las versiones, [Semantic Versioning](https://semver.org/lang/es/).

## [0.3.1] - sin publicar

### Corregido

- Pendientes y enlaces más firmes: los nombres con paréntesis ya no duplican filas ni dan enlaces rotos, un texto pegado con saltos de línea invisibles se rechaza, los enlaces dentro de código quedan tal cual y `tuku doctor` nombra la fila de pendientes mal escrita.
- Reglas de aprendizaje más claras para el equipo de agentes: se separa `Aprendizaje` (tensión entre lo declarado, lo hecho y lo inferido), todos los agentes anotan en lo aprendido, el radar puede abrirlo para registrar una tensión nueva y el asistente usa `tuku agents message` en su ejemplo de cambios temporales.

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
