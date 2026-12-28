# Actualizar Tuku

Tu agente compara la versión nueva con tu vault, te cuenta qué va a cambiar y espera tu sí. Lo que tú cambiaste se conserva, y si un archivo cambió por los dos lados, lo resuelven juntos.

Abre tu agente en tu vault y pídele:

```text
Actualiza Tuku.
```

Si responde que no sabe cómo, tu vault es anterior a este comando. Pídele esto, una sola vez:

```text
Actualiza Tuku siguiendo https://raw.githubusercontent.com/pewma-ai/tuku/devel/docs/guias/actualizar.md
```

Antes de escribir, el agente guarda una copia de cada archivo que cambia y te dice dónde quedó. Al terminar, abre una sesión nueva en tu vault.
