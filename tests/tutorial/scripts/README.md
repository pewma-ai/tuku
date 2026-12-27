# tests/tutorial/scripts

El arnés que corre los capítulos de [`docs/tutorial/`](../../../docs/tutorial/README.md) con un agente real. `uv run python tests/tutorial/scripts/test-tui.py tutorial [6 | 3-6 | 1,4,7]` corre los capítulos pedidos (todos, sin argumento). `--listar` muestra los pasos sin correr nada, `--sin-juez` deja los `check` para leer y `--turnos N` corta cada capítulo. Con Ctrl-C se detiene al agente y no se toca `playground/`.

| Módulo | Qué ofrece |
| --- | --- |
| `test-tui.py` | El comando: elige los capítulos, y muestra en pantalla el resumen CUMPLE / PARCIAL / ERROR. |
| `tutorial.py` | Lee un capítulo y lo vuelve pasos: los `> [!tip]` son frases literales y los `> [!check]` son afirmaciones que juzga Claude contra el delta del vault. Los `> [!example]` muestran el vault de Andrea y no son pasos. |
| `estados.py` | El vault de Andrea al empezar cada capítulo, construido con la instalación y comandos `tuku`, sin modelo. `uv run python tests/tutorial/scripts/estados.py 5 playground/estado-05` lo deja en disco para copiar lo que un capítulo muestra; [`test_estados.py`](../test_estados.py) compara los dos y corre `tuku doctor`. |
| `agente.py` | `turno` corre un turno de agente en un vault y devuelve lo que **ejecutó**, anotado por un `tuku` puesto al frente del `PATH`. Ese `tuku` es un cliente que reenvía cada llamada a un `Puente` fuera del sandbox del arnés, que no deja leer el checkout ni escribir en el vault. La salida del arnés se pide en `stream-json`: `Turno.crudo` la guarda sin filtrar y `pasos_de` la resume en una línea por llamada al modelo o herramienta, con lo que tardó. El arnés y el modelo salen del entorno (`TUKU_AGENTE`, `TUKU_AGENTE_BIN`, `TUKU_AGENTE_MODELO`); `disponible()` dice si hay con qué correr. |
| `conversar.py` | La conversación turno por turno, con `trazas/turno-NN.jsonl` y `.txt` junto al vault para ver en qué se fue el tiempo: `registro` anota lo que dijo el autor, lo que respondió el agente, los comandos que escriben y el delta del vault, con hora y duración, y `escribir_log` deja `notas/conversation-log.md`. |
| `tui.py` | `Vista` muestra en vivo lo que dice el agente, cada comando con su salida, lo que tardó cada llamada, los tokens del turno y el `stderr` del arnés en rojo, solo si lo hay. `evaluar` contrasta los turnos con el plan y comprueba que `tuku doctor` quede sano. |
| `criterio.py` | El evaluador de un chequeo que falla: RAZONABLE, DISCUTIBLE o INACEPTABLE, con su guía en `criterio-guia.md`. |
| `vault.py` | Los dos directorios: `BANCO` (en `/tmp`) donde se corre y `ARCHIVO` (`playground/`) donde el autor revisa; `archivar` copia del uno al otro. `instantanea` y `delta` comparan dos estados de un vault. |
| `tiempo.py` | El reloj simulado que el arnés pasa a `tuku`. |
