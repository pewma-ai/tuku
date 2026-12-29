# Instalar Tuku

Le pegas una frase a tu agente y él hace la instalación: revisa tu equipo, te muestra todo lo que va a hacer y, con un solo sí, lo deja listo.

## Qué necesitas

- **Un agente que trabaje en carpetas de tu equipo.** Estas páginas asumen Claude Code, versión 2.1.277 o posterior, que viene en la app de escritorio de Claude, en la pestaña Code, y también funciona en la terminal. Otros, como Codex, sirven si leen `AGENTS.md` y corren comandos.
- **Un Mac.** Los comandos para Linux y Windows existen, pero siguen sin probar.
- **[Obsidian](https://obsidian.md), si quieres.** Muestra bien los recuadros y los enlaces. Para leer sirve cualquier editor de texto.

## Instala

1. Abre con tu agente la carpeta que será tu **vault**, la carpeta con todo lo que vas a escribir, por ejemplo una nueva `tuku-marcela` en Documentos. Si ya tiene archivos, pasan a ser parte del vault y se adaptan a sus reglas.

2. Pega esta frase:

    ```text
    Corre «curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/main/instalar/instalar.sh | sh» en esta carpeta. Después lee tuku-instalador/docs/guias/instalar.md y sigue esa guía conmigo.
    ```

    En Windows, pega esta otra:

    ```text
    Corre en PowerShell «irm https://raw.githubusercontent.com/pewma-ai/tuku/main/instalar/instalar.ps1 | iex» en esta carpeta. Después lee tuku-instalador/docs/guias/instalar.md y sigue esa guía conmigo.
    ```

3. Lee el plan que te muestra: primero en simple y después el detalle de cada cambio en tu equipo. Contesta que sí, o di qué cambiarías.

## Abre tu vault

Al terminar de instalar, en la misma conversación, te hace una entrevista breve: a qué te dedicas, cómo quieres que te hable y qué días trabajas. Cuando acaba, te deja una nota con tus primeros pasos. Al tercer día te ofrece que el equipo de agentes trabaje solo, que gasta cuota de tu agente.

Las próximas veces, abre la carpeta del vault con tu agente y di «hola».

En Obsidian, elige «Abrir carpeta como bóveda» y selecciona la misma carpeta. Parte por `AHORA.md`.

El [tutorial](tutorial/README.md) sigue desde aquí.

## Lo que conviene saber

- Tuku está en sus primeras versiones: puede tener fallas. Si algo sale mal, cuéntalo en [Issues](https://github.com/pewma-ai/tuku/issues).
- Lo que le cuentas a tu agente viaja al proveedor de ese agente. [Privacidad](privacidad.md) dice qué sale de tu equipo y qué queda en él.
- Para respaldar, copia la carpeta completa del vault. Ahí están tus textos, las reglas y el programa.
