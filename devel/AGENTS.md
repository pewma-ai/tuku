# Reglas de `devel/`

Base histórica del diseño de Tuku: qué decidió el autor, qué descartó y por qué, por tema. No es norma. Redactar este archivo en estilo telegráfico.

## Documentos

- Un tema por documento. Pocos y útiles.
- Nombre: slug descriptivo, varias palabras.
- Título: el tema se entiende sin abrirlo.
- [README](README.md): corto; dice «base histórica»; tabla de documentos con estado, `en diseño` primero.

## Front matter

`type`, `title`, `description`, `status`, `Created`, `Updated`. Sin `related`: induce a actualizar documentos.

- `type`: `Design`.
- `Created`: primera versión del contenido en git.
- `Updated`: última escritura.

## Estados

| `status` | Significa |
| --- | --- |
| `en diseño` | Falta decidir o aplicar |
| `vigente` | Criterio o práctica que rige |
| `implementado` | En el producto: código o plantilla |
| `descartado` | No adoptado, o adoptado y quitado |
| `postergado` | Decidido no hacerlo todavía |

- Documento: estado de la línea actual del tema. Ideas: estado propio (`**Estado: X.**`).

## Documentos `en diseño`

- Forma libre.
- Fijo: «Historial del documento», al final.

## Registros históricos (los demás)

Orden: introducción, diagrama, ideas, Fuentes, historial.

- Experiencia antes que detalle: intento, resultado, aprendizaje. Detalle solo si evita repetir una evaluación.
- Decisiones del autor: lo principal, en especial qué incorporó y qué descartó.
- Ideas: dos o tres párrafos.
- Diagrama: `timeline` de Mermaid con los cambios de decisión, si abarcan más de un mes. Por mes; sin días ni mitades.
- Fuentes: commits o rutas de origen.
- Historial: bitácora cronológica, sin tabla. **(autor)** = la fuente lo atribuye al autor.
- Sin sección «Abierto»: lo pendiente va en [`TODO.md`](../TODO.md).

Modelo: [tiempo, ciclos y cadencias](tiempo-ciclos-y-cadencias.md).

## Mantenimiento

- Cambio de decisión: agregar al historial; lo anterior queda.
- Actualizar `Updated`, diagrama y tabla del README.

## Límites

| Nivel | Regla |
| --- | --- |
| **Siempre** | Antes de sacar un documento de `en diseño`: advertir al autor que se reescribe como registro histórico y cambia fuertemente. Después, reescribirlo. |
| **Nunca** | Escribir nombres de personas reales o clientes, credenciales, ni datos que permitan revertir una anonimización. El repositorio es público. |
