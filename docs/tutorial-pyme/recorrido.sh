#!/usr/bin/env bash
# El recorrido del tutorial de tuku-pyme, de corrido: copia el vault inicial a DESTINO
# y corre cada comando con el hoy simulado de su paso. Uso: recorrido.sh DESTINO
set -euo pipefail

destino="${1:?uso: recorrido.sh DESTINO}"
aqui="$(cd "$(dirname "$0")" && pwd)"
if [ -e "$destino" ]; then
  echo "recorrido.sh: $destino ya existe; elige una carpeta nueva." >&2
  exit 1
fi
cp -R "$aqui/vault-inicial" "$destino"
cd "$destino"

paso() { echo; echo "\$ TUKU_NOW=\"$1\" tuku ${*:2}"; TUKU_NOW="$1" tuku "${@:2}"; }

# 2. Registrar el lunes
paso "2026-08-10 08:15" entry create --body "Revisé el stock de la bodega, como todos los lunes."
paso "2026-08-10 08:30" entry create --body "**Señal:** el stock está bajo en cuadernos universitarios de cien hojas y en témperas de doce colores."
paso "2026-08-10 09:40" entry create --body "Pagué en Previred las cotizaciones de Katia; alcancé justo."
paso "2026-08-10 10:20" entry create --body "Don Rodolfo Cifuentes, del Colegio Los Robles, pidió cotización de reposición de segundo semestre: 200 cuadernos, 50 resmas y material de arte para los cursos chicos."
paso "2026-08-10 11:50" entry create --body "Le escribí a Gloria, de Importadora Andina, para preguntar por los plazos de la mercadería de marzo."
paso "2026-08-10 11:55" entry create --body "**Señal:** Gloria dice que si no le confirmo la mercadería de marzo en agosto, en marzo no hay."
paso "2026-08-10 18:00" entry create --at 2026-08-10 --body "**Señal:** pierdo ventas cuando una cotización enviada y sin respuesta no recibe una llamada de seguimiento a los dos días."

# 3. Pendientes
paso "2026-08-10 10:20" todo open --body "enviar la cotización a Colegio Los Robles" --due 2026-08-11
paso "2026-08-10 18:05" todo open --at 2026-08-10 --body "asistir a la reunión de apoderados de Emilia" --due "2026-08-13 19:00"

# 4. Ámbitos, el martes
paso "2026-08-11 09:00" scope create colegio-los-robles --keyword don-rodolfo,los-robles
paso "2026-08-11 09:01" entry move 2026-08-10 --match "Don Rodolfo" --scope colegio-los-robles
paso "2026-08-11 09:02" entry move 2026-08-10 --match "enviar la cotización" --scope colegio-los-robles

# 5. Cerrar con explicación
paso "2026-08-11 16:05" todo close "enviar la cotización a Colegio Los Robles" --reason "se la envié por correo"

# 6. Revisar
paso "2026-08-11 16:10" context todo
paso "2026-08-11 16:10" doctor
