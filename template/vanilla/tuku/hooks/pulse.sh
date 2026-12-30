#!/bin/sh
# Hook común de los arneses: `pulse.sh claude|antigravity|hermes`.
# Corre `tuku agents pulse` sobre el vault que contiene este archivo. Nunca frena el
# mensaje del usuario: si falla, sale con 0 y muestra una línea de aviso.
harness="${1:-claude}"
vault=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd) || exit 0
home="${TUKU_HOME:-$HOME/.tuku}"
# Una app abierta desde el escritorio no trae el PATH de la terminal.
PATH="$home/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
# Distingue esta corrida de `tuku agents pulse --hook` escrito a mano.
TUKU_HOOK=1
export PATH TUKU_HOOK

if output=$("$home/bin/tuku" agents pulse --hook "$harness" --vault "$vault" 2>/dev/null); then
  printf '%s\n' "$output"
  exit 0
fi

notice="El trabajo automático de los agentes no pudo revisar el vault. Díselo al usuario en una línea; la causa se ve con: tuku agents pulse"
case "$harness" in
  antigravity) printf '{"injectSteps":[{"systemMessage":{"systemMessage":"%s"}}]}\n' "$notice" ;;
  hermes) printf '{"context":"%s"}\n' "$notice" ;;
  *) printf '%s\n' "$notice" ;;
esac
exit 0
