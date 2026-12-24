# Trae TUKU (canal unstable: el estado actual de la rama devel) a .\tuku-instalador\.
# No instala nada: después un agente sigue la guía.
#
#   irm https://raw.githubusercontent.com/pewma-ai/tuku/devel/instalar/instalar.ps1 | iex

& {
    $ErrorActionPreference = 'Stop'
    $origen = if ($env:TUKU_ORIGEN) { $env:TUKU_ORIGEN } else {
        'https://github.com/pewma-ai/tuku/archive/refs/heads/devel.tar.gz'
    }
    $destino = 'tuku-instalador'

    if (Test-Path $destino) {
        throw "instalar: $destino ya existe aquí. Bórralo o entra a otra carpeta."
    }
    if (-not (Get-Command tar -ErrorAction SilentlyContinue)) {
        throw 'instalar: falta tar (viene con Windows 10 en adelante).'
    }

    $paquete = [System.IO.Path]::GetTempFileName()
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $origen -OutFile $paquete
        New-Item -ItemType Directory -Path $destino | Out-Null
        tar -xzf $paquete -C $destino --strip-components=1
        if ($LASTEXITCODE -ne 0) { throw 'instalar: no se pudo descomprimir el paquete.' }
    }
    finally {
        Remove-Item $paquete -ErrorAction SilentlyContinue
    }

    Write-Host "TUKU quedó en $destino\."
    Write-Host 'Abre tu agente en esta carpeta y dile:'
    Write-Host "  Sigue $destino/docs/guias/instalar.md"
}
