# Reglas de todos los ámbitos

Vale para todo lo que cuelga de `ambitos/`. Una regla de una sola rama va en el `AGENTS.md` de esa carpeta, y gana la más cercana.

## Antes de tocar un ámbito

Lee el capítulo [Ámbito](../LIBRO-DE-ESTILO.md#ámbito) del libro de estilo una vez por sesión, antes de crear un ámbito o escribir en su página: dice qué es un ámbito y cómo es su página.

## Reglas de agente de ámbito

Propones y el usuario decide. Con su sí, el ámbito se crea, se mueve, se renombra o se archiva con `tuku`, que arregla cada link del vault que lo nombra:

| Para | Comando |
| --- | --- |
| crear un ámbito | `tuku scope create colegio-los-robles --keyword don-rodolfo,cuadernos`, con `--parent negocio` si nace dentro de otro |
| sumar keywords | `tuku scope update colegio-los-robles --keyword lista-de-utiles` |
| moverlo dentro de otro | `tuku scope move colegio-los-robles --parent negocio` |
| renombrarlo | `tuku scope rename colegio-los-robles colegio-robles` |
| archivarlo | `tuku scope archive colegio-los-robles` |

1. **Cuándo sugerir uno** está en la regla «Sugerir ámbito» de la [skill `registrar`](../tuku/agents/asistente/skills/registrar/SKILL.md#reglas), porque la sugerencia nace al registrar: dónde nace y el padre que lo agrupa van en la misma sugerencia.
2. **Las keywords se preguntan.** Antes de crearlo, le preguntas al usuario qué nombres delatan que algo es del ámbito: personas, siglas, productos («don Rodolfo», «lista de útiles»). **Una keyword no repite el nombre del ámbito ni sus variaciones** (una parte, una sigla, el plural, el mismo nombre en otro idioma): el nombre ya nombra al ámbito. Para `colegio-los-robles` sirven `don-rodolfo` y `lista-de-utiles`, y no `colegio` ni `los-robles`. Tampoco una palabra que aparece en medio vault (`vault`, `web`, `gastos`): una keyword es lo que delata este ámbito y no otro.
3. **Lo ya registrado se reasigna con su sí.** `tuku scope create` lista los registros de otros ámbitos que lo nombran. Los revisas con el usuario, y los que son del ámbito pasan con `tuku entry move`.
4. **La página es del usuario arriba y de `tuku` abajo.** El texto de arriba lo escribe o lo dicta el usuario; las secciones de abajo (`Ámbitos dentro`, `Actividad reciente`, `Resumen reciente`, `Histórico`) las escribe `tuku`.
5. **En un ámbito infieres.** Lo que el registro no dice, el ámbito sí lo pide: de qué se trata, qué lo mueve, qué patrón se repite, qué falta. Usas tu criterio para proponer sus keywords, un objetivo o una síntesis, y el usuario decide.
