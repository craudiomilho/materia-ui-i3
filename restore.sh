#!/usr/bin/env bash
# Restaura o último backup do config do i3 feito pelo apply.sh.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
I3CONF="$CONFIG/i3/config"
BACKUP_DIR="$ROOT/backup-i3"

if [ -L "$BACKUP_DIR/latest" ] && [ -f "$BACKUP_DIR/latest" ]; then
    cp -a "$BACKUP_DIR/latest" "$I3CONF"
    echo "Config restaurado de $BACKUP_DIR/$(readlink "$BACKUP_DIR/latest")"
    if command -v i3-msg >/dev/null 2>&1 && i3-msg -t get_version >/dev/null 2>&1; then
        i3-msg restart >/dev/null 2>&1 || true
    fi
else
    echo "Nenhum backup encontrado em $BACKUP_DIR" >&2
    exit 1
fi
