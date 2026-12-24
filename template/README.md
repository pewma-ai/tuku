# template

> Estructuras iniciales en Markdown. Un directorio por variante. Esto no es documentación ni código: es el producto que recibe el autor, tal cual se copia.

Lo que hay dentro de una variante se copia tal cual. Nada de lo que está en este `README.md` viaja al vault del autor.

El mecanismo que copia una variante y resuelve sus valores es código, no template: vive en [`../src/tuku/init.py`](../src/tuku/init.py) y se ejecuta al instalar (`python -m tuku.install`).

## Variantes

| Variante | Para quién |
| --- | --- |
| [`vanilla/`](vanilla/) | Cualquiera. El mínimo operable a mano desde el primer día, y el más adaptable porque casi no supone nada sobre la vida de quien lo usa. |

Las variantes futuras se agregan como hermanas de `vanilla/`, nunca como capas encima. Si dos variantes comparten un archivo, se duplica: un template que hay que componer deja de ser copiable a mano y rompe el principio 1.

## El estado cero

Lo que trae `vanilla/` y nada más: el vault de simulación `tuku-pyme` recién instalado, sin un solo dato sobre la vida de quien lo usa. Es la definición operativa del principio 2.

| Archivo | Qué trae |
| --- | --- |
| `AGENTS.md` | El rol del agente, cómo conversa, la tabla de qué comando `tuku` escribe cada cosa, la revisión al iniciar y las reglas de registro y de pendientes |
| `LIBRO-DE-ESTILO.md` | Autocontenido: arriba, `El autor`; en medio, cómo se ve cada cosa con ejemplos (registro, pendientes, ámbito); al final, lo que falta decidir y los `Valores`, un bloque YAML que leen `tuku` y el agente. El formato lo pone `tuku` y `tuku doctor` señala lo que no calza |
| `index.md`, `log.md` | El índice y el registro de cambios de OKF 0.3, sin `type` |
| `AHORA.md` | El encabezado, sin días: la instalación escribe el primer registro, «Instalé Tuku» |
| `PENDIENTES.md` | La tabla de pendientes, vacía |
| `ambitos/AGENTS.md` | La tabla de `tuku scope` y las reglas de ámbito |
| `ambitos/RESUMEN-AMBITOS.md` | El resumen por ámbito (estado, foco y pendientes), que cada página de ámbito transcluye |
| `ambitos/personal/personal.md` | El único ámbito inicial, donde cae todo hasta que haya otros |

No hay `reglas/`: lo configurable vive en los `Valores` del libro, y lo que falta ahí toma el valor de fábrica. Notas, cadencias y capacidad vuelven al template cuando el uso las pida.

## Instalar a mano

Copiar el contenido de la variante a un directorio vacío y agregar a `AHORA.md` el día de hoy con su primer registro:

```markdown
## Lunes 10 de agosto
- [personal](ambitos/personal/personal.md): (07:50) Instalé Tuku.
```

Después ya se puede escribir. Todo lo demás emerge del uso.

## Por qué se instala a mano

Porque tiene que poder hacerse sin TUKU. Un vault que solo se puede crear ejecutando un programa es un vault que dentro de veinte años no se puede crear. La instalación hace exactamente esto, y además anota la inicialización en `log.md`.
