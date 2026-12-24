#!/usr/bin/env bash
# El recorrido del tutorial de tuku-pyme, de corrido: instala un vault en DESTINO,
# le pone encima el vault inicial y corre cada comando con el hoy simulado de su paso. Uso: recorrido.sh DESTINO
set -euo pipefail

destino="${1:?uso: recorrido.sh DESTINO}"
aqui="$(cd "$(dirname "$0")" && pwd)"
if [ -e "$destino" ]; then
  echo "recorrido.sh: $destino ya existe; elige una carpeta nueva." >&2
  exit 1
fi
uv run --project "$aqui/../.." python -m tuku.install "$destino"
cp -Rf "$aqui/vault-inicial/." "$destino/"
PATH="${TUKU_HOME:-$HOME/.tuku}/bin:$PATH"
cd "$destino"

paso() { echo; echo "\$ TUKU_NOW=\"$1\" tuku ${*:2}"; TUKU_NOW="$1" tuku "${@:2}"; }

# 2. Registrar
paso "2026-08-10 08:15" entry create --body "Revisé el stock de la bodega, como todos los lunes."
paso "2026-08-10 08:30" entry create --body "**Señal:** el stock está bajo en cuadernos universitarios de cien hojas y en témperas de doce colores."
paso "2026-08-10 09:40" entry create --body "Pagué en Previred las cotizaciones de Katia; alcancé justo."
paso "2026-08-10 10:20" entry create --body "Don Rodolfo Cifuentes, del Colegio Los Robles, pidió cotización de reposición de segundo semestre: 200 cuadernos, 50 resmas y material de arte para los cursos chicos."
paso "2026-08-10 11:50" entry create --body "Le escribí a Gloria, de Importadora Andina, para preguntar por los plazos de la mercadería de marzo."
paso "2026-08-10 11:55" entry create --body "**Señal:** Gloria dice que si no le confirmo la mercadería de marzo en agosto, en marzo no hay."
paso "2026-08-10 18:00" entry create --at 2026-08-10 --body "**Señal:** pierdo ventas cuando una cotización enviada y sin respuesta no recibe una llamada de seguimiento a los dos días."

# 3. Pendientes
paso "2026-08-10 10:20" todo open --body "enviar la cotización a Colegio Los Robles" --scope personal --due 2026-08-11
paso "2026-08-10 18:05" todo open --at 2026-08-10 --body "asistir a la reunión de apoderados de Emilia" --due "2026-08-13 19:00"

# 4. Ámbitos, el martes
paso "2026-08-11 09:00" scope create colegio-los-robles --keyword don-rodolfo,los-robles
paso "2026-08-11 09:01" entry move 2026-08-10 --match "Don Rodolfo" --scope colegio-los-robles

# 5. Cerrar
paso "2026-08-11 16:05" todo close "enviar la cotización a Colegio Los Robles" --reason "se la envié por correo"

# 6. Un tercer día, el miércoles
paso "2026-08-12 08:40" entry create --body "Le mandé todas las facturas y boletas del mes a Ximena Rojas para el F29."
paso "2026-08-12 08:41" entry create --body "**Señal:** este mes sale IVA a pagar, como ciento ochenta mil."
paso "2026-08-12 10:20" entry create --body "Llamé a la señora Patricia Lillo del Liceo Andes. Cambiaron de proveedor por precio y no quedaron contentos con los plazos de entrega; me pidió cotizar de nuevo."
paso "2026-08-12 10:21" entry create --body "**Señal:** el Liceo Andes cambió de proveedor por precio y está disconforme con los plazos del nuevo."
paso "2026-08-12 10:22" todo open --body "enviar la cotización al Liceo Andes" --due 2026-08-14
paso "2026-08-12 15:40" entry create --body "Fui al banco por la línea de capital de trabajo para la compra de marzo; me atendió Felipe Correa y me pidió los últimos tres F29 y el balance del año pasado."
paso "2026-08-12 15:41" todo open --body "llevar al banco los últimos tres F29 y el balance del año pasado" --due 2026-08-17
paso "2026-08-12 09:50" entry create --at "2026-08-12 09:00" --body "El Vicente amaneció con fiebre y lo fui a buscar al colegio a las nueve; perdí toda la mañana."

# 7. Notas
paso "2026-08-12 16:00" note create "Cómo cotizo" --body "Cómo cotizo es la regla con que Andrea fija el precio de una cotización: parte del costo y suma 30 % a los cuadernos y 40 % al material de arte; a los colegios les da treinta días de pago."
paso "2026-08-12 16:10" note create "Rodolfo Cifuentes" --alias "don Rodolfo" --scope colegio-los-robles --why "para saber con quién tratar las compras de Los Robles" --body "Rodolfo Cifuentes es el administrador del Colegio Los Robles: decide las compras de reposición y firma las recepciones."
paso "2026-08-12 16:20" note create "Patricia Lillo" --body $'Patricia Lillo es la encargada de adquisiciones del Liceo Andes. El 12 de agosto contó que cambiaron de proveedor por precio y que los plazos del nuevo no los dejan contentos.\n\n## Ver además\n\n* [Cómo cotizo](como-cotizo.md): para cotizarle de nuevo con el precio ajustado.'

# 8. Revisar
paso "2026-08-12 16:30" context todo
paso "2026-08-12 16:30" doctor
