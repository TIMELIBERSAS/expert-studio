#!/usr/bin/env bash
# Jaula para ejecutar herramientas de producción artística (Blender, Node) sin red y sin
# acceso al resto del sistema. Uso: jaula.sh <carpeta-de-trabajo> -- <comando> [args...]
# Dentro de la jaula: /work (lectura y escritura) es la única carpeta del anfitrión con escritura;
# el sistema (/usr, /etc mínimo) va de solo lectura; HOME es un tmpfs vacío; sin red; sin variables
# de entorno del anfitrión. Blender queda en /opt/blender si BLENDER_DIR existe.
set -euo pipefail
[ $# -ge 3 ] && [ "$2" = "--" ] || { echo "uso: $0 <carpeta> -- <comando> [args...]" >&2; exit 2; }
WORK=$(realpath -e "$1"); shift 2
[ -d "$WORK" ] || { echo "no es carpeta: $WORK" >&2; exit 2; }
case "$WORK" in "$HOME"|/|/home|/usr|/etc) echo "carpeta de trabajo demasiado amplia: $WORK" >&2; exit 2;; esac
BLENDER_DIR=${BLENDER_DIR:-$HOME/.local/opt/blender}
args=(--unshare-all --die-with-parent --new-session --clearenv
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/sbin /sbin --symlink usr/lib /lib --symlink usr/lib64 /lib64
  --ro-bind /etc/ld.so.cache /etc/ld.so.cache --ro-bind /etc/fonts /etc/fonts --ro-bind /etc/alternatives /etc/alternatives
  --proc /proc --dev /dev --tmpfs /tmp --tmpfs /home --dir /home/jaula
  --bind "$WORK" /work --chdir /work
  --setenv HOME /home/jaula --setenv PATH /opt/blender:/usr/bin:/bin --setenv LANG C.UTF-8
  --setenv TMPDIR /tmp --hostname jaula)
[ -d "$BLENDER_DIR" ] && args+=(--ro-bind "$BLENDER_DIR" /opt/blender)
exec bwrap "${args[@]}" -- "$@"
