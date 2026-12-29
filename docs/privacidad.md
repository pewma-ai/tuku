# Privacidad

> Qué queda en tu equipo y qué sale de él.

Tuku no tiene servidor ni cuentas, y su programa no envía tus archivos ni estadísticas de uso a PEWMA.AI. Tu agente sí trabaja con un modelo que corre en los servidores de su proveedor.

## Lo que queda en tu equipo

- Tus registros, pendientes, notas y ámbitos son archivos Markdown en la carpeta de tu vault.
- `~/.tuku/` guarda el programa que lanza `tuku`, una copia original de cada versión, los respaldos de las actualizaciones y los entornos de Python. Los respaldos contienen copias de archivos de tu vault.

## Lo que sale de tu equipo

| Cuándo | Qué sale | Quién lo recibe |
| --- | --- | --- |
| Conversas con tu agente | Lo que le dices y los archivos que lee para responderte, que pueden ser cualquiera del vault | El proveedor de tu agente. Con Claude Code, Anthropic |
| Activas el trabajo automático | Lo mismo, en sesiones aparte que corren sin que las veas | El proveedor del agente que nombra `tuku/agents/auto.toml` |
| Pides una búsqueda en la web | Los términos de la búsqueda | El buscador que usa tu agente |
| Instalas o actualizas | Las peticiones de descarga, sin archivos tuyos | GitHub y los servidores desde donde `uv` baja Python y sus paquetes |

Antes de buscar, el agente tiene la instrucción de no poner nombres, montos, RUT ni direcciones en la consulta. Es una instrucción al modelo, no un filtro: no lo garantiza.

Si tu vault está en una carpeta que se sincroniza, como Drive o iCloud, ese servicio también lo recibe.

## Antes de anotar datos delicados

Lee las condiciones del proveedor de tu agente: cuánto tiempo guarda las conversaciones y si las usa para entrenar sus modelos, algo que muchos permiten desactivar. Las de Anthropic están en su [política de privacidad](https://www.anthropic.com/legal/privacy).

Vale en especial para datos de clientes, de salud o de menores. Lo que no quieras que salga de tu equipo, no se lo cuentes al agente ni lo escribas en el vault.

## Este sitio

- Se publica con GitHub Pages, que recibe tu dirección IP como cualquier servidor web.
- Cuenta las visitas con Cloudflare Web Analytics, que no usa cookies.
- Las letras se cargan desde Google Fonts y los diagramas desde unpkg: esos servicios también ven tu dirección IP.

## Preguntas

Las dudas generales van en [Issues](https://github.com/pewma-ai/tuku/issues), que es público. Para algo privado, usa el [contacto de PEWMA.AI](https://pewma.ai/contacto.html).

Última revisión: 28 de diciembre de 2026.
