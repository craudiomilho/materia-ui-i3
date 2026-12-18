#!/bin/sh
# dmenu com o visual Materia-UI (FF7)
# Uso: dmenu-materia [opções extras do dmenu]
FONT="${MATERIA_DMENU_FONT:-Reactor7:size=13}"
exec dmenu_run -i \
    -fn "$FONT" \
    -nb '#050b3c' -nf '#f0f0f4' \
    -sb '#2444dc' -sf '#ffffff' \
    -ab '#000050' -af '#38c8e8' \
    "$@"
