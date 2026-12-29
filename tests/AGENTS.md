# Reglas de tests/

**Antes de escribir un test:** leer [`README.md`](README.md): capas, límites y cómo correr la suite.

## Lenguaje
- **Capítulo y test:** decir solo qué verifican; conciso, directo, sin voseo.
- **Historia:** fuera («antes era», «se fundió», «venía del», fechas de cambios, tests borrados); va en el commit y, si existe `../../work_sessions/`, en su sesión.
- **Justificación:** borrar secciones «Por qué existe» o «Qué prueba, y qué no» que repitan los pasos; anotar solo lo que el test no explica.
- **Docstring de módulo:** qué afirma, en 1 a 3 líneas, y cómo correrlo; sin repetir el `.md`.
- **Docstring de test:** solo si la aserción no se explica sola.

## Sin tests de más
- **Unicidad:** cada test afirma algo que ningún otro; fundir los solapados.
- **Determinista:** en [`unitarios/`](unitarios) (funciones puras, parsers, regex, validaciones), con caso nominal, vacío y malformado.
- **Capítulo del tutorial:** probar solo lo que ve quien invoca `tuku`: códigos de salida, archivos y delta.
- **Capítulo con agente:** partir del vault que [`estados.py`](tutorial/scripts/estados.py) arma para ese capítulo, sin modelo; correr suelto.
