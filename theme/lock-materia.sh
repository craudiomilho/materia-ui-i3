#!/bin/sh
# Bloqueio de tela Materia-UI: fundo do tema + tela de bloqueio do i3lock
# Uso no i3: set $Locker ~/.config/i3/materia-ui/lock-materia.sh && sleep 1
DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
LOCK_IMG="$DIR/lock.png"
if [ -f "$LOCK_IMG" ] && i3lock --help 2>&1 | grep -q -- '-i'; then
    exec i3lock -i "$LOCK_IMG" -c 000030
else
    exec i3lock -c 000030
fi
