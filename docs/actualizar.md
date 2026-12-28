# Actualizar Tuku

Tu agente compara la versión nueva con tu vault, te cuenta qué va a cambiar y espera tu sí. Lo que tú cambiaste se conserva, y si un archivo cambió por los dos lados, lo resuelven juntos.

1. Cierra Obsidian y las otras conversaciones que usen el vault.

2. Abre tu agente en tu vault y pídele:

    ```text
    Actualiza Tuku.
    ```

Si responde que no sabe cómo, tu vault es anterior a este comando: crea una carpeta vacía fuera del vault, ábrela con tu agente y pega esta frase, con la ruta de tu vault al final:

```text
Corre «curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | sh» en esta carpeta. Después lee tuku-instalador/docs/guias/actualizar.md y sigue esa guía conmigo para actualizar mi vault en RUTA-DE-MI-VAULT.
```

En Windows, pega esta otra:

```text
Corre en PowerShell «irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex» en esta carpeta. Después lee tuku-instalador/docs/guias/actualizar.md y sigue esa guía conmigo para actualizar mi vault en RUTA-DE-MI-VAULT.
```

Antes de escribir, el agente guarda una copia de cada archivo que cambia y te dice dónde quedó. También te ofrece copiar el vault completo: acéptalo si no tienes un respaldo reciente.
