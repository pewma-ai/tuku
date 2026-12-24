#!/bin/sh
# Trae TUKU (canal unstable: el estado actual de la rama devel) a ./tuku-instalador/.
# No instala nada: después un agente sigue la guía.
#
#   curl -fsSL https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.sh | sh

main() {
    set -eu
    origen="${TUKU_ORIGEN:-https://github.com/pewma-ai/tuku/archive/refs/heads/devel.tar.gz}"
    destino="tuku-instalador"

    if [ -e "$destino" ]; then
        echo "instalar: $destino ya existe aquí. Bórralo o entra a otra carpeta." >&2
        exit 1
    fi
    for programa in curl tar; do
        command -v "$programa" >/dev/null 2>&1 || {
            echo "instalar: falta $programa. Instálalo y vuelve a correr." >&2
            exit 1
        }
    done

    paquete="$(mktemp)"
    trap 'rm -f "$paquete"' EXIT
    curl -fsSL "$origen" -o "$paquete"
    mkdir "$destino"
    tar -xzf "$paquete" -C "$destino" --strip-components=1

    echo "TUKU quedó en $destino/."
    echo "Abre tu agente en esta carpeta y dile:"
    echo "  Sigue $destino/docs/guias/instalar.md"
}

main "$@"
