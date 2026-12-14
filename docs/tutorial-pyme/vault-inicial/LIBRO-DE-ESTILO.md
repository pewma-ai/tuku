---
type: Style Guide
description: "Cómo se escribe en el vault, con ejemplos."
---

# Libro de estilo

> Una guía básica: con los ejemplos se ven las reglas. El formato lo pone `tuku`, que escribe el vault; si algo no calza, `tuku doctor` lo corrige. Arriba, quién es el autor; al final, lo que falta decidir y los valores que usan `tuku` y el agente.

## El autor

Quién eres, a qué te dedicas, cómo hablas y tu ritmo, y cuánto quieres que intervenga el agente y en qué temas. Lo escribes tú; el agente te propone lo que aprende de ti y lo agrega con tu sí.

Andrea Bustos tiene una pyme de distribución de material educacional: Insumos Kelluwün.

## Registro

Lo que pasa, día a día, en `AHORA.md`. Un hecho por línea, en pasado y primera persona, con su ámbito y, si fue en un momento preciso, su hora. Lo escribe `tuku entry create`.

> [!example] Ejemplo
> ## Lunes 10 de agosto
> - [personal](ambitos/personal/personal.md): **Señal:** pierdo ventas cuando una cotización enviada no recibe seguimiento a los dos días.
> - [personal](ambitos/personal/personal.md): (11:50) Le escribí a Gloria, de Importadora Andina, por los plazos de marzo.
> - [personal](ambitos/personal/personal.md): (09:40) Pagué en Previred las cotizaciones de Katia.

Un registro puede empezar con `**Señal:**` (algo que importa más allá de hoy y pide una acción) o `**Decisión:**` (una elección, con su razón).

## Pendientes

Un compromiso abierto, en infinitivo. Lo abre `tuku todo open` y lo cierra `tuku todo close`, que tacha el texto y agrega cómo terminó:

> [!example] Ejemplo
> - [personal](ambitos/personal/personal.md): (10:20) **Pendiente:** enviar la cotización a Colegio Los Robles
> - [personal](ambitos/personal/personal.md): (16:05) **Pendiente:** ~~enviar la cotización a Colegio Los Robles~~ se la envié por correo

`PENDIENTES.md` guarda los abiertos, con su fecha o su horizonte (`esta semana`, `próxima semana`, `fin de mes`). Lo que vence en los próximos días se ve arriba de `AHORA.md`, en el recuadro «Pendientes de los próximos 7 días»; un día aparece en `AHORA.md` solo cuando tiene registros:

> [!example] Ejemplo
> | Horizonte   | Vence            | Creado     | Ámbito                                   | Detalle                                       |
> | ----------- | ---------------- | ---------- | ---------------------------------------- | --------------------------------------------- |
> | con fecha   | 2026-08-13 19:00 | 2026-08-10 | [personal](ambitos/personal/personal.md) | asistir a la reunión de apoderados de Emilia  |
> | esta semana |                  | 2026-08-10 | [personal](ambitos/personal/personal.md) | confirmar a Gloria la mercadería de marzo     |

## Nota

Una idea o un dato que vale más allá de un día, en su propio archivo de `notas/`. Lo escribe `tuku note create`, que deja además un registro del día. `## Ver además` conecta la nota con las que se relacionan y con su ámbito, como en un Zettelkasten: dice lo que el texto no dice por sí solo, cada enlace lleva el motivo que lo hace útil, y solo falta cuando todavía no hay nada que enlazar; un nombre con que se la nombra de otra forma va en `aliases`. `scope` (solo si la nota tiene ámbito) y `author` (el de `Valores`, si lo hay) van en el frontmatter para que un agente pueda filtrar por ellos.

> [!example] Ejemplo
> `notas/plazos-de-importadora-andina.md`, con su ámbito `personal`:
> - `---`
> - `type: Note`
> - `aliases: [Gloria]`
> - `scope: personal`
> - `author: jpgil`
> - `created: 2026-08-10`
> - `updated: 2026-08-10`
> - `---`
> - `# Plazos de Importadora Andina`
> - `Gloria pide confirmar en agosto la mercadería de marzo.`
> - `## Ver además`
> - `* [personal](../ambitos/personal/personal.md): Gloria es la proveedora de la que depende el negocio.`
>
> Y en `AHORA.md`, el registro: `- [personal](ambitos/personal/personal.md): (16:00) Escribí la nota [plazos-de-importadora-andina](notas/plazos-de-importadora-andina.md)`

## Ámbito

Un frente con identidad propia: una carpeta de `ambitos/` con su página, como `ambitos/personal/personal.md`. Todo cae en `personal` hasta que haya otros. La página tiene arriba el texto del usuario y abajo lo que escribe `tuku`. Los crea, mueve y renombra `tuku scope`.

## Sin decidir

- Cadencias.
- Los tipos de nota, y las personas.
- Quién mantiene `index.md` y `log.md` (el formato es el de OKF 0.3) y con qué comando.

## Valores

Lo que `tuku` y el agente usan por defecto. Cámbialos si quieres otro ritmo; `tuku doctor` revisa que se puedan leer.

```yaml
scope_default: personal          # dónde cae lo que no nombra otro ámbito
author: jpgil                    # tu slug, opcional: firma cada nota que crea `tuku`
context_since_days: 2            # cuántos días atrás lee `tuku context`
window_days: 7                   # cuántos días adelante muestra AHORA.md
archive_weeks: 2                 # semanas que conserva AHORA.md antes de archivar
date_format: MMM/DD              # cómo se ven las fechas en las vistas
horizons: [esta semana, próxima semana, fin de mes]
scope_suggestion: {mentions: 2, days: 7}   # cuándo sugerir un ámbito nuevo
```
