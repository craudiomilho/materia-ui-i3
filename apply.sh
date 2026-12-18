#!/usr/bin/env bash
# Instala e aplica o tema Materia-UI no config do i3wm atual (com backup).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
I3CONF="$CONFIG/i3/config"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$ROOT/backup-i3"

bash "$ROOT/install.sh" >/dev/null

if [ ! -f "$I3CONF" ]; then
    echo "~/.config/i3/config não encontrado; criando a partir do tema."
    mkdir -p "$CONFIG/i3"
    cp "$ROOT/theme/materia-ui.conf" "$I3CONF"
else
    mkdir -p "$BACKUP_DIR"
    cp -a "$I3CONF" "$BACKUP_DIR/config-$STAMP"
    ln -sfn "config-$STAMP" "$BACKUP_DIR/latest"
    echo "==> Backup do config atual: $BACKUP_DIR/config-$STAMP"

    # aplica o patch validando antes (o script só grava se i3 -C aprovar)
    python3 "$ROOT/tools/patch_i3_config.py" --src "$I3CONF" --dst "$I3CONF" --validate
fi

echo "==> Config do i3 atualizado com o tema Materia-UI."

# se o i3 estiver rodando, recarrega para aplicar na hora
if command -v i3-msg >/dev/null 2>&1 && i3-msg -t get_version >/dev/null 2>&1; then
    echo "==> i3 em execução: recarregando (i3-msg restart)..."
    i3-msg restart >/dev/null 2>&1 || true
fi

echo
echo "Pronto! Atalhos do tema:"
echo "  Mod+d        dmenu Materia-UI"
echo "  Mod+Shift+d  rofi Materia-UI"
echo "  Mod+Escape   menu de energia (lock com lock-materia.sh)"
echo "Para restaurar o config anterior: $ROOT/restore.sh"
