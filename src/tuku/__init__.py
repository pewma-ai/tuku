"""Comandos de TUKU: pasos deterministas que reaccionan a lo escrito en el vault.

Lo que se escribe en el vault lo muestra con ejemplos su libro de estilo, y
qué hace cada comando sobre los archivos lo dice `tuku <comando> -h`. Un módulo
por `noun` del CLI (`entry`, `todo`, `scope`, ...); cada comando es una función
`verb` importable, y su nombre canónico es el comando `tuku <noun> <verb>`.
"""
