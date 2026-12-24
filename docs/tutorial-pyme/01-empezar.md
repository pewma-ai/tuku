# 1. Empezar

> El vault de Andrea y qué sabe tu agente de él.

Con [`uv`](https://docs.astral.sh/uv/), desde la raíz de este repositorio, instala un vault:

```bash
uv run python -m tuku.install ../pyme-replica
```

Pon encima el vault inicial, que es el de Andrea recién instalado:

```bash
cp -Rf docs/tutorial-pyme/vault-inicial/. ../pyme-replica/
```

La instalación deja el comando `tuku` en `~/.tuku/bin`: agrega esa carpeta a tu PATH.

## Mira la carpeta

| Archivo | Qué guarda |
| --- | --- |
| `AHORA.md` | Lo que pasó, un encabezado por día y lo más reciente primero |
| `PENDIENTES.md` | Lo que sigue abierto y cuándo vence |
| `AGENTS.md` | Quién es tu agente, cómo te habla y con qué escribe |
| `LIBRO-DE-ESTILO.md` | Cómo se ve cada cosa en el vault, con ejemplos |
| `ambitos/` | Los frentes de Andrea. Por ahora, solo `personal` |

> [!check] Qué debería pasar
> - `AHORA.md` tiene un solo registro, «Instalé Tuku», bajo el lunes 10 de agosto.
> - `PENDIENTES.md` no tiene filas.

Lee `AGENTS.md` y el libro de estilo: en cinco minutos sabes todo lo que sabe tu agente.

`AGENTS.md` termina con la fecha de la simulación: hoy es el lunes 10 de agosto de 2026.

## Abre tu agente

Ábrelo apuntando a `../pyme-replica`. Sirve cualquiera que lea la carpeta y corra comandos: Claude Code, Codex, agy.

> [!tip] Dile a tu agente
> Hola.

> [!check] Qué debería pasar
> - Te contesta con la revisión del día: lo nuevo y lo que vence. Hoy no hay nada, y te lo dice en una línea.
> - Ningún archivo cambió.

Un saludo se responde con la revisión. Si hay que explicarle algo para que funcione, anótalo como defecto.

Siguiente: [2. Registrar](02-registrar.md).
