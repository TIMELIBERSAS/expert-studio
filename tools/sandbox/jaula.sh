#!/usr/bin/env bash
# Envoltorio: toda la lógica y las validaciones están en jaula.py.
exec /usr/bin/python3 -I "$(dirname "$(realpath "$0")")/jaula.py" "$@"
