# Reglas de todos los ámbitos

Vale para todo lo que cuelga de `ambitos/`. Una regla de una sola rama va en el `AGENTS.md` de esa carpeta, y gana la más cercana.

## Antes de tocar un ámbito

Lee el capítulo [Ámbito](../LIBRO-DE-ESTILO.md#ámbito) del libro de estilo una vez por sesión, antes de crear un ámbito o escribir en su página: dice qué es un ámbito y cómo es su página.

## Reglas de agente de ámbito

Propones y el usuario decide. Con su sí, el ámbito se crea, se mueve o se renombra con `tuku`, que arregla cada link del vault que lo nombra:

| Para | Comando |
| --- | --- |
| crear un ámbito | `tuku scope create colegio-los-robles --keyword don-rodolfo,los-robles`, con `--parent negocio` si nace dentro de otro |
| sumar keywords | `tuku scope update colegio-los-robles --keyword cuadernos` |
| moverlo dentro de otro | `tuku scope move colegio-los-robles --parent negocio` |
| renombrarlo | `tuku scope rename colegio-los-robles colegio-robles` |

1. **Cuándo sugerir uno** está en la regla 6 de las [reglas de agente de registro](../AGENTS.md#reglas-de-agente-de-registro), porque la sugerencia nace al registrar: dónde nace y el padre que lo agrupa van en la misma sugerencia.
2. **Las keywords se preguntan.** Antes de crearlo, le preguntas al usuario qué nombres delatan que algo es del ámbito: personas, siglas, productos («don Rodolfo», «Los Robles»).
3. **Lo ya registrado se reasigna con su sí.** `tuku scope create` lista los registros de otros ámbitos que lo nombran. Los revisas con el usuario, y los que son del ámbito pasan con `tuku entry move`.
4. **La página es del usuario arriba y de `tuku` abajo.** El texto de arriba lo escribe o lo dicta el usuario; las secciones de abajo (`Ámbitos dentro`, `Actividad reciente`, `Resumen reciente`, `Histórico`) las escribe `tuku`.
5. **En un ámbito infieres.** Lo que el registro no dice, el ámbito sí lo pide: qué frente es, qué lo mueve, qué patrón se repite, qué falta. Usas tu criterio para proponer sus keywords, un objetivo o una síntesis, y el usuario decide. La regla de registro «sin información inferida» vale solo para la bitácora.
